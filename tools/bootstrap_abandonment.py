"""Inactive administrative abandonment: local rehearsal only, no remote writes."""
import json, os, subprocess, tempfile, zipfile, sys
from pathlib import Path
from bootstrap_evidence import current, association, require, PENDING, get, artifact
from production_bootstrap import RUN, ARTIFACT, SOURCE, SHA
from authoritative_reconciliation import pending_anchor, PRODUCTION_ANCHOR
from deployment_evidence import BOOTSTRAP
from preview_transaction import SnapshotJournal, REF, ZERO
from publish_preview import canonical, digest
from retrieve_preview_candidate import download

EVIDENCE_RUN = 52883964773
EVIDENCE_ARTIFACT = 18296930403
EVIDENCE_SOURCE = "19e014fdf9306e336d288563e9550e71174c7c02"
EVIDENCE_SHA = "e688e620cbe2bb978bb866043d41505e70cd0f7780ca17de6a0e31ea23b922e1"
ARCHIVE_SHA = "22e3d219c388162aa215c14039cd84c6a6adae756093d5335242739ef7a2b559"
KEYS = set("mode publication_authorized resolution_authorized historical_run original_artifact original_mode pinned_original retained_artifact production production_anchor snapshot_head pending_anchor pages deployments statuses native_deployment_id native generic_deployment_id deployment_association".split())

def decode(raw):
    require(type(raw) is bytes and len(raw)<=2*1024*1024 and digest(raw)==EVIDENCE_SHA,"approved evidence digest mismatch")
    e=json.loads(raw)
    require(type(e) is dict and set(e)==KEYS and canonical(e)==raw,"invalid canonical evidence")
    require(e["mode"]=="bootstrap-evidence-only" and e["publication_authorized"] is False and e["resolution_authorized"] is False,"invalid evidence authority")
    require(e["snapshot_head"]==BOOTSTRAP and e["pending_anchor"]==PENDING and e["production_anchor"]==PRODUCTION_ANCHOR,"evidence anchor mismatch")
    require(digest(canonical(e["production"]))==PRODUCTION_ANCHOR and len(e["production"]["files"])==325,"production inventory mismatch")
    require(e["pinned_original"]==dict(id=ARTIFACT,run=RUN,source=SOURCE,sha256=SHA,prior_byte_equality_run=52862046244),"original provenance mismatch")
    require(e["original_mode"] in ("direct-original","retained-original-expired","retained-original-metadata-unavailable"),"invalid archive continuity")
    run=e["historical_run"]
    require(run.get("head_sha")==SOURCE and run.get("conclusion")=="success" and run.get("path")==".github/workflows/pages.yml" and run.get("head_branch")=="main","historical run mismatch")
    dep=current(e["pages"],e["deployments"],e["statuses"],e["native"])
    require(dep==e["generic_deployment_id"]==8946264017 and e["native_deployment_id"]==SOURCE,"deployment identity mismatch")
    require(association(run,e["deployments"][0],e["statuses"],e["native"],SOURCE,SOURCE,RUN)==e["deployment_association"],"association mismatch")
    return e

def proposal(journal, expected, raw, disposition):
    require(disposition=="administrative-abandonment-rehearsal","explicit rehearsal disposition required")
    require(expected==BOOTSTRAP and journal.head()==expected,"stale or non-bootstrap head")
    e=decode(raw)
    require(pending_anchor(journal,expected)==PENDING,"pending anchor mismatch")
    require(journal.state(expected)==dict(anchor=PENDING,previous=ZERO,status="pending"),"unexpected pending state")
    record=json.loads(journal.git("show",expected+":publication.json"))
    require(record["production"]==e["production"],"journal evidence mismatch")
    for name,sha in record["site"].items():
        data=subprocess.check_output(["git","--git-dir",str(journal.repo),"show",expected+":site/"+name])
        require(digest(data)==sha,"journal byte mismatch: "+name)
    require(journal.head()==expected,"head changed during preparation")
    return dict(status="abandoned",anchor=PENDING,previous=expected,
                disposition="administrative-abandonment",evidence_run=EVIDENCE_RUN,
                evidence_artifact=EVIDENCE_ARTIFACT,evidence_sha256=EVIDENCE_SHA,
                production_anchor=PRODUCTION_ANCHOR,original_mode=e["original_mode"],
                deployment_association=e["deployment_association"],
                publication_authorized=False,resolution_authorized=False,
                combined_deployment_outcome=None)

