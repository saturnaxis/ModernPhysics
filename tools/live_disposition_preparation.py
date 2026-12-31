"""Read-only preparation; live execution deliberately unavailable."""
import json, os
from pathlib import Path
from bootstrap_evidence import collect
from bootstrap_operational import hosted_prepare, restore, isolation
from bootstrap_resolution import REF,TAG,BOOTSTRAP,LIVE_URL,remote_refs,require,hexid
from bootstrap_abandonment import decode, EVIDENCE_SHA
from publish_preview import canonical,digest

def atomic_command(child,tag):
    require(hexid(child,40) and hexid(tag,40),"invalid exact identities")
    return ["git","-c","protocol.allow=never","-c","protocol.https.allow=always",
            "push","--atomic","--force-with-lease="+REF+":"+BOOTSTRAP,
            "--force-with-lease="+TAG+":",LIVE_URL,child+":"+REF,tag+":"+TAG]

def execute(*args,**kwargs):
    raise ValueError("Live disposition not authorized or installed")

def main():
    token=os.environ["GH_TOKEN"]
    require(os.environ.get("GITHUB_REF")=="refs/heads/review/live-preview-publication"
            and os.environ.get("GITHUB_REPOSITORY")=="saturnaxis/ModernPhysics","restricted preparation context")
    isolation(token)
    root=Path(os.environ["RUNNER_TEMP"])/"disposition-preparation"
    root.mkdir()
    collect(root/"refresh",token)
    fresh=(root/"refresh/evidence.json").read_bytes()
    # Historical approval is immutable; a refresh may confirm it, not replace it.
    h=hosted_prepare(token,root/"objects",root/"anchor")
    repo=root/"restored.git"
    a=restore(root/"objects",root/"anchor/anchor.json",h,repo)
    import subprocess
    raw=subprocess.check_output(["git","--git-dir",str(repo),"cat-file","tag",a["tag"]]).split(b"\n\n",1)[1]
    old=decode(canonical(json.loads(raw)["evidence"]))
    new=json.loads(fresh)
    for k in ("production","production_anchor","snapshot_head","pending_anchor","generic_deployment_id","native_deployment_id","deployment_association"):
        require(new[k]==old[k],"refreshed evidence mismatch: "+k)
    require(remote_refs(repo,LIVE_URL)=={REF:BOOTSTRAP},"live refs changed")
    isolation(token)
    report=dict(mode="read-only-live-disposition-preparation",parent=BOOTSTRAP,
        child=a["child"],tag=a["tag"],retention_sha256=a["retention_sha256"],
        custody_anchor_sha256=h,bundle_sha256=a["bundle_sha256"],
        historical_evidence_sha256=EVIDENCE_SHA,refreshed_evidence_sha256=digest(fresh),
        command=atomic_command(a["child"],a["tag"]),publication_authorized=False,resolution_authorized=False)
    (root/"proposal.json").write_bytes(canonical(report))
    print("LIVE_DISPOSITION_PROPOSAL",canonical(report).decode())

if __name__=="__main__": main()
