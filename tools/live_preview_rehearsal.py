"""Read-only combined-site rehearsal; never authorizes publication."""
import json, os, subprocess, tempfile
from pathlib import Path
from authoritative_reconciliation import PRODUCTION_ANCHOR
from bootstrap_abandonment import BOOTSTRAP, get, require
from publish_preview import canonical, digest, inventory, assemble
from preview_integration import check_run
from retrieve_preview_candidate import download, validate
from trusted_preview import extract, api_json
from trusted_publisher import require_full

SOURCE = "d4ba146f09d631f5d0258ca01867cd78dbc3ee7f"
BRANCH = "development/focused/preview-fast-track"
RUN = 52893423879
ARTIFACT = 18299514415
SHA = "ac57c45d979f2321197d2b6caa4a0cd37273959a0bd160478ce0d02fe993586c"

def metadata(run, art):
    require(run.get("id")==RUN and run.get("run_attempt")==1
            and run.get("path")==".github/workflows/preview-fast-track.yml"
            and run.get("repository",{}).get("id")==487560633
            and run.get("head_repository",{}).get("id")==487560633,
            "untrusted fast-track run")
    require(check_run(run,art,SOURCE,BRANCH,475177135)==SHA,"archive mismatch")
    validate(art,ARTIFACT,RUN,1,SOURCE,BRANCH,SHA)

def combine(production, p, candidate, d, output):
    require(len(p["files"])==325,"production inventory mismatch")
    require(d["source"]==SOURCE,"preview source mismatch")
    files=assemble(production,p,PRODUCTION_ANCHOR,candidate,d,digest(canonical(d)),output)
    require({k:v for k,v in files.items() if not k.startswith("preview/")}==p["files"],
            "production changed")
    return files

def main():
    global SOURCE, BRANCH, RUN, ARTIFACT, SHA
    if os.environ.get("MP_REHEARSE_NEW_CANDIDATE") == "1":
        SOURCE = "061a4d1420eed61aa95973fa74c3499190e2e5bc"
        BRANCH = "development/focused/live-preview-activation-review"
        RUN = 52993670564
        ARTIFACT = 18342555957
        SHA = "257174add978967547fa49e5a4d16c68eb28026d8bf549822d7b048a1456f9fe"
    token=os.environ["GH_TOKEN"]
    def check():
        metadata(api_json(f"/actions/runs/{RUN}",token),api_json(f"/actions/artifacts/{ARTIFACT}",token))
        require(get("/git/ref/heads/pages-snapshots",token)["object"]["sha"]==BOOTSTRAP,"journal changed")
    check()
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        archive=root/"candidate.zip"
        download(ARTIFACT,token,archive,SHA)
        d=extract(archive,root/"candidate")
        require_full(json.loads((root/"candidate/validation.json").read_bytes()),SOURCE)
        repo=root/"journal.git"
        subprocess.run(["git","init","--bare",str(repo)],check=True)
        subprocess.run(["git","--git-dir",str(repo),"fetch","--no-tags","https://github.com/saturnaxis/ModernPhysics.git",BOOTSTRAP],check=True)
        def show(path):
            return subprocess.check_output(["git","--git-dir",str(repo),"show",BOOTSTRAP+":"+path])
        p=json.loads(show("publication.json"))["production"]
        require(digest(canonical(p))==PRODUCTION_ANCHOR,"production anchor mismatch")
        production=root/"production"
        production.mkdir()
        for name,sha in p["files"].items():
            target=production/name
            require(target.resolve().is_relative_to(production.resolve()),"unsafe path")
            data=show("site/"+name)
            require(digest(data)==sha,"production byte mismatch")
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(data)
        files=combine(production,p,root/"candidate/html",d,root/"combined")
        check()
        report=dict(mode="read-only-combined-rehearsal",publication_authorized=False,
                    journal_head=BOOTSTRAP,production_anchor=PRODUCTION_ANCHOR,
                    candidate_sha256=SHA,source=SOURCE,production_files=len(p["files"]),
                    preview_files=len(d["files"]),combined_files=files)
        Path(os.environ["RUNNER_TEMP"],"new-candidate-rehearsal.json" if os.environ.get("MP_REHEARSE_NEW_CANDIDATE") == "1" else "live-preview-rehearsal.json").write_bytes(canonical(report))
        print("COMBINED_REHEARSAL:",len(p["files"]),len(d["files"]),len(files),digest(canonical(report)))

if __name__=="__main__":
    main()
