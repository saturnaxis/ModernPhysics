"""Offline recovery proposal; never writes a remote or claims native success."""
import json
import zipfile
from pathlib import Path
from publish_preview import digest, canonical
from deployment_evidence import require
HEAD="e167f22d08cce7a184c727bbc29b81bd516ee396"
ARCHIVE="545bea56792482e4580a4d723f29fe818ae6d957ce9ec39f986afe691a962bce"
COMBINED="a579a3e8ede255cc26ba8373b0c28a5e81155b8c2ba7649535532613e0cd6a1a"
def proposal(raw, journal, tx):
    require(digest(raw)==ARCHIVE,"unapproved recovery evidence")
    import io
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        require(z.testzip() is None,"corrupt evidence")
        names=z.namelist()
        def read(name):
            matches=[n for n in names if n.rsplit("/",1)[-1]==name]
            require(len(matches)==1,"ambiguous evidence")
            return json.loads(z.read(matches[0]))
        report=read("fingerprints.json")
        auth=read("authenticated.json")
    require(report["archive_sha256"]==COMBINED and report["journal_unchanged"] is True
            and report["all_match"] is True and report["reconciliation_authorized"] is False,"invalid recovery report")
    rows=report["files"]
    expected={x["path"]:x["expected"] for x in rows}
    require(len(rows)==len(expected)==652 and all(x["match"] is True and x["actual"]==x["expected"] for x in rows),"fingerprint mismatch")
    require(sum(n.startswith("preview/") for n in expected)==327,"preview inventory mismatch")
    require(auth["actions/runs/53023448382"]["data"]["conclusion"]=="failure","historical run changed")
    require(auth["git/ref/heads/pages-snapshots"]["data"]["object"]["sha"]==HEAD,"historical journal mismatch")
    require(journal.head()==HEAD and journal.state(HEAD)["status"]=="pending","stale journal")
    manifest=json.loads((Path(tx)/"publication.json").read_bytes())
    require(manifest["site"]==expected,"journal inventory differs from live evidence")
    return dict(mode="content-verified-administrative-recovery",head=HEAD,
                evidence_sha256=ARCHIVE,combined_sha256=COMBINED,
                native_receipt=None,original_run=53023448382,original_conclusion="failure",
                deployment_success_claimed=False,publication_authorized=False,
                site_inventory_sha256=digest(canonical(expected)))

def check_authorization(approval, sha, authorization):
    require(approval=={"head":HEAD,"evidence_sha256":ARCHIVE},"incorrect recovery approval")
    require(authorization=="content-recovery:"+sha+":"+digest(canonical(approval)),"authorization missing")

def check_fresh(rows, expected):
    require(len(rows)==len(expected) and {x["path"]:x["expected"] for x in rows}==expected
            and all(x["match"] is True and x.get("actual")==x["expected"] for x in rows),"fresh live fingerprint mismatch")

def execute():
    import os
    import subprocess
    import concurrent.futures
    import activation_runtime as runtime
    from collect_publication_recovery import fingerprint
    from bootstrap_resolution import LIVE_URL
    token=os.environ["GH_TOKEN"]
    event=json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())["inputs"]
    approval=json.loads(event["approval"])
    check_authorization(approval,os.environ["GITHUB_SHA"],os.environ.get("MP_AUTHORIZATION"))
    context=runtime.admin_context(token,".github/workflows/content-recovery.yml","modernphysics-activation",approval)
    require(subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==context["publisher_sha"],"checkout mismatch")
    runtime.ACTIVE=True
    root=Path(os.environ["RUNNER_TEMP"])/"content-recovery"
    root.mkdir()
    transport=runtime.JournalTransport(root/"journal.git",LIVE_URL,token)
    journal=transport.clone(HEAD)
    tx=root/"tx"
    manifest=runtime.materialize(journal,HEAD,tx)
    raw=subprocess.check_output(["gh","api","--method","GET","repos/saturnaxis/ModernPhysics/actions/artifacts/18353004449/zip"])
    record=proposal(raw,journal,tx)
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        rows=list(pool.map(fingerprint,sorted(manifest["site"].items())))
    check_fresh(rows,manifest["site"])
    require(transport.head()==HEAD,"remote head changed")
    state=journal.state(HEAD)
    record["fresh_fingerprints_sha256"]=digest(canonical(rows))
    record["fresh_fingerprints"]=rows
    record["administrator_context"]=context
    child=journal._append(HEAD,tx,state["anchor"],{**state,"previous":HEAD,"status":"content-recovered","recovery":record})
    transport.append(HEAD,child)
    print("CONTENT_RECOVERY",child,digest(canonical(record)))
if __name__=="__main__":
    execute()
