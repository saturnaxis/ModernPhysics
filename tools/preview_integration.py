"""Inactive preview candidate packaging and local transaction primitives."""
import argparse
import json
import os
import posixpath
from urllib.parse import unquote, urlsplit
import re
import shutil
import subprocess
from pathlib import Path
from publish_preview import inventory, identity, canonical, digest, verify, assemble

# The Google tag loader and its inline setup; visits to the preview are not course traffic.
ANALYTICS = re.compile(r"""<script\b[^>]*\bsrc=["']https://www\.googletagmanager\.com/[^>]*>\s*</script>"""
                       r"""|<script>(?:(?!</script>).)*?\bgtag\((?:(?!</script>).)*</script>""", re.I | re.S)

def decorate(root, source, version, *, regression_pending=False):
    identity(source, version, {})
    for path in Path(root).rglob("*.html"):
        text = path.read_text(encoding="utf-8")
        if not re.search(r"</head\s*>", text, re.I) or not re.search(r"<body\b[^>]*>", text, re.I):
            # Standalone interactive fragments must not be altered.
            continue
        text = ANALYTICS.sub("", text)
        text = re.sub(r'<link\b[^>]*\brel=["\']canonical["\'][^>]*>', "", text, flags=re.I)
        text = re.sub(r"</head\s*>", '<meta name="robots" content="noindex,nofollow"></head>', text, count=1, flags=re.I)
        # Rewrite only canonical site-root resource URLs, not external links.
        text = re.sub(r"""(\b(?:href|src|action|poster|data-src)\s*=\s*["']?)(?:(?:https:)?//saturnaxis\.github\.io)?/ModernPhysics/(?!preview/)""",
                      r"\g<1>/ModernPhysics/preview/", text, flags=re.I)
        if "_static" not in path.relative_to(root).parts:
            banner = ('<aside id="development-preview-header" role="note" aria-label="Development preview provenance" '
                      'style="position:sticky;top:0;z-index:1100;background:var(--pst-color-background,#fff);'
                      'color:var(--pst-color-text-base,#222);border-bottom:1px solid currentColor;'
                      'padding:.25rem .75rem;text-align:center;font-size:.85rem;overflow-wrap:anywhere">'
                      f'Development preview · v{version} · '
                      + ('Regression acceptance pending · ' if regression_pending else '') +
                      f'<a href="https://github.com/saturnaxis/ModernPhysics/commit/{source}">{source[:12]}</a>'
                      ' · <a href="/ModernPhysics/home.html">Published edition</a></aside>')
            text = re.sub(r"(<body\b[^>]*>)", lambda m:m[0]+banner, text, count=1, flags=re.I)
        path.write_text(text, encoding="utf-8")

def portable_review(root, source):
    """Make only generated author-review HTML portable and pin Colab to source."""
    root = Path(root)
    identity(source, "1.3.07", {})
    colab = "https://colab.research.google.com/github/saturnaxis/ModernPhysics/blob/"
    published = "https://saturnaxis.github.io/ModernPhysics/home.html"
    # Same-origin URLs introduced by decorate are relative in downloaded copies.
    # No changes to notebook source, standalone fragments, JS code or external media.
    attribute = re.compile(r"""(\b(?:href|src|action|poster|data-src)\s*=\s*)(["'])(.*?)\2""", re.I)
    pins = 0
    for page in sorted(root.rglob("*.html")):
        text = page.read_text(encoding="utf-8")
        if not re.search(r"</head\s*>", text, re.I) or not re.search(r"<body\b[^>]*>", text, re.I):
            continue
        if "_static" in page.relative_to(root).parts:
            continue
        def rewrite(m):
            nonlocal pins
            value = m[3]
            if value.startswith(colab):
                suffix = value[len(colab):]
                branch, sep, notebook = suffix.partition("/")
                if sep != "/" or branch not in ("main", source) or not unquote(urlsplit(notebook).path).endswith(".ipynb"):
                    raise ValueError("unexpected ModernPhysics Colab target")
                value = colab + source + "/" + notebook
                pins += 1
            elif value.startswith("/ModernPhysics/preview/"):
                suffix = value[len("/ModernPhysics/preview/"):]
                u = urlsplit(suffix)
                relative = unquote(u.path)
                if u.scheme or u.netloc or relative.startswith("/") or ".." in relative.split("/") or "\\" in relative:
                    raise ValueError("unsafe preview path")
                target = posixpath.relpath(u.path or ".", page.parent.relative_to(root).as_posix())
                value = target + ("/" if u.path.endswith("/") else "")
                if u.query:
                    value += "?" + u.query
                if u.fragment:
                    value += "#" + u.fragment
            elif value == "/ModernPhysics/home.html":
                value = published
            return m[1] + m[2] + value + m[2]
        # Restrict substitutions to tag attributes, not inline JS or text.
        # Generated HTML uses quoted attributes. Unquoted variants are not rewritten.
        from html.parser import HTMLParser
        class Rewriter(HTMLParser):
            def __init__(self):
                super().__init__(convert_charrefs=False)
                self.edits = []
                self.offsets = [0]
                self.offsets.extend(match.end() for match in re.finditer("\n", text))
            def handle_starttag(self, tag, attrs):
                original = self.get_starttag_text()
                row, col = self.getpos()
                offset = self.offsets[row-1] + col
                updated = attribute.sub(rewrite, original)
                if updated != original:
                    self.edits.append((offset, offset+len(original), updated))
            handle_startendtag = handle_starttag
        parser = Rewriter()
        parser.feed(text)
        parser.close()
        for start, end, updated in reversed(parser.edits):
            text = text[:start] + updated + text[end:]
        page.write_text(text, encoding="utf-8")
    if not pins:
        raise ValueError("no exact-source Colab launch links found")
    return pins

