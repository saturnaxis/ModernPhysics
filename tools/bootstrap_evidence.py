"""Read-only A14 evidence collection; never resolves or authorizes publication."""
import json, os, subprocess, sys, tempfile, zipfile, re
from urllib.parse import urlsplit, parse_qsl, urlencode
from urllib.error import HTTPError
from pathlib import Path
from urllib.request import Request, build_opener
from trusted_preview import NoRedirect
from publish_preview import canonical, digest, inventory, identity, verify
from production_bootstrap import RUN, ARTIFACT, SOURCE, VERSION, SHA, unpack
from publication_rehearsal import RUN as RETAIN_RUN, SOURCE as RETAIN_SOURCE, PRODUCTION, OUTER, ANCHOR
from deployment_evidence import BOOTSTRAP
from retrieve_preview_candidate import download
from bootstrap_lifecycle import association, diagnostic

REPO = "saturnaxis/ModernPhysics"
PENDING = "e9b3c5c4d80ae4abfbabd7a035e5a00033d0cb4e48964e8139286620fb937499"

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def response_page(path, token):
    req = Request("https://api.github.com/repos/"+REPO+path, headers={
        "Authorization":"Bearer "+token, "Accept":"application/vnd.github+json",
        "X-GitHub-Api-Version":"2022-11-28"})
    with build_opener(NoRedirect()).open(req, timeout=30) as response:
        require(response.status == 200, "API status failure: "+path)
        raw = response.read(8*1024*1024+1)
        require(len(raw)<=8*1024*1024, "oversized API evidence")
        return json.loads(raw), response.headers.get('Link'), len(raw)

def get(path, token):
    data, link, _ = response_page(path, token)
    require(not link, "unexpected pagination: "+path)
    return data

def history(path, token, fetch=response_page):
    base=urlsplit(path)
    require(base.path=="/deployments" or re.fullmatch(r"/deployments/[0-9]+/statuses",base.path), "invalid history endpoint")
    query=dict(parse_qsl(base.query,strict_parsing=True))
    require(query==({"environment":"github-pages","per_page":"100"} if base.path=="/deployments" else {"per_page":"100"}), "invalid history query")
    records=[]; ids=set(); total=0; last=None
    for page in range(1,101):
        q={**query,"page":str(page)}
        data, link, size=fetch(base.path+"?"+urlencode(q),token)
        total+=size
        require(total<=64*1024*1024 and type(data) is list and len(data)<=100,"history resource or shape limit")
        for item in data:
            require(type(item) is dict and type(item.get("id")) is int and item["id"]>0 and item["id"] not in ids,"duplicate or invalid history identity")
            ids.add(item["id"]); records.append(item)
        links={}
        if link:
            for part in link.split(","):
                match=re.fullmatch(r'\s*<([^>]+)>;\s*rel="(next|prev|first|last)"\s*',part)
                require(match is not None,"invalid pagination header")
                url,rel=match.groups()
                require(rel not in links,"duplicate pagination relation")
                u=urlsplit(url); pairs=parse_qsl(u.query,strict_parsing=True); params=dict(pairs)
                require(u.scheme=="https" and u.netloc=="api.github.com" and not u.fragment and u.path in ("/repos/"+REPO+base.path,"/repositories/487560633"+base.path) and len(pairs)==len(params),"pagination endpoint mismatch: "+rel+" host="+repr(u.hostname)+" path="+repr(u.path[:200]))
                n=params.pop("page","")
                require(params==query and re.fullmatch(r"[1-9][0-9]*",n) and int(n)<=100,"pagination query or bound mismatch")
                links[rel]=int(n)
        require(links.get("first",1)==1 and ("prev" not in links or links["prev"]==page-1) and ("last" not in links or links["last"]>=page),"pagination relation mismatch")
        if "last" in links:
            require(last is None or last==links["last"],"history page count changed")
            last=links["last"]
        if "next" not in links:
            require((last is None or last==page) and (page==1 or bool(data)),"missing history page")
            if len(data)==100 and last is None:
                require(page<100,"terminal verification exceeds page limit")
                probe, probe_link, probe_size=fetch(base.path+"?"+urlencode({**query,"page":str(page+1)}),token)
                require(total+probe_size<=64*1024*1024 and probe==[],"unadvertised continuation or resource limit")
                # Empty probe may legitimately advertise previous/first links; never follow them.
            print("BOOTSTRAP_STAGE: history complete",base.path,"pages",page,"records",len(records))
            return records
        require(links["next"]==page+1 and len(data)==100 and (last is None or last>=page+1),"pagination gap or loop")
    raise ValueError("history page limit")

