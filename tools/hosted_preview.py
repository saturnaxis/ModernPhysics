"""Development only. Trusted verification uses Git objects, never candidate code."""
import hashlib
import json
import os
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


def verify(root, report, base, source):
    plan = scope(root, base, source)
    require(plan is not None, "comprehensive evidence required")
    final = report["final_provenance"]
    require(report["mode"] == "development-preview" and report["auto_scope"] == "chapter-local"
            and report["comparison_base"] == base and report["commit"] == final["commit"] == source
            and report["tree"] == final["tree"] == plan["target_tree"]
            and report["clean"] is True and final["clean"] is True
            and report["success"] is True and report["status"] == "passed"
            and report["promotion_eligible"] is False
            and report["build_mode"] in ("incremental", "cold-comprehensive-build")
            and report["plan"] == plan["commands"], "invalid development coverage")
    stages = report["stages"]
    require([s["name"] for s in stages] == list(STAGES)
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
    base = baseline()
    plan = scope(ROOT, base, source)
    if not plan:
        print("Comprehensive preview required", flush=True)
        return f.main(["--selection-file"])
    output = f.new_output()
    selected = plan["commands"]
    report = dict(f.provenance(ROOT), mode="development-preview", auto_scope="chapter-local",
                  comparison_base=base, plan=selected, stages=[], success=False,
                  promotion_eligible=False, status="running")
    print("Chapter scope", plan["chapters"], "browser indices", plan["selection"]["browser"], flush=True)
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
        stage("scientific", lambda: f.preflight.run(selected["scientific"], output/"scientific",
              workers=4, parallel_group=f.preflight.AUDITED))
        stage("isolated-book-and-thebe", book)
        stage("rendered", lambda: f.preflight.run(selected["rendered"], output/"rendered"))
        stage("browser", lambda: f.browser.run(selected["browser"], output/"browser",
              workers=4, timeout_overrides=f.browser.SUITE_TIMEOUTS))
        report.update(final_provenance=f.provenance(ROOT), success=True, status="passed")
        verify(ROOT, report, base, source)
    except Exception:
        report.update(status="failed", success=False)
        raise
    finally:
        (output/"plan.json").write_bytes(p.canonical(report))
        print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    source = os.environ["GITHUB_SHA"]
    p.focused.guard(os.environ, True)
    require(os.environ["GITHUB_REF"] == "refs/heads/development" and os.environ["GITHUB_EVENT_NAME"] == "push"
            and os.environ["GITHUB_REPOSITORY"] == "saturnaxis/ModernPhysics"
            and p.git(ROOT, "rev-parse", "HEAD").decode().strip() == source, "exact development push required")
    action, = sys.argv[1:]
    if action == "plan":
        base = baseline()
        plan = scope(ROOT, base, source)
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            print("base="+(base if plan else "cold"), file=out)
            print("browser=true", file=out)
        print(json.dumps(plan or {"mode":"comprehensive"}, indent=2))
    elif action == "run":
        sys.exit(run(source))
    elif action == "seal":
        seal(source)
    else:
        raise ValueError("unknown action")
