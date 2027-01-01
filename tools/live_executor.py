"""Pinned live executor candidate. No enabled workflow or CLI write entry point."""
import os, json, subprocess, zipfile
from pathlib import Path
from bootstrap_resolution import REF,TAG,BOOTSTRAP,LIVE_URL,require,remote_refs
from bootstrap_operational import restore, isolation, classify, exclusive_bytes
from bootstrap_evidence import collect
from retrieve_preview_candidate import download
from publish_preview import canonical,digest
from live_disposition_preparation import atomic_command
ARTIFACT=18345151105
RUN=53000859113
SOURCE="5e37c987136f6b2a6967be1532aca73b2489bc10"
ARCHIVE="a3d97a708eec6c61153d880fc429c12b63329e61a7fdc74f2b0074ea6872ec30"
ANCHOR="148d6c24051f10b2e7aa90d8a610fd55b73e2f4623763ec603d79ac33f425cf1"
BUNDLE="4b99d5efc59bf41a2236772cbdca9ce9e8ec9debaeae91fa5c907247a7139a90"
CHILD="6c9338af7418d390f048571250e0ae8d40d851a7"
TAG_OBJECT="b594cc607daf8dcc2b6dfc8efc6a11590e9e54a2"
RETENTION="8f63e674be3e9d3936766cda8b8fb2c49f6aa2ed9fc0e43bf6b1b6ff20d44365"
EVIDENCE="e688e620cbe2bb978bb866043d41505e70cd0f7780ca17de6a0e31ea23b922e1"
ENABLED=False
APPROVAL=dict(artifact=ARTIFACT,parent=BOOTSTRAP,child=CHILD,tag=TAG_OBJECT,bundle_sha256=BUNDLE,custody_anchor_sha256=ANCHOR,retention_sha256=RETENTION,evidence_sha256=EVIDENCE)
from bootstrap_abandonment import get,artifact

def recover_exact(root,token):
    root=Path(root); root.mkdir()
    def check():
        run=get(f"/actions/runs/{RUN}",token)
        require(run["head_sha"]==SOURCE and run["workflow_id"]==475865123 and run["run_attempt"]==1 and run["conclusion"]=="success","preparation run mismatch")
        artifact(get(f"/actions/artifacts/{ARTIFACT}",token),ARTIFACT,RUN,SOURCE,ARCHIVE,"live-disposition-preparation")
    check()
    download(ARTIFACT,token,root/"archive.zip",ARCHIVE)
    with zipfile.ZipFile(root/"archive.zip") as z:
        names=z.namelist()
        require(len(names)==len(set(names)) and set(names)=={"anchor/anchor.json","objects/prepared.bundle","refresh/evidence.json","refresh/diagnostic.json","proposal.json"},"unexpected custody entries")
        for name in names:
            require(z.getinfo(name).file_size<=100*1024**2,"custody entry limit")
            p=root/name; p.parent.mkdir(exist_ok=True); exclusive_bytes(p,z.read(name))
    a=restore(root/"objects",root/"anchor/anchor.json",ANCHOR,root/"repo.git")
    require(all(a[k]==v for k,v in dict(child=CHILD,tag=TAG_OBJECT,bundle_sha256=BUNDLE,retention_sha256=RETENTION).items()),"prepared identity mismatch")
    require(digest((root/"refresh/evidence.json").read_bytes())==EVIDENCE,"evidence mismatch")
    p=json.loads((root/"proposal.json").read_bytes())
    require(p["command"]==atomic_command(CHILD,TAG_OBJECT) and p["resolution_authorized"] is False and p["publication_authorized"] is False,"proposal mismatch")
    check()
    return root/"repo.git"

def execute(root,token,approval):
    require(ENABLED and approval==APPROVAL,"live execution disabled or approval mismatch")
    require(os.environ.get("GITHUB_ACTIONS")=="true" and os.environ.get("GITHUB_REPOSITORY")=="saturnaxis/ModernPhysics" and os.environ.get("GITHUB_REF")=="refs/heads/main" and os.environ.get("GITHUB_EVENT_NAME")=="workflow_dispatch" and os.environ.get("GITHUB_RUN_ATTEMPT")=="1","restricted context")
    root=Path(root)
    isolation(token)
    repo=recover_exact(root,token)
    collect(root/"current",token)
    require(digest((root/"current/evidence.json").read_bytes())==EVIDENCE,"current evidence changed")
    isolation(token)
    require(remote_refs(repo,LIVE_URL)=={REF:BOOTSTRAP},"stale remote")
    exclusive_bytes(root/"intent.json",canonical(APPROVAL))
    import base64
    env=dict(os.environ,GIT_TERMINAL_PROMPT="0",GIT_CONFIG_COUNT="1",GIT_CONFIG_KEY_0="http.https://github.com/.extraheader",GIT_CONFIG_VALUE_0="AUTHORIZATION: basic "+base64.b64encode(("x-access-token:"+token).encode()).decode())
    try:
        p=subprocess.run(["git","--git-dir",str(repo),*atomic_command(CHILD,TAG_OBJECT)[1:]],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=120)
        code=p.returncode
    except (OSError,subprocess.SubprocessError):
        code=None
    result=classify(repo,LIVE_URL,CHILD,TAG_OBJECT,RETENTION)
    result["exit_code"]=code
    exclusive_bytes(root/"outcome.json",canonical(result))
    require(result["outcome"]=="prepared-transaction-verified","unresolved outcome; no retry")
    return result

if __name__=="__main__":
    isolation(os.environ["GH_TOKEN"])
    recover_exact(Path(os.environ["RUNNER_TEMP"])/"pinned-disposition",os.environ["GH_TOKEN"])
    isolation(os.environ["GH_TOKEN"])
    print("PINNED_DISPOSITION_RECOVERED",CHILD,TAG_OBJECT)