def artifact(a, aid, run, source, sha, name, expired=False):
    w = a.get("workflow_run", {})
    require(a.get("id")==aid and a.get("name")==name and a.get("expired") is expired
            and a.get("digest")=="sha256:"+sha and w.get("id")==run
            and w.get("head_sha")==source and w.get("repository_id")==487560633
            and w.get("head_repository_id")==487560633, "artifact provenance mismatch")

def current(pages, deps, statuses, native):
    require(pages.get("build_type")=="workflow" and pages.get("status")=="built", "Pages configuration unresolved")
    require(type(deps) is list and 0<len(deps)<=10000, "deployment history incomplete")
    require(all(d.get("environment")=="github-pages" and type(d.get("id")) is int for d in deps), "deployment history invalid")
    require(all(a["id"]>b["id"] for a,b in zip(deps,deps[1:])), "deployment ordering ambiguous")
    d=deps[0]
    require(d.get("sha")==SOURCE and d.get("ref") in ("main","refs/heads/main"), "latest deployment differs from historical production")
    require(type(statuses) is list and 0<len(statuses)<=10000, "status history incomplete")
    require(all(type(x.get("id")) is int and x.get("environment")=="github-pages" for x in statuses), "invalid status history")
    require(all(a["id"]>b["id"] for a,b in zip(statuses,statuses[1:])), "status ordering ambiguous")
    require(statuses[0].get("state")=="success", "current deployment outcome unresolved or conflicting")
    require(all(x.get("state") in ("success","waiting","pending","queued","in_progress") for x in statuses), "historical deployment outcome conflicting; inspect lifecycle diagnostics")
    require(native.get("status")=="succeed", "native Pages outcome unresolved")
    return d["id"]

def recover_original(root, original_mode, expected=SHA):
    require(original_mode in ("direct-original","retained-original-expired","retained-original-metadata-unavailable"),"invalid archive mode")
    with zipfile.ZipFile(root/"retained.zip") as z:
        require(len(z.namelist())==len(set(z.namelist())), "duplicate retained entries")
        require(z.getinfo("production.zip").file_size<=512*1024*1024 and z.getinfo("manifest.json").file_size<=2*1024*1024, "retained entry too large")
        raw=z.read("production.zip")
        require(digest(raw)==expected,"retained original digest mismatch")
        if original_mode=="direct-original":
            require(raw==(root/"original.zip").read_bytes(),"retained original bytes mismatch")
        else:
            with (root/"original.zip").open("xb") as out:
                out.write(raw)
    # Manifest is read from the independently digest-verified retained archive.
    with zipfile.ZipFile(root/"retained.zip") as z:
        manifest=json.loads(z.read("manifest.json"))

    return manifest

def recheck(read, token, pages, deps, statuses, native, dep, fetch_history=history):
    require(read("/pages")==pages and fetch_history("/deployments?environment=github-pages&per_page=100",token)==deps and fetch_history(f"/deployments/{dep}/statuses?per_page=100",token)==statuses and read("/pages/deployments/"+SOURCE)==native,"deployment evidence changed during collection")

