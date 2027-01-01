"""Inactive atomic journal resolution transport; no live CLI or activation."""
import json, subprocess, tempfile, os, zipfile
from pathlib import Path
from bootstrap_abandonment import (decode, proposal, rehearse, EVIDENCE_SHA,
    EVIDENCE_RUN, EVIDENCE_ARTIFACT, EVIDENCE_SOURCE, ARCHIVE_SHA, get, artifact, download)
from deployment_evidence import require, hexid, BOOTSTRAP
from preview_transaction import SnapshotJournal, REF
from publish_preview import canonical, digest

LIVE_ENABLED = False
LIVE_URL = "https://github.com/saturnaxis/ModernPhysics.git"
TAG = "refs/tags/preview-retention/bootstrap-abandonment-" + BOOTSTRAP

def git(repo, *args, data=None):
    return subprocess.check_output(["git","--git-dir",str(repo),*args],input=data).decode().strip()

def remote_refs(repo, remote):
    refs={}
    for row in git(repo,"ls-remote","--refs",remote,REF,TAG).splitlines():
        sha,ref=row.split("\t")
        require(ref in (REF,TAG) and ref not in refs and hexid(sha,40),"invalid remote refs")
        refs[ref]=sha
    return refs

def verify_child(repo, child, state):
    require(hexid(child,40),"invalid child")
    require(git(repo,"rev-list","--parents","-n","1",child)==child+" "+BOOTSTRAP,"invalid ancestry")
    require(git(repo,"diff-tree","--no-commit-id","--name-only","-r",BOOTSTRAP,child)=="state.json","unexpected tree change")
    raw=subprocess.check_output(["git","--git-dir",str(repo),"show",child+":state.json"])
    require(raw==canonical(state),"state mismatch")

def prepare(journal, raw):
    child,state=rehearse(journal,BOOTSTRAP,raw,"administrative-abandonment-rehearsal")
    verify_child(journal.repo,child,state)
    bundle=canonical(dict(schema=1,mode="bootstrap-abandonment-retention",parent=BOOTSTRAP,
                          child=child,state=state,evidence=json.loads(raw),evidence_sha256=EVIDENCE_SHA))
    require(len(bundle)<=4*1024*1024,"retention size limit")
    name=TAG.removeprefix("refs/tags/")
    git(journal.repo,"-c","user.name=ModernPhysics resolution","-c","user.email=resolution@invalid",
        "tag","-a",name,child,"--cleanup=verbatim","-F","-",data=bundle+b"\n")
    return child,git(journal.repo,"rev-parse",TAG),digest(bundle)

def readback(repo, remote, child, tag, expected_hash):
    require(all(hexid(x,40) for x in (child,tag)) and hexid(expected_hash,64),"independent anchors required")
    require(remote_refs(repo,remote)=={REF:child,TAG:tag},"remote refs mismatch")
    with tempfile.TemporaryDirectory() as tmp:
        fresh=Path(tmp)/"fresh.git"
        subprocess.run(["git","init","--bare",str(fresh)],check=True,stdout=subprocess.DEVNULL)
        git(fresh,"fetch","--no-tags",remote,REF+":"+REF,TAG+":"+TAG)
        require(git(fresh,"rev-parse",REF)==child and git(fresh,"rev-parse",TAG)==tag,"fresh refs mismatch")
        require(git(fresh,"cat-file","-t",tag)=="tag" and git(fresh,"rev-parse",TAG+"^{}")==child,"tag target mismatch")
        raw=subprocess.check_output(["git","--git-dir",str(fresh),"cat-file","tag",tag]).split(b"\n\n",1)[1]
        require(raw.endswith(b"\n") and len(raw)<=4*1024*1024+1,"invalid tag message")
        raw=raw[:-1]
        require(digest(raw)==expected_hash,"retention digest mismatch")
        b=json.loads(raw)
        require(canonical(b)==raw and set(b)=={"schema","mode","parent","child","state","evidence","evidence_sha256"} and b["schema"]==1 and b["mode"]=="bootstrap-abandonment-retention" and b["parent"]==BOOTSTRAP and b["child"]==child and b["evidence_sha256"]==EVIDENCE_SHA,"bundle mismatch")
        evidence=canonical(b["evidence"])
        decode(evidence)
        git(fresh,"update-ref","-d",TAG,tag)
        git(fresh,"update-ref",REF,BOOTSTRAP,child)
        state=proposal(SnapshotJournal(fresh),BOOTSTRAP,evidence,"administrative-abandonment-rehearsal")
        require(b["state"]==state,"resolution binding mismatch")
        verify_child(fresh,child,state)
    require(remote_refs(repo,remote)=={REF:child,TAG:tag},"remote changed during recovery")
    return {"status":"abandoned","publication_authorized":False,"resolution_authorized":False}

