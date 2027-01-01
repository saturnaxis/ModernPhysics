"""Read-only evidence retrieval. No production issuance or gate integration."""
import io
import json
import re
import urllib.request
import urllib.error
import urllib.parse
import zipfile
from pathlib import PurePosixPath
from chapter_certification import digest
from chapter_receipts import REPOSITORY, WORKFLOW, verify_receipt

LIMIT = 64 * 1024 * 1024
FIELDS = set("schema repository commit tree run_id run_attempt promotion_eligible success chapter unresolved dependency_complete rebuild_stable browser_passed source_files rendered_files test_files component_files runtime_sha256".split())

def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result

def strict_receipt(raw):
    data = json.loads(raw, object_pairs_hook=unique_pairs)
    if not isinstance(data, dict) or set(data) != FIELDS or type(data["schema"]) is not int or data["schema"] != 1:
        raise ValueError("Invalid receipt schema")
    for key in ("run_id", "run_attempt"):
        if type(data[key]) is not int or data[key] <= 0:
            raise ValueError("Invalid run identity")
    for key in ("promotion_eligible","success","dependency_complete","rebuild_stable"):
        if type(data[key]) is not bool:
            raise ValueError("Invalid boolean")
    if not isinstance(data["chapter"], str) or not re.fullmatch(r"Chapter_(?:[1-9]|1[0-2])", data["chapter"]):
        raise ValueError("Invalid chapter")
    for key in ("commit","tree","runtime_sha256"):
        if not isinstance(data[key], str) or not re.fullmatch("[0-9a-f]{%d}" % (64 if key == "runtime_sha256" else 40), data[key]):
            raise ValueError("Invalid hash")
    for key in ("source_files","rendered_files","test_files","component_files"):
        if not isinstance(data[key],dict) or not data[key]:
            raise ValueError("Missing manifest")
        for path, sha in data[key].items():
            if not safe_path(path) or not isinstance(sha,str) or not re.fullmatch("[0-9a-f]{64}",sha):
                raise ValueError("Invalid manifest")
    if data["unresolved"] != [] or not isinstance(data["browser_passed"],list) or not data["browser_passed"]:
        raise ValueError("Incomplete evidence")
    if any(not isinstance(s,list) or not s or any(not isinstance(x,str) or not x for x in s) for s in data["browser_passed"]):
        raise ValueError("Invalid browser commands")
    return data

def safe_path(name):
    return bool(name) and not any(c in name for c in ("\\",":","\x00")) and not name.startswith("/") and all(p not in ("",".","..") for p in name.split("/"))

def extract_receipt(archive, published_digest):
    if len(archive) > LIMIT or published_digest != "sha256:" + digest(archive):
        raise ValueError("Archive digest mismatch or size limit")
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        entries = z.infolist()
        names = [i.filename for i in entries]
        if len(entries) > 10000 or len(set(n.casefold() for n in names)) != len(names):
            raise ValueError("Ambiguous archive")
        if any(not safe_path(i.filename.rstrip("/")) or (i.external_attr >> 16) & 0o170000 == 0o120000 for i in entries):
            raise ValueError("Unsafe archive path")
        if sum(i.file_size for i in entries) > LIMIT or names.count("receipt.json") != 1:
            raise ValueError("Missing receipt or size limit")
        raw = z.read("receipt.json")
    strict_receipt(raw)
    return raw

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def retrieve(run_id, artifact_id, token, trusted_workflow_blob, current, expected_suites):
    """Pinned workflow blob must be supplied from an independently reviewed trust policy.
    Returns a verification result only; never writes a certification.
    """
    if not token or not re.fullmatch("[0-9a-f]{40}",trusted_workflow_blob):
        raise ValueError("Missing independent trust policy")
    if any(type(i) is not int or i <= 0 for i in (run_id,artifact_id)):
        raise ValueError("Invalid IDs")
    opener = urllib.request.build_opener(NoRedirect())
    base = "https://api.github.com/repos/" + REPOSITORY
    def request(path):
        return opener.open(urllib.request.Request(base+path,headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"}),timeout=30)
    def get(path):
        with request(path) as response:
            return json.loads(response.read(LIMIT+1),object_pairs_hook=unique_pairs)
    run = get("/actions/runs/"+str(run_id))
    artifact = get("/actions/artifacts/"+str(artifact_id))
    commit = run["head_sha"]
    if not re.fullmatch("[0-9a-f]{40}",commit):
        raise ValueError("Invalid source")
    tree = get("/git/commits/"+commit)["tree"]["sha"]
    workflow = get("/contents/"+WORKFLOW+"?ref="+commit)
    if workflow["sha"] != trusted_workflow_blob or run["path"] != WORKFLOW:
        return False
    # Never forward the GitHub token to the signed artifact storage URL.
    try:
        with request("/actions/artifacts/"+str(artifact_id)+"/zip") as response:
            archive = response.read(LIMIT+1)
    except urllib.error.HTTPError as exc:
        if exc.code != 302:
            raise
        url = exc.headers["Location"]
        parsed = urllib.parse.urlsplit(url)
        if parsed.scheme != "https" or not parsed.hostname or not parsed.hostname.endswith(".blob.core.windows.net") or parsed.username or parsed.password:
            raise ValueError("Untrusted storage redirect")
        with opener.open(url,timeout=30) as response:
            archive = response.read(LIMIT+1)
    raw = extract_receipt(archive,artifact["digest"])
    anchor = dict(repository=REPOSITORY,workflow=WORKFLOW,protected_workflow_verified=True,
                  commit=commit,tree=tree,run_id=run_id,run_attempt=run["run_attempt"],
                  artifact_id=artifact_id,artifact_sha256=digest(archive),receipt_sha256=digest(raw))
    return verify_receipt(raw,run,artifact,anchor,current,expected_suites)