def collect(root, token):
    root=Path(root); root.mkdir()
    def read(p): return get(p,token)
    run=read(f"/actions/runs/{RUN}")
    require(run.get("id")==RUN and run.get("head_sha")==SOURCE and run.get("head_branch")=="main" and run.get("run_attempt")==1 and run.get("path")==".github/workflows/pages.yml" and run.get("conclusion")=="success", "historical run mismatch")
    print("BOOTSTRAP_STAGE: historical run verified")
    try:
        a=read(f"/actions/artifacts/{ARTIFACT}")
    except HTTPError as exc:
        if exc.code not in (404,410):
            raise
        a=None
    if a is None:
        # Missing metadata is permitted only after the pinned expiration.
        from datetime import datetime, timezone
        require(datetime.now(timezone.utc)>=datetime.fromisoformat("2026-12-31T00:38:40+00:00"),"original metadata missing before expiration")
        original_mode="retained-original-metadata-unavailable"
    else:
        require(type(a.get("expired")) is bool,"invalid expiration metadata")
        artifact(a,ARTIFACT,RUN,SOURCE,SHA,"github-pages",a["expired"])
        original_mode="retained-original-expired" if a["expired"] else "direct-original"
    b=read(f"/actions/artifacts/{PRODUCTION}")
    artifact(b,PRODUCTION,RETAIN_RUN,RETAIN_SOURCE,OUTER,f"historical-production-bootstrap-{RETAIN_RUN}-1")
    if original_mode=="direct-original":
        download(ARTIFACT,token,root/"original.zip",SHA)
    download(PRODUCTION,token,root/"retained.zip",OUTER)
    manifest=recover_original(root,original_mode)
    print("BOOTSTRAP_STAGE: archive verification",original_mode)
    files=unpack(root/"original.zip",root/"production")
    require(len(files)==325 and manifest==identity(SOURCE,VERSION,files), "production manifest mismatch")
    verify(root/"production",manifest,ANCHOR)
    print("BOOTSTRAP_STAGE: production verified",len(files))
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
    print("BOOTSTRAP_STAGE: journal verified",BOOTSTRAP)
    pages=read("/pages")
    deps=history("/deployments?environment=github-pages&per_page=100",token)
    require(type(deps) is list and bool(deps) and type(deps[0].get("id")) is int,"missing deployment identity")
    statuses=history(f"/deployments/{deps[0]['id']}/statuses?per_page=100",token)
    native=read("/pages/deployments/"+SOURCE)
    diag=diagnostic(deps[0],statuses,native)
    (root/"diagnostic.json").write_bytes(canonical(diag))
    print("BOOTSTRAP_LIFECYCLE:",json.dumps(diag,sort_keys=True))
    dep=current(pages,deps,statuses,native)
    binding=association(run,deps[0],statuses,native,SOURCE,SOURCE,RUN)
    print("BOOTSTRAP_ASSOCIATION:",json.dumps(binding,sort_keys=True))
    print("BOOTSTRAP_STAGE: authoritative outcome verified",dep)
    # The native ID is pinned by the historical deploy job log, not inferred from generic ID.
    require(read("/git/ref/heads/pages-snapshots").get("object",{}).get("sha")==BOOTSTRAP,"journal changed during collection")
    recheck(read,token,pages,deps,statuses,native,dep)
    require(read("/git/ref/heads/pages-snapshots").get("object",{}).get("sha")==BOOTSTRAP,"journal changed during final recheck")
    evidence={"mode":"bootstrap-evidence-only","publication_authorized":False,"resolution_authorized":False,"historical_run":run,"original_artifact":a,"original_mode":original_mode,"pinned_original":{"id":ARTIFACT,"run":RUN,"source":SOURCE,"sha256":SHA,"prior_byte_equality_run":52862046244},"retained_artifact":b,"production":manifest,"production_anchor":ANCHOR,"snapshot_head":BOOTSTRAP,"pending_anchor":PENDING,"pages":pages,"deployments":deps,"statuses":statuses,"native_deployment_id":SOURCE,"native":native,"generic_deployment_id":dep,"deployment_association":binding}
    raw=canonical(evidence)
    (root/"evidence.json").write_bytes(raw)
    print("BOOTSTRAP_EVIDENCE_SHA256:",digest(raw),"production files:",len(files))

if __name__=="__main__":
    try:
        collect(sys.argv[1],os.environ["GH_TOKEN"])
    except Exception as exc:
        print("BOOTSTRAP_EVIDENCE_REJECT:",type(exc).__name__,str(exc),file=sys.stderr)
        sys.exit(42)
