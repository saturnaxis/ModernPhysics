"""Inactive publisher installation candidate; exact development provenance."""
import json
from pathlib import Path
from bootstrap_abandonment import get,require
from preview_integration import check_run,prepare_snapshot,recover
from retrieve_preview_candidate import download,validate
from trusted_preview import extract
from trusted_publisher import require_full,publication_lock
from authoritative_reconciliation import PRODUCTION_ANCHOR,pending_anchor
from publish_preview import canonical,digest,verify
from live_executor import CHILD,TAG_OBJECT,RETENTION
from bootstrap_resolution import readback,LIVE_URL,TAG,REF
BRANCH="development/focused/chapter04-validation"
WORKFLOW=475177135
ACTIVATED=False

def inspect(approval,token,work):
    require(set(approval)=={"source","run_id","attempt","artifact_id","sha256"},"exact approval required")
    def check():
        require(get("/git/ref/heads/"+BRANCH,token)["object"]["sha"]==approval["source"],"development head mismatch")
        run=get(f'/actions/runs/{approval["run_id"]}',token)
        art=get(f'/actions/artifacts/{approval["artifact_id"]}',token)
        require(run["path"]==".github/workflows/preview-fast-track.yml" and run["event"]=="push" and run["run_attempt"]==approval["attempt"]
                and run["id"]==approval["run_id"] and run.get("repository",{}).get("id")==487560633
                and run.get("head_repository",{}).get("id")==487560633,"candidate workflow mismatch")
        require(check_run(run,art,approval["source"],BRANCH,WORKFLOW)==approval["sha256"],"candidate digest mismatch")
        validate(art,approval["artifact_id"],approval["run_id"],approval["attempt"],approval["source"],BRANCH,approval["sha256"])
    check()
    work=Path(work); work.mkdir()
    download(approval["artifact_id"],token,work/"candidate.zip",approval["sha256"])
    record=extract(work/"candidate.zip",work/"candidate")
    require(record["source"]==approval["source"],"candidate source mismatch")
    require_full(json.loads((work/"candidate/validation.json").read_bytes()),approval["source"])
    check()
    return record

def stage_abandoned(journal,production,production_record,candidate,record,tx,lock):
    with publication_lock(lock):
        require(journal.head()==CHILD,"expected abandoned head required")
        readback(journal.repo,LIVE_URL,CHILD,TAG_OBJECT,RETENTION)
        require(journal.last_committed(CHILD) is None,"unexpected committed baseline")
        verify(production,production_record,PRODUCTION_ANCHOR)
        require(len(production_record["files"])==325,"production count mismatch")
        anchor=prepare_snapshot(tx,production,production_record,PRODUCTION_ANCHOR,candidate,record,digest(canonical(record)))
        require(recover(tx,anchor,None)=="reconcile","transaction mismatch")
        head=journal.prepare(CHILD,tx,anchor)
        require(pending_anchor(journal,head)==anchor,"pending binding mismatch")
        return head,anchor

def deployment_gate():
    require(ACTIVATED,"publisher installation inactive")
    raise ValueError("durable remote intent and authenticated outcome installation required")