def atomic_local_push(repo, remote, child, tag):
    """Exactly one atomic push, restricted to a disposable local path."""
    require(Path(remote).is_absolute() and Path(remote).is_dir(), "local rehearsal remote required")
    require(all(hexid(x,40) for x in (child,tag)), "invalid prepared identities")
    git(repo,"-c","protocol.allow=never","-c","protocol.file.allow=always",
        "push","--atomic","--force-with-lease="+REF+":"+BOOTSTRAP,
        "--force-with-lease="+TAG+":",remote,child+":"+REF,tag+":"+TAG)

def transport(repo, remote, child, tag, expected_hash, *, live=False):
    if live:
        require(LIVE_ENABLED and remote==LIVE_URL,"live resolution disabled")
    else:
        require(Path(remote).is_absolute() and Path(remote).is_dir(),"local rehearsal remote required")
    require(hexid(expected_hash,64) and hexid(child,40) and hexid(tag,40),"independent anchors required")
    require(remote_refs(repo,remote)=={REF:BOOTSTRAP},"stale head or existing retention")
    require(git(repo,"rev-list","--parents","-n","1",child)==child+" "+BOOTSTRAP,"invalid ancestry")
    require(git(repo,"rev-parse",TAG)==tag and git(repo,"rev-parse",TAG+"^{}")==child,"tag mismatch")
    with tempfile.TemporaryDirectory() as tmp:
        mirror=Path(tmp)/"mirror.git"
        subprocess.run(["git","init","--bare",str(mirror)],check=True,stdout=subprocess.DEVNULL)
        git(mirror,"fetch","--no-tags",str(Path(repo).resolve()),child+":"+REF,TAG+":"+TAG)
        readback(repo,str(mirror),child,tag,expected_hash)
    # Exact old branch and absent tag leases; atomic update or neither.
    # Never automatically retry an ambiguous push.
    # Live transport remains disabled; no network push entry point.
    require(not live, "live resolution disabled")
    atomic_local_push(repo,remote,child,tag)
    return readback(repo,remote,child,tag,expected_hash)

def hosted(token):
    run=get(f"/actions/runs/{EVIDENCE_RUN}",token)
    require(run.get("id")==EVIDENCE_RUN and run.get("head_sha")==EVIDENCE_SOURCE and run.get("workflow_id")==475001511 and run.get("path")==".github/workflows/trusted-bootstrap-evidence.yml" and run.get("conclusion")=="success" and run.get("run_attempt")==1,"collector run mismatch")
    artifact(get(f"/actions/artifacts/{EVIDENCE_ARTIFACT}",token),EVIDENCE_ARTIFACT,EVIDENCE_RUN,EVIDENCE_SOURCE,ARCHIVE_SHA,"bootstrap-evidence")
    def head(): return get("/git/ref/heads/pages-snapshots",token)["object"]["sha"]
    require(head()==BOOTSTRAP,"live journal changed")
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp); archive=root/"evidence.zip"
        download(EVIDENCE_ARTIFACT,token,archive,ARCHIVE_SHA)
        with zipfile.ZipFile(archive) as z:
            require(z.namelist()==["evidence.json"] and z.getinfo("evidence.json").file_size<=2*1024*1024,"invalid archive")
            raw=z.read("evidence.json")
        decode(raw)
        repo=root/"source.git"; remote=root/"remote.git"
        for p in (repo,remote): subprocess.run(["git","init","--bare",str(p)],check=True)
        git(repo,"fetch","--no-tags",LIVE_URL,REF+":"+REF)
        git(remote,"fetch","--no-tags",str(repo),REF+":"+REF)
        child,tag,h=prepare(SnapshotJournal(repo),raw)
        def reject(fn, message):
            try: fn()
            except ValueError as e: require(message in str(e),"unexpected rejection: "+str(e))
            else: raise ValueError("unexpected acceptance")
        reject(lambda: transport(repo,str(remote),child,tag,"0"*64),"digest mismatch")
        require(remote_refs(repo,str(remote))=={REF:BOOTSTRAP},"failed preflight changed remote")
        result=transport(repo,str(remote),child,tag,h)
        require(result==readback(repo,str(remote),child,tag,h),"fresh recovery mismatch")
        reject(lambda: transport(repo,str(remote),child,tag,h),"stale head")
        reject(lambda: readback(repo,str(remote),child,tag,"0"*64),"digest mismatch")
        require(head()==BOOTSTRAP,"live journal changed")
        print("BOOTSTRAP_RESOLUTION_REHEARSAL:",child,tag,h,"atomic local remote; fresh recovery; stale and digest rejection")

if __name__=="__main__":
    hosted(os.environ["GH_TOKEN"])
