"""Offline performance fixtures and historical evidence checks.

The branch-specific benchmark workflow is retired. The preview regression
uses the fixture helpers in a disposable checkout.
"""
import copy
import json
import time

import prepush_validation as p
from chapter_certification import canonical
from validated_artifact import require, require_clean

BRANCH = "refs/heads/performance-acceptance/v1.3.09.06"
WORKFLOW = ".github/workflows/performance-acceptance.yml"
REPOSITORY = "saturnaxis/ModernPhysics"
MARKER = "ModernPhysics performance acceptance fixture."
KEYS = ("source", "scientific", "rendered", "browser")


def guard(env, head):
    require(env.get("GITHUB_ACTIONS") == "true"
            and env.get("GITHUB_REPOSITORY") == REPOSITORY
            and env.get("GITHUB_REF") == BRANCH
            and env.get("GITHUB_EVENT_NAME") == "push"
            and env.get("GITHUB_SHA") == head
            and env.get("GITHUB_WORKFLOW_REF") == f"{REPOSITORY}/{WORKFLOW}@{BRANCH}",
            "dedicated nondeploying acceptance workflow required")


def full_plan(plan, root):
    result = copy.deepcopy(plan)
    manifest = json.loads((root/"tools/preflight_suites.json").read_bytes())
    browser = json.loads((root/"tools/browser_suites.json").read_bytes())
    p.require(p.dependency.blob_id((root/"tools/preflight_suites.json").read_bytes())
              == p.dependency.PINS["preflight"]
              and p.dependency.blob_id((root/"tools/browser_suites.json").read_bytes())
              == p.dependency.PINS["browser"], "manifest changed")
    require(browser == p.focused.FOCUSED_BROWSER_INVENTORY, "browser inventory changed")
    indices, mode = p.focused.chapter_selection(["UNCLASSIFIED:benchmark"], manifest, browser)
    result.update(mode=mode, selection=indices,
                  commands=p.focused.plan(*(indices[key] for key in p.focused.KEYS), manifest, browser))
    require(sum(len(result["commands"][k]) for k in KEYS) == 80, "incomplete comprehensive inventory")
    return result


def verify_results(folder, commands, browser=False):
    records = json.loads((folder/"summary.json").read_bytes())
    metrics = json.loads((folder/"metrics.json").read_bytes())
    key = "suite" if browser else "command"
    require(type(records) is list and len(records) == len(commands)
            and [r["index"] for r in records] == list(range(1, len(commands)+1))
            and [r[key] for r in records] == commands
            and all(type(r["exit_code"]) is int and r["exit_code"] == 0 for r in records)
            and metrics["expected"] == metrics["executed"] == len(commands)
            and metrics["success"] is True, "incomplete or failed phase inventory")
    return len(records)


def verify_rendered(root, chapter):
    path = root/"_build/html"/f"Chapter_{chapter}"/(p.PAGES[chapter]+".html")
    require(MARKER in path.read_text(), "fixture missing from rendered chapter")


def phase(root, plan, folder, *, expected_mode, chapter=None):
    head = p.git(root,"rev-parse","HEAD").decode().strip()
    require(p.tree_for(root,head) == plan["target_tree"], "unexpected phase tree")
    require_clean(root)
    folder.mkdir()
    marker = root/p.CACHE
    stats = dict(commit=head, tree=plan["target_tree"], mode=plan["mode"], success=False,
                 publication_eligible=False, seconds={}, executed={})
    started = time.monotonic()
    def timed(name, fn):
        start = time.monotonic()
        try:
            return fn()
        finally:
            stats["seconds"][name] = round(time.monotonic()-start, 3)
    commands = plan["commands"]
    def check(name, fn, browser=False):
        require(timed(name, fn) == 0, f"{name} failed")
        stats["executed"][name] = verify_results(folder/name, commands[name], browser)
    try:
        check("source",lambda: p.focused.preflight.run(commands["source"],folder/"source"))
        check("scientific",lambda: p.focused.preflight.run(commands["scientific"],folder/"scientific",
              workers=2, parallel_group=p.focused.preflight.AUDITED))
        stats["build_mode"] = timed("build", lambda: p.build(root,plan,folder))
        require(stats["build_mode"] == expected_mode, "unexpected cold/warm build mode")
        if chapter is not None:
            verify_rendered(root, chapter)
        check("rendered",lambda: p.focused.preflight.run(commands["rendered"],folder/"rendered"))
        check("browser",lambda: p.focused.browser.run(commands["browser"],folder/"browser",
              workers=2, timeout_overrides=p.focused.browser.SUITE_TIMEOUTS),True)
        require_clean(root)
        require(p.git(root,"rev-parse","HEAD").decode().strip() == head, "phase HEAD changed")
        marker.write_bytes(canonical(p.cache_record(root,head,plan["target_tree"])))
        stats["success"] = True
    finally:
        if not stats["success"]:
            marker.unlink(missing_ok=True)
        stats["wall_seconds"] = round(time.monotonic()-started,3)
        (folder/"phase.json").write_bytes(canonical(stats))
        print("PERFORMANCE_PHASE", json.dumps(stats,sort_keys=True),flush=True)
    return stats


def stage_fixture(root, chapter):
    """Append a visible paragraph to a nonprotected markdown cell in a local commit."""
    name = f"Chapter_{chapter}/{p.PAGES[chapter]}.ipynb"
    path = root/name
    doc = json.loads(path.read_bytes())
    require(chapter in (5, 6), "benchmark must not edit protected Chapter 4 notebook")
    cell = next(c for c in doc["cells"] if c["cell_type"] == "markdown"
                and "".join(c["source"]).startswith("# "))
    require(MARKER not in path.read_text(), "fixture already present")
    cell["source"] = list(cell["source"]) if isinstance(cell["source"],list) else cell["source"].splitlines(True)
    cell["source"].append("\n\n"+MARKER+"\n")
    path.write_text(json.dumps(doc,ensure_ascii=False,indent=1)+"\n")
    p.git(root,"add","--",name)


def commit_fixture(root):
    p.git(root,"-c","user.name=ModernPhysics acceptance fixture","-c",
          "user.email=fixture@example.invalid","commit","-qm","Disposable performance fixture")


def compare(warm,cold):
    require(warm["success"] is True and cold["success"] is True
            and warm["commit"] == cold["commit"] and warm["tree"] == cold["tree"]
            and warm["build_mode"] == "incremental" and cold["build_mode"] == "cold-comprehensive-build"
            and sum(cold["executed"].values()) == 80 and cold["executed"]["browser"] == 20
            and all(warm["executed"][k] == cold["executed"][k] for k in KEYS[:-1])
            and 0 < warm["executed"]["browser"] < 20,
            "incomparable benchmark phases")
    result = {}
    for name, a, b in (("build",warm["seconds"]["build"],cold["seconds"]["build"]),
                       ("browser",warm["seconds"]["browser"],cold["seconds"]["browser"]),
                       ("validation",warm["wall_seconds"],cold["wall_seconds"])):
        require(type(a) in (float,int) and type(b) in (float,int) and a > 0 and b > 0,
                "missing measured phase duration")
        result[name] = dict(warm_seconds=a,cold_seconds=b,saved_seconds=round(b-a,3),
                            saved_percent=round(100*(b-a)/b,2))
    return result


def benchmark(root, output):
    raise ValueError("Dedicated performance branch benchmark retired")


if __name__ == "__main__":
    raise SystemExit("Use the development preview workflow")
