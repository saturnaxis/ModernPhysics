"""Inactive trusted-publisher utilities. No deployment entry point."""
import hashlib
import json
import os
import re
import stat
import subprocess
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath
from preview_integration import check_run, recover
from publish_preview import canonical, digest, inventory, verify

REPO = "saturnaxis/ModernPhysics"
BRANCH = "development/focused/chapter04-validation"
API = "https://api.github.com/repos/" + REPO

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def api_json(path, token):
    if not re.fullmatch(r"/actions/(?:runs/\d+(?:/artifacts)?|artifacts/\d+)", path):
        raise ValueError("unexpected API path")
    req = urllib.request.Request(API+path, headers={"Authorization":"Bearer "+token,
        "Accept":"application/vnd.github+json"})
    with urllib.request.build_opener(NoRedirect()).open(req, timeout=30) as response:
        return json.load(response)

def retrieve(run_id, artifact_id, source, workflow_id, token, archive):
    """Use trusted API identity and digest; never forward token to blob host."""
    import urllib.error
    from urllib.parse import urlsplit
    run = api_json(f"/actions/runs/{int(run_id)}",token)
    art = api_json(f"/actions/artifacts/{int(artifact_id)}",token)
    expected = check_run(run,art,source,BRANCH,workflow_id)
    if (art["id"] != artifact_id or run["id"] != run_id
        or run.get("path") != ".github/workflows/focused-development.yml"
        or run.get("repository", {}).get("id") != 487560633
        or art.get("workflow_run", {}).get("repository_id") != 487560633
        or art.get("workflow_run", {}).get("head_repository_id") != 487560633
        or art.get("workflow_run", {}).get("head_sha") != source
        or art.get("workflow_run", {}).get("head_branch") != BRANCH):
        raise ValueError("identity mismatch")
    req = urllib.request.Request(API+f"/actions/artifacts/{artifact_id}/zip",
        headers={"Authorization":"Bearer "+token})
    try:
        urllib.request.build_opener(NoRedirect()).open(req,timeout=30)
        raise ValueError("expected signed redirect")
    except urllib.error.HTTPError as e:
        if e.code != 302: raise
        url = e.headers["Location"]
    host = urlsplit(url)
    if host.scheme != "https" or not host.hostname or not host.hostname.endswith(".blob.core.windows.net"):
        raise ValueError("unexpected artifact host")
    sha = hashlib.sha256()
    total = 0
    with urllib.request.build_opener(NoRedirect()).open(url,timeout=60) as response, Path(archive).open("xb") as out:
        while chunk := response.read(1024*1024):
            total += len(chunk)
            if total > 512*1024*1024: raise ValueError("archive too large")
            sha.update(chunk); out.write(chunk)
    if sha.hexdigest() != expected:
        Path(archive).unlink()
        raise ValueError("artifact digest mismatch")
    return expected

def extract(archive, destination):
    destination = Path(destination)
    destination.mkdir()
    with zipfile.ZipFile(archive) as z:
        seen=set(); total=0
        for entry in z.infolist():
            name=entry.filename
            p=PurePosixPath(name)
            mode=entry.external_attr >> 16
            if (p.is_absolute() or ".." in p.parts or "\\" in name or
                any(x.casefold()==".git" for x in p.parts) or name.casefold() in seen
                or stat.S_IFMT(mode) not in (0,stat.S_IFREG,stat.S_IFDIR)):
                raise ValueError("unsafe archive entry")
            seen.add(name.casefold()); total+=entry.file_size
            if total>1024**3 or len(seen)>20000: raise ValueError("archive limits")
            if not (name.startswith("html/") or name in ("manifest.json","validation.json")):
                raise ValueError("unexpected archive entry")
        z.extractall(destination)
    record=json.loads((destination/"manifest.json").read_text())
    verify(destination/"html",record,digest(canonical(record)))
    return record

def cumulative_paths(repo, base, head):
    """Unknown/missing base requires comprehensive validation, never reuse."""
    if not all(re.fullmatch(r"[0-9a-f]{40}", x or "") for x in (base,head)):
        return None
    try:
        subprocess.run(["git","merge-base","--is-ancestor",base,head],cwd=repo,check=True)
        raw=subprocess.check_output(["git","diff","--no-renames","--name-status","-z",base,head],cwd=repo)
        fields = raw.decode().rstrip("\0").split("\0") if raw else []
        if len(fields) % 2: return None
        return [p if k in ("A", "M") else "UNCLASSIFIED:"+p for k,p in zip(fields[::2],fields[1::2])]
    except (subprocess.CalledProcessError,UnicodeError):
        return None

def retain_local(repo, transaction, anchor, previous=None):
    """Persist generated site as an immutable Git commit in an isolated repo.
    No remote push. Caller must hold publication lock and use dedicated repo.
    """
    repo=Path(repo).resolve(); transaction=Path(transaction).resolve()
    if recover(transaction,anchor,None)!="reconcile": raise ValueError("invalid transaction")
    def git(*args):
        return subprocess.check_output(["git",*args],cwd=repo,text=True).strip()
    if git("status","--porcelain") or git("branch","--show-current")!="pages-snapshots":
        raise ValueError("requires clean dedicated snapshot branch")
    if git("remote"):
        raise ValueError("offline snapshot repository must have no remote")
    if previous is not None and git("rev-parse","HEAD")!=previous:
        raise ValueError("stale snapshot base")
    if any(p.name not in (".git","site","publication.json") for p in repo.iterdir()):
        raise ValueError("non-generated repository")
    import shutil
    if (repo/"site").exists(): shutil.rmtree(repo/"site")
    shutil.copytree(transaction/"site",repo/"site")
    shutil.copyfile(transaction/"publication.json",repo/"publication.json")
    git("add","-A")
    git("-c","user.name=ModernPhysics snapshot","-c","user.email=snapshot@invalid","commit","-m","Pending publication "+anchor)
    return git("rev-parse","HEAD")
