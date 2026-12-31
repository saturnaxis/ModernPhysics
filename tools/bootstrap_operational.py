"""A14 operational custody and read-only GitHub rehearsal; no live writes."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from bootstrap_resolution import (LIVE_ENABLED, LIVE_URL, REF, TAG, BOOTSTRAP,
    git, remote_refs, prepare, readback, transport, require, hexid, SnapshotJournal,
    EVIDENCE_RUN, EVIDENCE_ARTIFACT, EVIDENCE_SOURCE, EVIDENCE_SHA, ARCHIVE_SHA,
    get, artifact, download, decode)
from publish_preview import canonical, digest

LIMIT = 1024 * 1024 * 1024
BRANCH = "refs/heads/review/bootstrap-operational-safeguards"
BUNDLE_NAME = "prepared.bundle"

def file_digest(path):
    require(path.is_file() and not path.is_symlink(), "invalid custody file")
    h = hashlib.sha256()
    size = 0
    with path.open("rb") as f:
        for data in iter(lambda: f.read(1024 * 1024), b""):
            size += len(data)
            require(size <= LIMIT, "prepared bundle size limit")
            h.update(data)
    require(size > 0, "empty custody file")
    return h.hexdigest(), size

def sync_directory(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)

def exclusive_bytes(path, raw):
    with path.open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    sync_directory(path.parent)

def custody(repo, child, tag, retention_sha, objects_dir, anchor_dir):
    """Persist full reachable objects and a separately retainable canonical anchor."""
    require(not LIVE_ENABLED, "live resolution disabled")
    require(objects_dir.resolve() != anchor_dir.resolve(), "separate custody paths required")
    require(all(hexid(x,40) for x in (child,tag)) and hexid(retention_sha,64),
            "independent anchors required")
    readback(repo, str(Path(repo).resolve()), child, tag, retention_sha)
    objects_dir.mkdir(mode=0o700)
    anchor_dir.mkdir(mode=0o700)
    bundle = objects_dir / BUNDLE_NAME
    git(repo, "bundle", "create", str(bundle.resolve()), REF, TAG)
    with bundle.open("rb") as f:
        os.fsync(f.fileno())
    sync_directory(objects_dir)
    sync_directory(objects_dir.parent)
    sha, size = file_digest(bundle)
    anchor = canonical(dict(schema=1, mode="bootstrap-resolution-prepared-rehearsal",
        parent=BOOTSTRAP, child=child, tag=tag, retention_sha256=retention_sha,
        evidence_sha256=EVIDENCE_SHA, bundle_sha256=sha, bundle_bytes=size,
        publication_authorized=False, resolution_authorized=False))
    exclusive_bytes(anchor_dir / "anchor.json", anchor)
    sync_directory(anchor_dir.parent)
    return digest(anchor)

def load_anchor(path, expected):
    require(hexid(expected,64), "independent anchor digest required")
    require(path.is_file() and not path.is_symlink(), "invalid anchor file")
    with path.open("rb") as f:
        raw = f.read(16385)
    require(len(raw) <= 16384 and digest(raw) == expected, "anchor digest mismatch")
    a = json.loads(raw)
    require(type(a) is dict and canonical(a) == raw and set(a) == {
        "schema","mode","parent","child","tag","retention_sha256","evidence_sha256",
        "bundle_sha256","bundle_bytes","publication_authorized","resolution_authorized"},
        "invalid canonical custody anchor")
    require(type(a["schema"]) is int and a["schema"] == 1
        and a["mode"] == "bootstrap-resolution-prepared-rehearsal"
        and a["parent"] == BOOTSTRAP and a["evidence_sha256"] == EVIDENCE_SHA
        and all(hexid(a[k],40) for k in ("child","tag"))
        and all(hexid(a[k],64) for k in ("retention_sha256","bundle_sha256"))
        and type(a["bundle_bytes"]) is int and 0 < a["bundle_bytes"] <= LIMIT
        and a["publication_authorized"] is False and a["resolution_authorized"] is False,
        "custody anchor identity mismatch")
    return a

def init(repo):
    require(not repo.exists(), "fresh repository required")
    subprocess.run(["git","init","--bare",str(repo)],check=True,stdout=subprocess.DEVNULL)

def restore(objects_dir, anchor_path, expected, repo):
    """Recover in a fresh repository using an independently supplied anchor hash."""
    a = load_anchor(anchor_path, expected)
    bundle = objects_dir / BUNDLE_NAME
    require(file_digest(bundle) == (a["bundle_sha256"], a["bundle_bytes"]), "prepared bundle mismatch")
    init(repo)
    git(repo, "bundle", "verify", str(bundle.resolve()))
    require(set(git(repo,"bundle","list-heads",str(bundle.resolve())).splitlines()) ==
        {a["child"]+" "+REF, a["tag"]+" "+TAG}, "bundle ref mismatch")
    git(repo,"fetch","--no-tags",str(bundle.resolve()),REF+":"+REF,TAG+":"+TAG)
    require(file_digest(bundle) == (a["bundle_sha256"], a["bundle_bytes"]), "bundle changed during recovery")
    readback(repo,str(repo.resolve()),a["child"],a["tag"],a["retention_sha256"])
    return a

def classify(repo, remote, child, tag, retention_sha):
    """Read-only classification after uncertain transport. Never authorizes retry."""
    require(all(hexid(x,40) for x in (child,tag)) and hexid(retention_sha,64),
            "independent anchors required")
    require(remote == LIVE_URL or (Path(remote).is_absolute() and Path(remote).is_dir()),
            "restricted recovery endpoint required")
    result = dict(outcome="indeterminate", retry_authorized=False,
                  publication_authorized=False, resolution_authorized=False)
    try:
        first = remote_refs(repo,remote)
        if first == {REF:child,TAG:tag}:
            readback(repo,remote,child,tag,retention_sha)
            outcome = "prepared-transaction-verified"
        elif first == {REF:BOOTSTRAP}:
            outcome = "original-head-observed"
        else:
            outcome = "conflicting-or-partial-refs"
        if remote_refs(repo,remote) == first:
            result["outcome"] = outcome
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        pass
    return result

ACCEPTED_TAGS = {
    "refs/tags/preview-rehearsal/atomic-transport-19-05-existing": "217a485f56726c861f3b71d56f09ec8e3510615d",
    "refs/tags/preview-rehearsal/atomic-transport-19-05-partial": "217a485f56726c861f3b71d56f09ec8e3510615d",
    "refs/tags/preview-rehearsal/atomic-transport-19-05-success": "5d3e1d60d03312d48ef13301ac8102c5c82ca3c4",
    "refs/tags/preview-rehearsal/cc748b1a9eba1524ac096511cd6ca6c83f8f972e": "6e5e81248f615b5a61a354e1abcd841fd1af75be",
    "refs/tags/preview-rehearsal/probe-cc748b1a9eba1524ac096511cd6ca6c83f8f972e": "cc748b1a9eba1524ac096511cd6ca6c83f8f972e"
}
ACCEPTED_REHEARSAL_HEADS = {
    "refs/heads/review/atomic-transport-19-05-existing": "2be75fcf6f0c4a3a91407bb802152fc42fe76b7e",
    "refs/heads/review/atomic-transport-19-05-partial": "2be75fcf6f0c4a3a91407bb802152fc42fe76b7e",
    "refs/heads/review/atomic-transport-19-05-stale": "e44bb5764d15d0db29f50b56b2b074449a0d60e2",
    "refs/heads/review/atomic-transport-19-05-success": "e44bb5764d15d0db29f50b56b2b074449a0d60e2"
}

def verify_inventory(rows, expected):
    require(len(rows)==len(expected) and {x["ref"]:x["object"]["sha"] for x in rows}==expected,
            "remote reference inventory changed")

def isolation(token):
    workflow = get("/actions/workflows/pages.yml",token)
    require(workflow.get("id") == 470545807 and workflow.get("state") == "disabled_manually",
            "production workflow must remain disabled")
    require(get("/git/ref/heads/pages-snapshots",token)["object"]["sha"] == BOOTSTRAP,
            "live journal changed")
    verify_inventory(get("/git/matching-refs/tags/preview-",token), ACCEPTED_TAGS)
    verify_inventory(get("/git/matching-refs/heads/review/atomic-transport-19-05-",token), ACCEPTED_REHEARSAL_HEADS)

def restricted_context():
    event, ref = os.environ.get("GITHUB_EVENT_NAME"), os.environ.get("GITHUB_REF")
    require(not LIVE_ENABLED and os.environ.get("GITHUB_ACTIONS") == "true"
        and os.environ.get("GITHUB_REPOSITORY") == "saturnaxis/ModernPhysics"
        and ((ref == BRANCH and event in ("push","workflow_dispatch"))
             or (ref == "refs/heads/main" and event == "workflow_dispatch")),
        "restricted GitHub read-only rehearsal context required")
    require(subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
        == os.environ.get("GITHUB_SHA"), "checkout identity mismatch")

def hosted_prepare(token, objects_dir, anchor_dir):
    isolation(token)
    run = get(f"/actions/runs/{EVIDENCE_RUN}",token)
    require(run.get("id")==EVIDENCE_RUN and run.get("head_sha")==EVIDENCE_SOURCE
        and run.get("workflow_id")==475001511
        and run.get("path")==".github/workflows/trusted-bootstrap-evidence.yml"
        and run.get("conclusion")=="success" and run.get("run_attempt")==1, "collector run mismatch")
    artifact(get(f"/actions/artifacts/{EVIDENCE_ARTIFACT}",token),
        EVIDENCE_ARTIFACT,EVIDENCE_RUN,EVIDENCE_SOURCE,ARCHIVE_SHA,"bootstrap-evidence")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        archive = root/"evidence.zip"
        download(EVIDENCE_ARTIFACT,token,archive,ARCHIVE_SHA)
        with zipfile.ZipFile(archive) as z:
            require(z.namelist()==["evidence.json"]
                and z.getinfo("evidence.json").file_size<=2*1024*1024,"invalid archive")
            raw = z.read("evidence.json")
        decode(raw)
        source = root/"source.git"
        init(source)
        git(source,"fetch","--no-tags",LIVE_URL,REF+":"+REF)
        child,tag,h = prepare(SnapshotJournal(source),raw)
        anchor_sha = custody(source,child,tag,h,objects_dir,anchor_dir)
    isolation(token)
    return anchor_sha

def hosted_recover(token, objects_dir, anchor_path, expected):
    isolation(token)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        source = root/"fresh.git"
        a = restore(objects_dir,anchor_path,expected,source)
        remote = root/"disposable.git"
        init(remote)
        git(remote,"fetch","--no-tags",str(source),BOOTSTRAP+":"+REF)
        args = (source,str(remote),a["child"],a["tag"],a["retention_sha256"])
        require(classify(*args)["outcome"] == "original-head-observed","pending classification failed")
        transport(*args)
        require(classify(*args)["outcome"] == "prepared-transaction-verified","recovery classification failed")
        print("OPERATIONAL_REHEARSAL",a["child"],a["tag"],a["retention_sha256"],expected,
              "fresh retained objects; exact leases; disposable local transport only")
    isolation(token)

if __name__ == "__main__":
    restricted_context()
    token = os.environ["GH_TOKEN"]
    if len(sys.argv) == 4 and sys.argv[1] == "prepare":
        sha = hosted_prepare(token,Path(sys.argv[2]),Path(sys.argv[3]))
        print("INDEPENDENT_ANCHOR_SHA256",sha)
        with open(os.environ["GITHUB_OUTPUT"],"a",encoding="utf-8") as f:
            f.write("anchor_sha="+sha+"\n")
    elif len(sys.argv) == 5 and sys.argv[1] == "recover":
        hosted_recover(token,Path(sys.argv[2]),Path(sys.argv[3]),sys.argv[4])
    else:
        raise ValueError("only restricted prepare or recover rehearsal permitted")
