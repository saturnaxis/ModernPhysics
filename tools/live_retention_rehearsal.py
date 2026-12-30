"""Non-publishing rehearsal using exact accepted candidate and protected Git tag."""
import json, os, subprocess, sys, zipfile
from pathlib import Path
from publication_rehearsal import RUN,SOURCE,PRODUCTION,OUTER,ANCHOR
from production_bootstrap import unpack,SHA
from retrieve_preview_candidate import download,retry
from trusted_preview import api_json
from publish_preview import canonical,digest,inventory,verify
from preview_transaction import SnapshotJournal,ZERO
from trusted_publisher import inspect_approved,stage,ACTIVATED,verify_combined_archive,require_full
from deployment_evidence import hexid
from preview_integration import recover
URL="https://github.com/saturnaxis/ModernPhysics.git"
def require(ok):
    if not ok: raise ValueError("rehearsal invariant failed")
def git(repo,*args,check=True):
    return subprocess.run(["git","--git-dir",str(repo),*args],check=check,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
def prepare(root,token):
    require(not ACTIVATED)
    approval=json.loads(os.environ["VALIDATED_APPROVAL"])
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

    record=inspect_approved(approval,token,root/"inspection")
    repo=root/"journal.git"
    subprocess.run(["git","init","--bare",str(repo)],check=True)
    journal=SnapshotJournal(repo)
    head,anchor=stage(journal,ZERO,root/"production",p,root/"inspection/candidate/html",record,root/"transaction",root/"lock")
    require(inventory(root/"transaction/site")==json.loads((root/"transaction/publication.json").read_bytes())["site"])
    intent=dict(mode="nonpublishing-rehearsal",publication_authorized=False,candidate_approval=approval,snapshot_head=head,transaction_anchor=anchor,production_anchor=ANCHOR)
    (root/"intent.json").write_bytes(canonical(intent))
    print(json.dumps(intent))
def verify_native(root,token,artifact_id,artifact_digest, trusted=False):
    require(not ACTIVATED)
    intent=json.loads((root/"intent.json").read_bytes())
    repo=root/"journal.git"
    head=intent["snapshot_head"]
    journal=SnapshotJournal(repo)
    require(journal.head()==head and journal.state(head)["status"]=="pending")
    def check():
        a=api_json(f"/actions/artifacts/{artifact_id}",token)
        run=api_json("/actions/runs/"+os.environ["GITHUB_RUN_ID"],token)
        require(a["id"]==artifact_id and a["expired"] is False and a["digest"]=="sha256:"+artifact_digest and a["name"]=="rehearsal-native-"+os.environ["GITHUB_RUN_ID"]+"-"+os.environ["GITHUB_RUN_ATTEMPT"] and a["workflow_run"]["id"]==int(os.environ["GITHUB_RUN_ID"]) and a["workflow_run"]["head_sha"]==os.environ["GITHUB_SHA"] and a["workflow_run"]["repository_id"]==487560633 and (not trusted or (run["head_branch"]=="main" and run["event"]=="workflow_dispatch" and run["path"]==".github/workflows/trusted-retention-rehearsal.yml")) and run["run_attempt"]==int(os.environ["GITHUB_RUN_ATTEMPT"]))
    check()
    download(artifact_id,token,root/"native.zip",artifact_digest)
    verify_combined_archive(root/"native.zip",artifact_digest,json.loads((root/"transaction/publication.json").read_bytes())["site"])
    check()
    return intent

def retain(root,token,artifact_id,artifact_digest):
    require(os.environ.get("GITHUB_REF")=="refs/heads/main" and os.environ.get("GITHUB_EVENT_NAME")=="workflow_dispatch")
    intent=verify_native(root,token,artifact_id,artifact_digest, trusted=True)
    repo=root/"journal.git"
    head=intent["snapshot_head"]
    intent.update(artifact_id=artifact_id,artifact_sha256=artifact_digest)
    raw=canonical(intent)
    tag="preview-rehearsal/"+head
    import time
    header=f"object {head}\ntype commit\ntag {tag}\ntagger ModernPhysics rehearsal <rehearsal@invalid> {int(time.time())} +0000\n\n".encode()
    tagsha=subprocess.check_output(["git","--git-dir",str(repo),"mktag"],input=header+raw).decode().strip()
    git(repo,"update-ref","refs/tags/"+tag,tagsha,ZERO)
    require(not git(repo,"ls-remote","--refs",URL,"refs/tags/"+tag).stdout.strip())
    git(repo,"push","--force-with-lease=refs/tags/"+tag+":",URL,"refs/tags/"+tag)
    require(git(repo,"ls-remote","--refs",URL,"refs/tags/"+tag).stdout.strip()==tagsha+"\trefs/tags/"+tag)
    pref="refs/tags/preview-rehearsal/probe-"+head
    git(repo,"update-ref",pref,head,ZERO)
    git(repo,"push","--force-with-lease="+pref+":",URL,pref)
    git(repo,"update-ref",pref,tagsha,head)
    duplicate=git(repo,"push","--force-with-lease="+pref+":",URL,pref,check=False)
    require(duplicate.returncode!=0 and "stale info" in duplicate.stderr)
    update=git(repo,"push","--force-with-lease="+pref+":"+head,URL,pref,check=False)
    require(update.returncode!=0 and "GH013" in update.stderr)
    deletion=git(repo,"push",URL,":"+pref,check=False)
    require(deletion.returncode!=0 and "GH013" in deletion.stderr)
    require(git(repo,"ls-remote","--refs",URL,pref).stdout.strip()==head+"\t"+pref)
    print("Live duplicate, update and deletion rejection verified on dedicated rehearsal probe.")
    custody=dict(intent=intent,tag=tag,tag_sha=tagsha,bundle_sha256=digest(raw))
    (root/"custody.json").write_bytes(canonical(custody))
    print(json.dumps(custody))
def restore(root,custody):
    require(not ACTIVATED)
    c=json.loads(Path(custody).read_bytes())
    intent=c["intent"]
    require(set(intent["candidate_approval"])=={"source","run_id","attempt","artifact_id","sha256"} and hexid(intent["candidate_approval"]["source"],40) and hexid(intent["candidate_approval"]["sha256"],64) and intent["publication_authorized"] is False and intent["mode"]=="nonpublishing-rehearsal")
    head=intent["snapshot_head"]
    require(hexid(head,40) and hexid(c["tag_sha"],40) and hexid(c["bundle_sha256"],64) and c["tag"]=="preview-rehearsal/"+head)
    root.mkdir()
    repo=root/"journal.git"
    subprocess.run(["git","init","--bare",str(repo)],check=True)
    git(repo,"fetch","--no-tags",URL,"refs/tags/"+c["tag"]+":refs/tags/"+c["tag"])
    require(git(repo,"rev-parse","refs/tags/"+c["tag"]).stdout.strip()==c["tag_sha"])
    require(git(repo,"rev-parse","refs/tags/"+c["tag"]+"^{}").stdout.strip()==head)
    raw=subprocess.check_output(["git","--git-dir",str(repo),"cat-file","tag",c["tag_sha"]]).split(b"\n\n",1)[1]
    require(raw==canonical(intent) and digest(raw)==c["bundle_sha256"])
    tx=root/"transaction"
    tx.mkdir()
    archive=subprocess.check_output(["git","--git-dir",str(repo),"archive",head])
    import tarfile,io
    with tarfile.open(fileobj=io.BytesIO(archive)) as t: t.extractall(tx,filter="data")
    require(json.loads((tx/"state.json").read_bytes())==dict(status="pending",anchor=intent["transaction_anchor"],previous=ZERO))
    require(recover(tx,intent["transaction_anchor"],None)=="reconcile")
    record=json.loads((tx/"publication.json").read_bytes())
    require(record["preview"]["source"]==intent["candidate_approval"]["source"] and digest(canonical(record["production"]))==ANCHOR and len(record["production"]["files"])==325)
    require(git(repo,"ls-remote","--refs",URL,"refs/tags/"+c["tag"]).stdout.strip()==c["tag_sha"]+"\trefs/tags/"+c["tag"])
    print("Fresh remote recovery verified; publication unauthorized; independent external custody still requires author confirmation.")
if __name__=="__main__":
    mode,root,*args=sys.argv[1:]
    root=Path(root)
    if mode=="prepare": prepare(root,os.environ["GH_TOKEN"])
    elif mode=="verify-native":
        verify_native(root,os.environ["GH_TOKEN"],int(args[0]),args[1])
        print("Native Pages archive verified; no remote writes.")
    elif mode=="retain": retain(root,os.environ["GH_TOKEN"],int(args[0]),args[1])
    elif mode=="restore": restore(root,args[0])
    else: raise ValueError("unknown mode")