def rehearse(journal, expected, raw, disposition):
    """Append only to a disposable bare repository with no remotes."""
    state=proposal(journal,expected,raw,disposition)
    require(not journal.git("remote"),"remote journal prohibited")
    with tempfile.TemporaryDirectory() as tmp:
        env=dict(os.environ,GIT_INDEX_FILE=str(Path(tmp)/"index"),
                 GIT_AUTHOR_NAME="ModernPhysics rehearsal",GIT_AUTHOR_EMAIL="rehearsal@invalid",
                 GIT_COMMITTER_NAME="ModernPhysics rehearsal",GIT_COMMITTER_EMAIL="rehearsal@invalid")
        journal.git("read-tree",expected,env=env)
        blob=journal.git("hash-object","-w","--stdin",data=canonical(state))
        journal.git("update-index","--cacheinfo","100644",blob,"state.json",env=env)
        tree=journal.git("write-tree",env=env)
        child=journal.git("commit-tree",tree,"-p",expected,"-m","Administrative abandonment rehearsal",env=env)
        require(journal.git("diff-tree","--no-commit-id","--name-only","-r",expected,child)=="state.json","unexpected journal mutation")
        require(journal.git("rev-list","--parents","-n","1",child)==child+" "+expected,"unexpected ancestry")
        require(journal.state(child)==state,"resolution readback mismatch")
        journal.git("update-ref",REF,child,expected)
        require(journal.head()==child and journal.last_committed(child) is None,"abandonment cannot become committed baseline")
        return child,state

def hosted(token):
    run=get(f"/actions/runs/{EVIDENCE_RUN}",token)
    require(run.get("id")==EVIDENCE_RUN and run.get("head_sha")==EVIDENCE_SOURCE and run.get("workflow_id")==475001511 and run.get("path")==".github/workflows/trusted-bootstrap-evidence.yml" and run.get("conclusion")=="success" and run.get("run_attempt")==1,"collector run mismatch")
    a=get(f"/actions/artifacts/{EVIDENCE_ARTIFACT}",token)
    artifact(a,EVIDENCE_ARTIFACT,EVIDENCE_RUN,EVIDENCE_SOURCE,ARCHIVE_SHA,"bootstrap-evidence")
    def head():
        return get("/git/ref/heads/pages-snapshots",token)["object"]["sha"]
    require(head()==BOOTSTRAP,"live journal changed")
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp); archive=root/"evidence.zip"
        download(EVIDENCE_ARTIFACT,token,archive,ARCHIVE_SHA)
        with zipfile.ZipFile(archive) as z:
            require(z.namelist()==["evidence.json"] and z.getinfo("evidence.json").file_size<=2*1024*1024,"invalid evidence archive")
            raw=z.read("evidence.json")
        decode(raw)
        repo=root/"journal.git"
        subprocess.run(["git","init","--bare",str(repo)],check=True)
        subprocess.run(["git","--git-dir",str(repo),"fetch","--no-tags","https://github.com/saturnaxis/ModernPhysics.git",REF+":"+REF],check=True)
        journal=SnapshotJournal(repo)
        child,state=rehearse(journal,BOOTSTRAP,raw,"administrative-abandonment-rehearsal")
        try:
            rehearse(journal,BOOTSTRAP,raw,"administrative-abandonment-rehearsal")
        except ValueError as exc:
            require(str(exc)=="stale or non-bootstrap head","unexpected duplicate rejection")
        else:
            raise ValueError("duplicate abandonment accepted")
        require(head()==BOOTSTRAP,"live journal changed during rehearsal")
        print("BOOTSTRAP_ABANDONMENT_REHEARSAL:",child,digest(canonical(state)),"325 production files; local append only; duplicate rejected")

if __name__=="__main__":
    try:
        hosted(os.environ["GH_TOKEN"])
    except Exception as exc:
        print("BOOTSTRAP_ABANDONMENT_REJECT:",type(exc).__name__,str(exc),file=sys.stderr)
        sys.exit(42)
