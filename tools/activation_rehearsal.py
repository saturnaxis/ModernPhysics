"""Read-only activation primitives; no remote writes or deployment."""
import json, os, tempfile, subprocess
from pathlib import Path
from bootstrap_operational import isolation
from live_executor import recover_exact, ANCHOR, CHILD, TAG_OBJECT, RETENTION
from bootstrap_resolution import REF, TAG, BOOTSTRAP, readback, require
from bootstrap_abandonment import get
from preview_transaction import SnapshotJournal
from trusted_publisher import require_full
from preview_integration import check_run, prepare_snapshot, recover
from retrieve_preview_candidate import download, validate
from trusted_preview import extract, api_json
from publish_preview import canonical, digest, verify
from authoritative_reconciliation import PRODUCTION_ANCHOR, pending_anchor
from live_preview_rehearsal import SOURCE, RUN, ARTIFACT, SHA, metadata

BRANCH = "development/focused/chapter04-validation"
WORKFLOW = 475177135

def current_candidate(approval, token, work):
    """Future trusted caller supplies independently selected exact approval."""
    require(set(approval)=={"source","run_id","attempt","artifact_id","sha256"}, "invalid approval")
    source=approval["source"]
    def check():
        require(get("/git/ref/heads/"+BRANCH,token)["object"]["sha"]==source,"stale development head")
        run=api_json(f'/actions/runs/{approval["run_id"]}',token)
        art=api_json(f'/actions/artifacts/{approval["artifact_id"]}',token)
        require(run.get("path")==".github/workflows/preview-fast-track.yml"
                and run.get("event")=="push" and run.get("id")==approval["run_id"]
                and run.get("run_attempt")==approval["attempt"]
                and run.get("repository",{}).get("id")==487560633
                and run.get("head_repository",{}).get("id")==487560633,"untrusted workflow")
        require(check_run(run,art,source,BRANCH,WORKFLOW)==approval["sha256"],"digest mismatch")
        validate(art,approval["artifact_id"],approval["run_id"],approval["attempt"],source,BRANCH,approval["sha256"])
    check()
    work.mkdir()
    download(approval["artifact_id"],token,work/"candidate.zip",approval["sha256"])
    record=extract(work/"candidate.zip",work/"candidate")
    require(record["source"]==source,"source mismatch")
    require_full(json.loads((work/"candidate/validation.json").read_bytes()),source)
    check()
    return record

def continue_abandoned(repo, anchor, production, p, candidate, d, tx):
    """Only disposable local journal; verify exact retained abandonment first."""
    child,tag,h=anchor["child"],anchor["tag"],anchor["retention_sha256"]
    readback(repo,str(repo.resolve()),child,tag,h)
    subprocess.run(["git","--git-dir",str(repo),"update-ref","-d",TAG,tag],check=True)
    journal=SnapshotJournal(repo)
    require(journal.head()==child and journal.state(child)["status"]=="abandoned"
            and journal.last_committed(child) is None,"invalid abandoned baseline")
    verify(production,p,PRODUCTION_ANCHOR)
    require(len(p["files"])==325,"production inventory mismatch")
    a=prepare_snapshot(tx,production,p,PRODUCTION_ANCHOR,candidate,d,digest(canonical(d)))
    require(recover(tx,a,None)=="reconcile","invalid assembly")
    head=journal.prepare(child,tx,a)
    require(pending_anchor(journal,head)==a,"pending mismatch")
    return head,a

def main():
    token=os.environ["GH_TOKEN"]
    isolation(token)
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        h=ANCHOR
        repo=recover_exact(root/"pinned",token)
        a=dict(child=CHILD,tag=TAG_OBJECT,retention_sha256=RETENTION)
        metadata(api_json(f"/actions/runs/{RUN}",token),api_json(f"/actions/artifacts/{ARTIFACT}",token))
        download(ARTIFACT,token,root/"candidate.zip",SHA)
        d=extract(root/"candidate.zip",root/"candidate")
        require_full(json.loads((root/"candidate/validation.json").read_bytes()),SOURCE)
        def show(path):
            return subprocess.check_output(["git","--git-dir",str(repo),"show",BOOTSTRAP+":"+path])
        p=json.loads(show("publication.json"))["production"]
        production=root/"production"
        production.mkdir()
        for name,sha in p["files"].items():
            target=production/name
            require(target.resolve().is_relative_to(production.resolve()),"unsafe path")
            raw=show("site/"+name)
            require(digest(raw)==sha,"production mismatch")
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(raw)
        head,tx=continue_abandoned(repo,a,production,p,root/"candidate/html",d,root/"tx")
        isolation(token)
        report=dict(mode="local-abandoned-continuation",publication_authorized=False,
                    resolution_authorized=False,head=head,transaction=tx,anchor_sha256=h,
                    production_files=len(p["files"]),preview_files=len(d["files"]))
        Path(os.environ["RUNNER_TEMP"],"activation-rehearsal.json").write_bytes(canonical(report))
        print("ACTIVATION_REHEARSAL",canonical(report).decode())

if __name__=="__main__":
    main()
