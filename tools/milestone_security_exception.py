"""Temporary scoped v1.4.00 audit decisions. Keep every finding."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ALLOWED = {
    ("docutils", "0.21.2"): {"CVE-2026-144963", "CVE-2026-144966"},
    ("pillow", "13.0.0"): {"CVE-2026-137940"},
}
BRANCH = "refs/heads/integration/v1.3.11.02.04.02"
REPO = "saturnaxis/ModernPhysics"

def unique(pairs):
    value = {}
    for k, v in pairs:
        if k in value:
            raise ValueError("duplicate JSON key")
        value[k] = v
    return value

def classify(report, code, log, exceptions=ALLOWED):
    if type(code) is not int or code not in (0, 1):
        raise ValueError("scanner execution failed")
    if re.search(r"(?im)^\s*(?:ERROR|CRITICAL|Traceback)\b", log):
        raise ValueError("scanner execution error")
    if not isinstance(report, dict) or not isinstance(report.get("dependencies"), list) or not report["dependencies"]:
        raise ValueError("missing complete dependency report")
    if report.get("fixes") != []:
        raise ValueError("unexpected scanner fix data")
    seen = set()
    findings = []
    for dep in report["dependencies"]:
        if not isinstance(dep, dict) or "skip_reason" in dep:
            raise ValueError("unaudited dependency")
        name = dep.get("name")
        version = dep.get("version")
        vulns = dep.get("vulns")
        if not isinstance(name, str) or not name or not isinstance(version, str) or not version or not isinstance(vulns, list):
            raise ValueError("invalid dependency record")
        name = re.sub(r"[-_.]+", "-", name.lower())
        if name in seen:
            raise ValueError("ambiguous dependency inventory")
        seen.add(name)
        for vuln in vulns:
            if not isinstance(vuln, dict):
                raise ValueError("invalid vulnerability")
            ident, aliases = vuln.get("id"), vuln.get("aliases")
            if not isinstance(ident, str) or not ident or not isinstance(aliases, list) or any(not isinstance(a, str) or not a for a in aliases):
                raise ValueError("missing advisory identity")
            ids = {ident, *aliases}
            cves = {a for a in ids if a.startswith("CVE-")}
            allowed = exceptions.get((name, version), set())
            accepted = bool(cves) and cves <= allowed
            findings.append(dict(package=name, version=version, id=ident, aliases=aliases, accepted=accepted))
    if bool(findings) != (code == 1):
        raise ValueError("scanner status does not match complete findings")
    return findings

def audit(root, label, args, exceptions=ALLOWED):
    output = root / (label + ".json")
    log = root / (label + ".log")
    if output.exists() or log.exists():
        raise ValueError("refusing stale evidence")
    command = [sys.executable, "-m", "pip_audit", "--strict", "--format", "json", "--output", str(output), *args]
    result = subprocess.run(command, capture_output=True, text=True, timeout=600)
    rawlog = result.stdout + "\n" + result.stderr
    log.write_text(rawlog)
    print(rawlog, flush=True)
    report_bytes = output.read_bytes()
    report = json.loads(report_bytes, object_pairs_hook=unique)
    findings = classify(report, result.returncode, rawlog, exceptions)
    decision = dict(label=label, command=command, exit_code=result.returncode,
                    report_sha256=hashlib.sha256(report_bytes).hexdigest(),
                    findings=findings, success=all(f["accepted"] for f in findings))
    print(json.dumps(decision), flush=True)
    (root/(label+".decision.json")).write_text(json.dumps(decision, indent=2))
    return decision["success"]

def verify_pr20(env, event, version, parents, head_parents):
    pr = event["pull_request"]
    if not (env["GITHUB_REPOSITORY"] == REPO and env["GITHUB_EVENT_NAME"] == "pull_request"
            and env["GITHUB_REF"] == "refs/pull/20/merge" and event["number"] == 20
            and pr["head"]["repo"]["full_name"] == pr["base"]["repo"]["full_name"] == REPO
            and pr["head"]["ref"] == BRANCH.removeprefix("refs/heads/")
            and pr["base"]["ref"] == "main" and version == "1.4.00"
            and pr["base"]["sha"] == "ddbeb4d4cfd94ef96cde8ef64a16009278c571a6"
            and parents == [pr["base"]["sha"], pr["head"]["sha"]]
            and head_parents == ["68ed5ca887480ea00a7da25e1ee80b5af2584e86"]):
        raise ValueError("outside authorized v1.4.00 PR #20")

def parents_of(ref):
    raw = subprocess.check_output(["git", "cat-file", "-p", ref])
    return [line.split()[1].decode() for line in raw.split(b"\n\n", 1)[0].splitlines()
            if line.startswith(b"parent ")]

RELEASE = "c906dee3d24b062a57b8c0bbb6d1b25d389b49e1"

PR_PARENT = "0517a159b504d1c0577c55d1090f1c4250677208"

def verify_scope(mode, env, event, version, head, parents, ancestry):
    if env["GITHUB_REPOSITORY"] != REPO or version != "1.4.00" or env["GITHUB_ACTIONS"] != "true":
        raise ValueError("not v1.4.00")
    if mode == "--pr21":
        pr = event["pull_request"]
        if (event["number"] == 21 and env["GITHUB_EVENT_NAME"] == "pull_request"
                and env["GITHUB_REF"] == "refs/pull/21/merge" and env["GITHUB_SHA"] == head
                and pr["head"]["repo"]["full_name"] == pr["base"]["repo"]["full_name"] == REPO
                and pr["head"]["ref"] == BRANCH[11:] and pr["base"]["ref"] == "main"
                and pr["base"]["sha"] == RELEASE and parents == [RELEASE, pr["head"]["sha"]]
                and ancestry == [PR_PARENT]):
            return
    elif mode == "--tagged" and head == RELEASE:
        if (env["GITHUB_EVENT_NAME"] == "workflow_dispatch" and env["GITHUB_REF"] == "refs/heads/main"
                and event["inputs"]["milestone_version"] == version
                and env["GITHUB_WORKFLOW_REF"] == REPO+"/.github/workflows/pages.yml@refs/heads/main"):
            return
        if (env["GITHUB_EVENT_NAME"] == "push" and env["GITHUB_REF"] == BRANCH
                and env["GITHUB_WORKFLOW_REF"] == REPO+"/.github/workflows/infrastructure-offline-acceptance.yml@"+BRANCH
                and ancestry == [PR_PARENT]):
            return
    raise ValueError("outside approved milestone scope")

def main():
    scoped = sys.argv[1:] in (["--pr21"], ["--tagged"])
    if scoped:
        event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
        mode = sys.argv[1]
        head = subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
        if mode == "--tagged" and subprocess.check_output(["git","rev-parse","refs/tags/v1.4.00^{commit}"],text=True).strip() != RELEASE:
            raise ValueError("release tag changed")
        verify_scope(mode, os.environ, event, Path("VERSION").read_text().strip(), head, parents_of("HEAD"),
                     parents_of("HEAD^2" if mode == "--pr21" else os.environ["GITHUB_SHA"]))
    else:
        raise ValueError("explicit scoped mode required")
    root = Path("_build/security-audit") / mode[2:]
    root.mkdir(parents=True)
    args = [("installed", []), ("figures", ["-r", "requirements-figures.txt"]),
            ("manim", ["-r", "/tmp/manim-audit.txt"])]
    success = True
    for label, flags in args:
        try:
            if not audit(root, label, flags):
                success = False
        except Exception as exc:
            print(f"{label}: blocked: {exc}", flush=True)
            (root/(label+".error.txt")).write_text(str(exc))
            success = False
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
