"""Development only. Trusted verification uses Git objects, never candidate code."""
import hashlib
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import time

import prepush_validation as p
from validated_artifact import require

ROOT = p.ROOT
CACHE = ROOT / "_build"
SEAL = CACHE / "preview-cache.json"
STAGES = ("source", "scientific", "isolated-book-and-thebe", "rendered", "browser")
LIGHT_STAGES = ("source", "isolated-book-and-thebe", "rendered")


def authority(root):
    return p.git(root, "rev-parse", "refs/remotes/origin/main").decode().strip()


def light_plan(root, base, source, accepted):
    """Only audited Chapter 5 subreleases; cumulative changes must also be local."""
    if not p.sha(source):
        return None
    version = p.git(root, "show", source+":VERSION").decode().strip()
    if not re.fullmatch(r"1\.4\.(?:0[5-9]|10)\.\d{2}(?:\.\d{2})*", version):
        return None
    plan, cumulative = scope(root, base, source), scope(root, accepted, source)
    if not plan or not cumulative or plan["chapters"] != [5] or cumulative["chapters"] != [5]:
        return None
    return plan


def light_commands(plan):
    return dict(plan["commands"], scientific=[], browser=[])


def scope(root, base, source):
    """Compare with the published source, including any intervening failed pushes."""
    if not p.sha(base) or not p.sha(source):
        return None
    try:
        p.git(root, "merge-base", "--is-ancestor", base, source)
        result = p.make_plan(root, base, p.tree_for(root, source))
    except subprocess.CalledProcessError:
        return None
    if result["mode"] != "chapter-local" or not result["commands"]["browser"]:
        return None
    return result


def baseline():
    snapshot = p.git(ROOT, "rev-parse", "refs/remotes/origin/pages-snapshots").decode().strip()
    state = json.loads(p.git(ROOT, "show", snapshot+":state.json"))
    manifest = json.loads(p.git(ROOT, "show", snapshot+":publication.json"))
    if state["status"] not in ("committed", "content-recovered"):
        return None
    return manifest["preview"]["source"]


def verify(root, report, base, source, *, accepted=None):
    light = report.get("mode") == "development-preview-lightweight"
    plan = light_plan(root, base, source, accepted) if light else scope(root, base, source)
    require(plan is not None, "comprehensive evidence required")
    final = report["final_provenance"]
    require(report["mode"] in ("development-preview", "development-preview-lightweight") and report["auto_scope"] == "chapter-local"
            and report["comparison_base"] == base and report["commit"] == final["commit"] == source
            and report["tree"] == final["tree"] == plan["target_tree"]
            and report["clean"] is True and final["clean"] is True
            and report["success"] is True and report["status"] == "passed"
            and report["promotion_eligible"] is False
            and report["build_mode"] in ("incremental", "cold-comprehensive-build")
            and report["plan"] == (light_commands(plan) if light else plan["commands"]), "invalid development coverage")
    if light:
        require(report.get("acceptance_base") == accepted and report.get("regression_status") == "pending",
                "invalid deferred regression status")
    stages = report["stages"]
    require([s["name"] for s in stages] == list(LIGHT_STAGES if light else STAGES)
            and all(s["status"] == "passed" and type(s["exit_code"]) is int
                    and s["exit_code"] == 0 for s in stages), "missing or failed preview stage")


def inventory():
    result = {}
    require(not CACHE.is_symlink(), "linked build")
    for path in CACHE.rglob("*"):
        require(not path.is_symlink(), "linked cache member")
        if path.is_file() and path != SEAL:
            with path.open("rb") as stream:
                result[path.relative_to(CACHE).as_posix()] = hashlib.file_digest(stream, "sha256").hexdigest()
    return result


def seal(source):
    p.require_clean(ROOT)
    require(p.git(ROOT, "rev-parse", "HEAD").decode().strip() == source, "changed HEAD")
    marker = ROOT / p.CACHE
    require(not marker.is_symlink() and not SEAL.is_symlink(), "linked marker")
    marker.write_bytes(p.canonical(p.cache_record(ROOT, source, p.tree_for(ROOT, source))))
    times = {}
    for name in p.git(ROOT, "ls-files", "-z").decode().split("\0"):
        path = ROOT/name
        if name and not path.is_symlink() and path.is_file():
            times[name] = path.stat().st_mtime_ns
    SEAL.write_bytes(p.canonical(dict(files=inventory(), times=times)))


