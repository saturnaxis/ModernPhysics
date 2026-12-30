"""Inactive preview candidate packaging and local transaction primitives."""
import argparse
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from publish_preview import inventory, identity, canonical, digest, verify, assemble

def decorate(root, source, version):
    identity(source, version, {})
    for path in Path(root).rglob("*.html"):
        text = path.read_text(encoding="utf-8")
        if not re.search(r"</head\s*>", text, re.I) or not re.search(r"<body\b[^>]*>", text, re.I):
            # Standalone interactive fragments must not be altered.
            continue
        text = re.sub(r'<link\b[^>]*\brel=["\']canonical["\'][^>]*>', "", text, flags=re.I)
        text = re.sub(r"</head\s*>", '<meta name="robots" content="noindex,nofollow"></head>', text, count=1, flags=re.I)
        # Rewrite only canonical site-root resource URLs, not external links.
        text = re.sub(r"""(\b(?:href|src|action|poster|data-src)\s*=\s*["']?)(?:(?:https:)?//saturnaxis\.github\.io)?/ModernPhysics/(?!preview/)""",
                      r"\g<1>/ModernPhysics/preview/", text, flags=re.I)
        if "_static" not in path.relative_to(root).parts:
            banner = ('<aside role="note" style="padding:.5rem;border:1px solid currentColor">'
                      'Development preview — v'+version+' · '+source[:12]+
                      ' · <a href="/ModernPhysics/home.html">Published edition</a></aside>')
            text = re.sub(r"(<body\b[^>]*>)", lambda m:m[0]+banner, text, count=1, flags=re.I)
        path.write_text(text, encoding="utf-8")

def candidate(html, report, destination, source, version):
    if not report.get("success") or report.get("commit") != source or report.get("promotion_eligible") is not False:
        raise ValueError("not a successful exact-source focused run")
    if not report.get("final_provenance", {}).get("clean") or report["final_provenance"].get("commit") != source:
        raise ValueError("dirty or mismatched final source")
    plan = report["plan"]
    manifests = json.loads(Path(__file__).with_name("preflight_suites.json").read_text())
    browsers = json.loads(Path(__file__).with_name("browser_suites.json").read_text())
    if (not plan["build"] or any(plan[k] != manifests[k] for k in ("source", "scientific", "rendered"))
            or plan["browser"] != [c for c in browsers if c in plan["browser"]]
            or (report.get("auto_scope") == "comprehensive" and plan["browser"] != browsers)):
        raise ValueError("incomplete integrated validation")
    if report.get("auto_scope") not in ("routine", "presentation", "comprehensive"):
        raise ValueError("explicit partial selection not eligible")
    stages = {s["name"]:s["status"] for s in report["stages"]}
    required = {"source", "scientific", "clean", "build", "thebe", "rendered"}
    if plan["browser"]:
        required.add("browser")
    if any(stages.get(s) != "passed" for s in required):
        raise ValueError("missing successful stage")
    destination = Path(destination)
    inventory(html)
    destination.mkdir()
    shutil.copytree(html, destination/"html")
    decorate(destination/"html", source, version)
    record = identity(source, version, inventory(destination/"html"))
    (destination/"manifest.json").write_bytes(canonical(record))
    (destination/"validation.json").write_bytes(canonical(report))
    return record

def check_run(run, artifact, source, branch, workflow_id):
    """Check trusted API metadata supplied by caller, not artifact claims."""
    if (run.get("head_sha") != source or run.get("head_branch") != branch
        or run.get("workflow_id") != workflow_id or run.get("conclusion") != "success"
        or run.get("status") != "completed" or run.get("event") not in ("push","workflow_dispatch")
        or run.get("head_repository", {}).get("full_name") != "saturnaxis/ModernPhysics"
        or artifact.get("workflow_run", {}).get("id") != run.get("id")
        or artifact.get("expired") is not False
        or artifact.get("name") != "preview-candidate-"+str(run["id"])+"-"+str(run["run_attempt"])
        or not re.fullmatch(r"sha256:[0-9a-f]{64}", artifact.get("digest",""))):
        raise ValueError("untrusted artifact provenance")
    return artifact["digest"][7:]

def prepare_snapshot(root, production, p, pa, preview, d, da):
    """Prepare immutable generated-only transaction; caller persists before deploy."""
    root = Path(root)
    root.mkdir()
    assemble(production,p,pa,preview,d,da,root/"site")
    record = {"production":p,"preview":d,"site":inventory(root/"site")}
    (root/"publication.json").write_bytes(canonical(record))
    return digest(canonical(record))

def recover(root, anchor, deployed_anchor):
    """Do not infer deployment success from a pending snapshot."""
    root = Path(root)
    raw = (root/"publication.json").read_bytes()
    if digest(raw) != anchor:
        raise ValueError("snapshot anchor mismatch")
    record = json.loads(raw)
    if inventory(root/"site") != record["site"]:
        raise ValueError("snapshot bytes mismatch")
    return "committed" if deployed_anchor == anchor else "reconcile"

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--reports", required=True)
    p.add_argument("--html", required=True)
    p.add_argument("--output", required=True)
    a = p.parse_args()
    reports = [json.loads(x.read_text()) for x in Path(a.reports).glob("modernphysics-focused-*/plan.json")]
    passed = [r for r in reports if r.get("status") == "passed"]
    if len(passed) != 1:
        raise ValueError("expected one successful execution")
    if not passed[0]["plan"]["build"]:
        return
    candidate(a.html, passed[0], a.output, os.environ["GITHUB_SHA"], Path("VERSION").read_text().strip())

if __name__ == "__main__":
    main()
