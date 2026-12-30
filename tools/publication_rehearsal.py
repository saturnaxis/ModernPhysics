"""Offline end-to-end rehearsal using accepted historical production and preview.
No deployment, remote Git writes or authoritative deployment claims.
"""
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path
from publish_preview import canonical, digest, inventory, verify
from production_bootstrap import unpack, SHA
from retrieve_preview_candidate import download, retry
from trusted_preview import api_json
from preview_transaction import SnapshotJournal, ZERO, validate_coverage, inspect_candidate
from preview_integration import prepare_snapshot

RUN=52793435475
SOURCE="93fea35bb6bb199fd95173884a249b5be2dfa0a4"
PRODUCTION=18258079875
PREVIEW=18258477479
OUTER="084edab2bd9bec65e3af603b6732a7f67a401e8c36cd728eb67b78c7ec4039e2"
ANCHOR="4f98492407b402918fa2d0105b40ebe31123f116d18efc41479d2db7ac2e493c"

def rehearsal(root, token):
    root=Path(root)
    root.mkdir()
    art=retry(lambda:api_json(f"/actions/artifacts/{PRODUCTION}",token))
    if (art.get("id")!=PRODUCTION or art.get("expired") is not False
        or art.get("digest")!="sha256:"+OUTER or art.get("workflow_run",{}).get("id")!=RUN
        or art.get("workflow_run",{}).get("head_sha")!=SOURCE):
        raise ValueError("retained production provenance mismatch")
    archive=root/"retained.zip"
    retry(lambda:download(PRODUCTION,token,archive,OUTER))
    with zipfile.ZipFile(archive) as z:
        for name in ("production.zip","manifest.json"):
            info=z.getinfo(name)
            if info.file_size>512*1024*1024:
                raise ValueError("oversized retained entry")
            (root/name).write_bytes(z.read(info))
    if digest((root/"production.zip").read_bytes())!=SHA:
        raise ValueError("original archive mismatch")
    p=json.loads((root/"manifest.json").read_bytes())
    files=unpack(root/"production.zip",root/"production")
    verify(root/"production",p,ANCHOR)
    if len(files)!=325 or ".buildinfo" not in files:
        raise ValueError("production inventory mismatch")
    tools=Path(__file__).parent
    manifests=json.loads((tools/"preflight_suites.json").read_text())
    browsers=json.loads((tools/"browser_suites.json").read_text())
    result=inspect_candidate(RUN,PREVIEW,SOURCE,token,root/"inspection",manifests,browsers)
    d=result["record"]
    tx=root/"transaction"
    anchor=prepare_snapshot(tx,root/"production",p,ANCHOR,root/"inspection/candidate/html",d,result["manifest_sha256"])
    actual=inventory(tx/"site")
    if {k:v for k,v in actual.items() if not k.startswith("preview/")}!=files:
        raise ValueError("production changed")
    repo=root/"journal.git"
    subprocess.run(["git","init","--bare",str(repo)],check=True)
    journal=SnapshotJournal(repo)
    pending=journal.prepare(ZERO,tx,anchor)
    journal=SnapshotJournal(repo)
    try:
        journal.reconcile(pending,tx,anchor,None)
    except ValueError:
        pass
    else:
        raise ValueError("unknown outcome accepted")
    if journal.head()!=pending or journal.last_committed(pending) is not None:
        raise ValueError("pending state changed")
    # Explicit synthetic outcome for rehearsal only, never a real deployment receipt.
    final=journal.reconcile(pending,tx,anchor,dict(anchor=anchor,status="success",deployment_id="1"))
    if journal.last_committed(final)[0]!=final:
        raise ValueError("recovery failed")
    receipt=dict(mode="offline-rehearsal",publication_authorized=False,synthetic_outcome=True,
                 production_files=len(files),production_anchor=ANCHOR,preview_source=SOURCE,
                 transaction_anchor=anchor,pending=pending,final=final)
    (root/"receipt.json").write_bytes(canonical(receipt))
    print(json.dumps(receipt,indent=2))

if __name__=="__main__":
    rehearsal(sys.argv[1],os.environ["GH_TOKEN"])