def restore(plan):
    if not p.warm_cache(ROOT, plan):
        return False
    try:
        files = inventory()
        seal_data = json.loads(SEAL.read_bytes())
        if files != seal_data["files"]:
            return False
        changed = {name for _, name in plan["changes"]}
        # A fresh Actions checkout otherwise makes every source look newer.
        for name in p.git(ROOT, "ls-files", "-z").decode().split("\0"):
            path = ROOT/name
            if name and name not in changed and not path.is_symlink() and path.is_file():
                stamp = seal_data["times"][name]
                os.utime(path, ns=(stamp, stamp))
        return True
    except (OSError, ValueError, TypeError, KeyError, OverflowError):
        return False


def run(source):
    f = p.focused
    acceptance = os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
    accepted = authority(ROOT)
    base = accepted if acceptance else baseline()
    plan = scope(ROOT, base, source)
    light = not acceptance and light_plan(ROOT, base, source, accepted) is not None
    if not plan:
        print("Comprehensive preview required", flush=True)
        return f.main(["--comprehensive"] if acceptance else ["--selection-file"])
    output = f.new_output()
    selected = light_commands(plan) if light else plan["commands"]
    report = dict(f.provenance(ROOT), mode="development-preview", auto_scope="chapter-local",
                  comparison_base=base, plan=selected, stages=[], success=False,
                  promotion_eligible=False, status="running")
    if light:
        report.update(mode="development-preview-lightweight", acceptance_base=accepted, regression_status="pending")
    if acceptance:
        report.update(acceptance_base=accepted, regression_status="requested")
    print("Chapter scope", plan["chapters"], "browser indices", ([] if light else plan["selection"]["browser"]), flush=True)
    def stage(name, task):
        start = time.monotonic()
        row = dict(name=name, status="failed")
        report["stages"].append(row)
        try:
            row["exit_code"] = task()
            require(row["exit_code"] == 0, name+" failed")
            row["status"] = "passed"
        finally:
            row["wall_seconds"] = round(time.monotonic()-start, 3)
    def book():
        if not restore(plan):
            (ROOT/p.CACHE).unlink(missing_ok=True)
        report["build_mode"] = p.build(ROOT, plan, output)
        return 0
    try:
        p.verified_plan(ROOT, base, p.canonical(plan))
        stage("source", lambda: f.preflight.run(selected["source"], output/"source"))
        if not light:
            stage("scientific", lambda: f.preflight.run(selected["scientific"], output/"scientific",
                  workers=4, parallel_group=f.preflight.AUDITED))
        stage("isolated-book-and-thebe", book)
        stage("rendered", lambda: f.preflight.run(selected["rendered"], output/"rendered"))
        if not light:
            stage("browser", lambda: f.browser.run(selected["browser"], output/"browser",
                  workers=4, timeout_overrides=f.browser.SUITE_TIMEOUTS))
        report.update(final_provenance=f.provenance(ROOT), success=True, status="passed")
        verify(ROOT, report, base, source, accepted=accepted)
        if acceptance:
            report["regression_status"] = "passed"
    except Exception:
        report.update(status="failed", success=False)
        raise
    finally:
        (output/"plan.json").write_bytes(p.canonical(report))
        print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    source = os.environ["GITHUB_SHA"]
    acceptance = os.environ["GITHUB_EVENT_NAME"] == "workflow_dispatch"
    p.focused.guard(os.environ, not acceptance)
    require(os.environ["GITHUB_REF"] == "refs/heads/development" and os.environ["GITHUB_EVENT_NAME"] in ("push", "workflow_dispatch")
            and os.environ["GITHUB_REPOSITORY"] == "saturnaxis/ModernPhysics"
            and p.git(ROOT, "rev-parse", "HEAD").decode().strip() == source, "exact development push required")
    action, = sys.argv[1:]
    if acceptance:
        require(os.environ.get("MP_ACCEPTANCE_SOURCE") == source and action != "seal", "exact nonpublishing acceptance required")
    if action == "plan":
        base = authority(ROOT) if acceptance else baseline()
        plan = scope(ROOT, base, source)
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            print("base="+(base if plan else "cold"), file=out)
            light = not acceptance and light_plan(ROOT, base, source, authority(ROOT)) is not None
            print("browser="+str(not light).lower(), file=out)
        print(json.dumps(plan or {"mode":"comprehensive"}, indent=2))
    elif action == "run":
        sys.exit(run(source))
    elif action == "seal":
        seal(source)
    else:
        raise ValueError("unknown action")
