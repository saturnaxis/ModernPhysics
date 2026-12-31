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