def require_fast_track(report, source):
    manifests = json.loads(Path(__file__).with_name("preflight_suites.json").read_text())
    browsers = json.loads(Path(__file__).with_name("browser_suites.json").read_text())
    if report.get("auto_scope") != "comprehensive" or report.get("status") != "passed":
        raise ValueError("review requires comprehensive execution")
    plan = report.get("plan", {})
    if ([len(manifests[k]) for k in ("source","scientific","rendered")] + [len(browsers)] != [12,35,13,20]
            or plan != dict(manifests, browser=browsers, build=True)):
        raise ValueError("review requires exact 80-command inventory")
    if [(x.get("name"), x.get("status"), x.get("exit_code")) for x in report.get("stages", [])] != [
        (k,"passed",0) for k in ("source","scientific","clean","build","thebe","rendered","browser")]:
        raise ValueError("review requires all zero-exit stages")
    final = report.get("final_provenance", {})
    if (report.get("clean") is not True or report.get("commit") != source
            or final.get("clean") is not True or final.get("commit") != source
            or not re.fullmatch(r"[0-9a-f]{40}", report.get("tree", ""))
            or final.get("tree") != report["tree"]):
        raise ValueError("review requires exact clean source tree")

def candidate(html, report, destination, source, version, *, review_only=False, live_candidate=False):
    if review_only or live_candidate:
        require_fast_track(report, source)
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
    return package(html, report, destination, source, version, review_only, live_candidate)


def package(html, report, destination, source, version, review_only, live_candidate):
    destination = Path(destination)
    inventory(html)
    destination.mkdir()
    shutil.copytree(html, destination/"html")
    decorate(destination/"html", source, version, regression_pending=report.get("mode") == "development-preview-lightweight")
    if review_only:
        pins = portable_review(destination/"html", source)
        print(f"REVIEW_ONLY: {pins} exact-source Colab links; no publication authorization")
    if live_candidate:
        # Preserve live-site URLs; pin Colab launch targets to tested source.
        for page in (destination/"html").rglob("*.html"):
            raw = page.read_text(encoding="utf-8")
            updated = raw.replace("https://colab.research.google.com/github/saturnaxis/ModernPhysics/blob/main/", "https://colab.research.google.com/github/saturnaxis/ModernPhysics/blob/" + source + "/")
            if updated != raw:
                page.write_text(updated, encoding="utf-8")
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
    review_only = os.environ.get("GITHUB_REF") == "refs/heads/development/focused/preview-fast-track"
    live_candidate = os.environ.get("GITHUB_REF") in ("refs/heads/development", "refs/heads/development/focused/chapter04-validation", "refs/heads/development/focused/live-preview-activation-review")
    if not passed[0]["plan"]["build"]:
        if review_only or live_candidate:
            raise ValueError("fast track must generate a preview")
        return
    if passed[0].get("mode") in ("development-preview", "development-preview-lightweight"):
        import hosted_preview as hosted
        if os.environ.get("GITHUB_REF") != "refs/heads/development" or os.environ.get("GITHUB_EVENT_NAME") != "push":
            raise ValueError("only development push may package scoped evidence")
        source = os.environ["GITHUB_SHA"]
        hosted.verify(hosted.ROOT, passed[0], hosted.baseline(), source, accepted=hosted.authority(hosted.ROOT))
        package(a.html, passed[0], a.output, source, Path("VERSION").read_text().strip(), False, True)
        return
    candidate(a.html, passed[0], a.output, os.environ["GITHUB_SHA"], Path("VERSION").read_text().strip(),
              review_only=review_only, live_candidate=live_candidate)

if __name__ == "__main__":
    main()
