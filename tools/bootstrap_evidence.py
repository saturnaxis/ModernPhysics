"""Read-only A14 evidence collection; never resolves or authorizes publication."""
import json, os, subprocess, sys, tempfile, zipfile
from pathlib import Path
from urllib.request import Request, build_opener
from trusted_preview import NoRedirect
from publish_preview import canonical, digest, inventory, identity, verify
from production_bootstrap import RUN, ARTIFACT, SOURCE, VERSION, SHA, unpack
from publication_rehearsal import RUN as RETAIN_RUN, SOURCE as RETAIN_SOURCE, PRODUCTION, OUTER, ANCHOR
from deployment_evidence import BOOTSTRAP
from retrieve_preview_candidate import download

REPO = "saturnaxis/ModernPhysics"
PENDING = "e9b3c5c4d80ae4abfbabd7a035e5a00033d0cb4e48964e8139286620fb937499"

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def get(path, token):
    req = Request("https://api.github.com/repos/"+REPO+path, headers={
        "Authorization":"Bearer "+token, "Accept":"application/vnd.github+json",
        "X-GitHub-Api-Version":"2022-11-28"})
    with build_opener(NoRedirect()).open(req, timeout=30) as response:
        require(response.status == 200 and not response.headers.get("Link"), "incomplete API evidence: "+path)
        raw = response.read(8*1024*1024+1)
        require(len(raw)<=8*1024*1024, "oversized API evidence")
        return json.loads(raw)

def artifact(a, aid, run, source, sha, name):
    w = a.get("workflow_run", {})
    require(a.get("id")==aid and a.get("name")==name and a.get("expired") is False
            and a.get("digest")=="sha256:"+sha and w.get("id")==run
            and w.get("head_sha")==source and w.get("repository_id")==487560633
            and w.get("head_repository_id")==487560633, "artifact provenance mismatch")

def current(pages, deps, statuses, native):
    require(pages.get("build_type")=="workflow" and pages.get("status")=="built", "Pages configuration unresolved")
    require(type(deps) is list and 0<len(deps)<100, "deployment history incomplete")
    require(all(d.get("environment")=="github-pages" and type(d.get("id")) is int for d in deps), "deployment history invalid")
    require(all(a["id"]>b["id"] for a,b in zip(deps,deps[1:])), "deployment ordering ambiguous")
    d=deps[0]
    require(d.get("sha")==SOURCE and d.get("ref") in ("main","refs/heads/main"), "latest deployment differs from historical production")
    require(type(statuses) is list and 0<len(statuses)<100, "status history incomplete")
    require(all(type(x.get("id")) is int and x.get("environment")=="github-pages" for x in statuses), "invalid status history")
    require(all(a["id"]>b["id"] for a,b in zip(statuses,statuses[1:])), "status ordering ambiguous")
    require(statuses[0].get("state")=="success" and not any(x.get("state") not in ("success","pending","queued","in_progress") for x in statuses), "deployment outcome unresolved or conflicting")
    require(native.get("status")=="succeed", "native Pages outcome unresolved")
    return d["id"]

def collect(root, token):
    root=Path(root); root.mkdir()
    def read(p): return get(p,token)
    run=read(f"/actions/runs/{RUN}")
    require(run.get("id")==RUN and run.get("head_sha")==SOURCE and run.get("head_branch")=="main" and run.get("run_attempt")==1 and run.get("path")==".github/workflows/pages.yml" and run.get("conclusion")=="success", "historical run mismatch")
    a=read(f"/actions/artifacts/{ARTIFACT}")
    b=read(f"/actions/artifacts/{PRODUCTION}")
    artifact(a,ARTIFACT,RUN,SOURCE,SHA,"github-pages")
    artifact(b,PRODUCTION,RETAIN_RUN,RETAIN_SOURCE,OUTER,f"historical-production-bootstrap-{RETAIN_RUN}-1")
    download(ARTIFACT,token,root/"original.zip",SHA)
    download(PRODUCTION,token,root/"retained.zip",OUTER)
    with zipfile.ZipFile(root/"retained.zip") as z:
        require(len(z.namelist())==len(set(z.namelist())), "duplicate retained entries")
        require(z.getinfo("production.zip").file_size<=512*1024*1024 and z.getinfo("manifest.json").file_size<=2*1024*1024, "retained entry too large")
        raw=z.read("production.zip")
        require(digest(raw)==SHA and raw==(root/"original.zip").read_bytes(), "retained original bytes mismatch")
        manifest=json.loads(z.read("manifest.json"))
    files=unpack(root/"original.zip",root/"production")
    require(len(files)==325 and manifest==identity(SOURCE,VERSION,files), "production manifest mismatch")
    verify(root/"production",manifest,ANCHOR)
    repo=root/"journal.git"
    subprocess.run(["git","init","--bare",str(repo)],check=True)
    def git(*args): return subprocess.check_output(["git","--git-dir",str(repo),*args])
    git("fetch","--no-tags","https://github.com/"+REPO+".git","refs/heads/pages-snapshots")
    require(git("rev-parse","FETCH_HEAD").decode().strip()==BOOTSTRAP, "journal head changed")
    state=json.loads(git("show",BOOTSTRAP+":state.json"))
    record=json.loads(git("show",BOOTSTRAP+":publication.json"))
    require(state=={"anchor":PENDING,"previous":"0"*40,"status":"pending"} and digest(canonical(record))==PENDING and record["production"]==manifest, "pending journal mismatch")
    require({k:v for k,v in record["site"].items() if not k.startswith("preview/")}==files, "journal production inventory mismatch")
    for name,sha in files.items():
        require(digest(git("show",BOOTSTRAP+":site/"+name))==sha,"journal file mismatch: "+name)
    pages=read("/pages")
    deps=read("/deployments?environment=github-pages&per_page=100")
    require(type(deps) is list and bool(deps) and type(deps[0].get("id")) is int,"missing deployment identity")
    statuses=read(f"/deployments/{deps[0]['id']}/statuses?per_page=100")
    native=read("/pages/deployments/"+SOURCE)
    dep=current(pages,deps,statuses,native)
    # The native ID is pinned by the historical deploy job log, not inferred from generic ID.
    require(read("/git/ref/heads/pages-snapshots").get("object",{}).get("sha")==BOOTSTRAP,"journal changed during collection")
    require(read("/deployments?environment=github-pages&per_page=100")==deps and read(f"/deployments/{dep}/statuses?per_page=100")==statuses and read("/pages/deployments/"+SOURCE)==native,"deployment evidence changed during collection")
    evidence={"mode":"bootstrap-evidence-only","publication_authorized":False,"resolution_authorized":False,"historical_run":run,"original_artifact":a,"retained_artifact":b,"production":manifest,"production_anchor":ANCHOR,"snapshot_head":BOOTSTRAP,"pending_anchor":PENDING,"pages":pages,"deployments":deps,"statuses":statuses,"native_deployment_id":SOURCE,"native":native,"generic_deployment_id":dep}
    raw=canonical(evidence)
    (root/"evidence.json").write_bytes(raw)
    print("BOOTSTRAP_EVIDENCE_SHA256:",digest(raw),"production files:",len(files))

if __name__=="__main__":
    try:
        collect(sys.argv[1],os.environ["GH_TOKEN"])
    except Exception as exc:
        print("BOOTSTRAP_EVIDENCE_REJECT:",type(exc).__name__,str(exc),file=sys.stderr)
        sys.exit(42)
