"""Read-only, exact-transaction recovery evidence; never authorizes reconciliation."""
import concurrent.futures
import hashlib
import io
import json
import pathlib
import subprocess
import tarfile
import urllib.parse
import urllib.request
import zipfile

REPO = "saturnaxis/ModernPhysics"
HEAD = "e167f22d08cce7a184c727bbc29b81bd516ee396"
RUN = 53023448382
ART = 18354576039
DIGEST = "a579a3e8ede255cc26ba8373b0c28a5e81155b8c2ba7649535532613e0cd6a1a"
BASE = "https://saturnaxis.github.io/ModernPhysics/"
def sha(data):
    return hashlib.sha256(data).hexdigest()
def api(path):
    p = subprocess.run(["gh", "api", "--method", "GET", "repos/"+REPO+"/"+path], capture_output=True)
    return {"ok": p.returncode == 0, "data": json.loads(p.stdout) if p.returncode == 0 else None,
            "error": p.stderr.decode(errors="replace")[:1000] if p.returncode else None}
def fingerprint_once(item):
    name, expected = item
    url = BASE + urllib.parse.quote(name, safe="/")
    try:
        req = urllib.request.Request(url, headers={"Cache-Control":"no-cache","Accept-Encoding":"identity"})
        with urllib.request.urlopen(req, timeout=30) as response:
            if response.geturl() != url:
                raise ValueError("redirect")
            actual = sha(response.read(100_000_001))
        return {"path":name,"expected":expected,"actual":actual,"match":actual==expected}
    except Exception as exc:
        return {"path":name,"expected":expected,"match":False,"error":str(exc)}
def fingerprint(item):
    import time
    for attempt in range(3):
        result = fingerprint_once(item)
        if not result.get("error","").startswith(("HTTP Error 503:", "HTTP Error 502:", "HTTP Error 504:", "HTTP Error 429:")):
            return result
        if attempt < 2:
            time.sleep(2 ** attempt)
    return result

def main():
    out = pathlib.Path("recovery-evidence")
    out.mkdir(exist_ok=True)
    paths = ["git/ref/heads/pages-snapshots","git/tags/4aaf970faa6231d5261f90f128c9d19ba1f1bd31",
             f"actions/runs/{RUN}",f"actions/runs/{RUN}/jobs",f"actions/artifacts/{ART}",
             "deployments/8991769118","deployments/8991769118/statuses",
             "deployments?environment=github-pages&per_page=100","pages","pages/deployments"]
    evidence = {p:api(p) for p in paths}
    (out/"authenticated.json").write_text(json.dumps(evidence,indent=2))
    assert evidence[paths[0]]["data"]["object"]["sha"] == HEAD
    assert evidence[paths[1]]["data"]["object"]["sha"] == HEAD
    meta = evidence[paths[4]]["data"]
    assert meta["id"] == ART and meta["digest"] == "sha256:"+DIGEST and meta["workflow_run"]["id"] == RUN
    raw = subprocess.check_output(["gh","api","--method","GET",f"repos/{REPO}/actions/artifacts/{ART}/zip"])
    assert sha(raw)==DIGEST
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.namelist()==["artifact.tar"]
        with tarfile.open(fileobj=io.BytesIO(z.read("artifact.tar"))) as t:
            items = {}
            for m in t:
                if m.isdir(): continue
                assert m.isfile()
                name = m.name.removeprefix("./")
                p = pathlib.PurePosixPath(name)
                assert not p.is_absolute() and ".." not in p.parts and name not in items
                items[name]=sha(t.extractfile(m).read())
    assert "home.html" in items and "preview/home.html" in items
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        results=list(pool.map(fingerprint,sorted(items.items())))
    final=api(paths[0])
    report={"archive_sha256":sha(raw),"journal_unchanged":final==evidence[paths[0]],
            "production_count":sum(not x["path"].startswith("preview/") for x in results),
            "preview_count":sum(x["path"].startswith("preview/") for x in results),
            "all_match":all(x["match"] for x in results),"files":results,
            "reconciliation_authorized":False}
    (out/"fingerprints.json").write_text(json.dumps(report,indent=2))
    print(json.dumps({k:v for k,v in report.items() if k!="files"}))
    assert report["journal_unchanged"] and report["all_match"]
if __name__=="__main__":
    main()
