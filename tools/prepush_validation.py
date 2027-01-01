"""Nondeploying pre-push plan and independently recomputed incremental validation.

Hosted previews share the planner and isolated build. Local execution remains nondeploying.
The caller supplies the accepted remote base, independently obtained from Git.
"""
import argparse
import importlib.metadata
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import build_book_isolated as isolated
import dependency_selection as dependency
import run_focused_validation as focused
from chapter_certification import canonical, digest
from validated_artifact import require, require_clean

ROOT = focused.ROOT
PAGES = dict(enumerate((
    "birth-of-modern-physics", "special-theory-of-relativity", "experimental-quantum-physics",
    "structure-of-the-atom", "quantum-mechanics-part1", "quantum-mechanics-part2",
    "hydrogen-atom", "statistical-physics", "molecules-and-lasers", "semiconductors",
    "nuclear-physics", "particle-physics"), 1))
NOTEBOOKS = {f"Chapter_{n}/{stem}.ipynb": n for n, stem in PAGES.items()}
STATIC_LOCAL = {name: (4, set(suites)) for name, suites in dependency.LOCAL.items()}
STATIC_LOCAL.update({name: (3, {1}) for name in (
    "_static/blackbody-radiation-v1.3.html", "_static/photoelectric-effect.html",
    "_static/hydrogen-spectral-series.html", "_static/compton-scattering.html")})
# Existing exact figure mappings and audited standalone interactives are reused.
FIGURES = {name: (4, set(suites)) for name, suites in focused.FIGURE_DEPENDENCIES.items()}
METADATA = {"Design/CHANGELOG.md", "VERSION"}
CACHE = "_build/prepush-cache.json"


def git(root, *args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=root)


def sha(value):
    return type(value) is str and re.fullmatch("[0-9a-f]{40}", value) is not None


def tree_for(root, ref):
    require(sha(ref), "full commit SHA required")
    require(git(root, "cat-file", "-t", ref).strip() == b"commit", "not a commit")
    return git(root, "rev-parse", ref+"^{tree}").decode().strip()


def manifest_bytes(root, tree, path):
    return git(root, "show", f"{tree}:{path}")


def diffs(root, base, target):
    raw = git(root, "diff", "--no-renames", "--no-ext-diff", "--name-status", "-z", base, target)
    parts = raw.decode("utf-8").split("\0")
    require(parts.pop() == "" and len(parts) % 2 == 0, "malformed diff")
    return sorted([list(row) for row in zip(parts[::2], parts[1::2])], key=lambda row: row[1])


def notebook_dependencies(raw):
    """Conservative structural/cross-reference signature, not code analysis."""
    notebook = json.loads(raw)
    signature = [notebook.get("metadata"), notebook.get("nbformat"), notebook.get("nbformat_minor")]
    for cell in notebook["cells"]:
        source = "".join(cell.get("source", []))
        for line in source.splitlines():
            # Headings, named targets, imports, directives and cross-chapter paths
            # can affect shared navigation, references or dependencies.
            if re.match(r"\s*(?:#{1,6}\s|\([^)]*\)=|\.{2}\s+_|(?:from|import)\s)", line) or \
                    re.search(r"Chapter_\d+[/\\]|\.\./|\{(?:ref|include|literalinclude|doc)\}|"
                              r"\{(?:glue|figure|figure-md|image|include|literalinclude)[^}]*\}", line):
                signature.append(line.strip())
    return signature


def prose_only(before_raw, after_raw):
    """Same conservative ordinary-markdown rule as the existing focused planner."""
    before, after = json.loads(before_raw), json.loads(after_raw)
    if len(before["cells"]) != len(after["cells"]):
        return False
    changed = False
    for old, new in zip(before["cells"], after["cells"]):
        if old == new:
            continue
        if old.get("cell_type") != "markdown" or new.get("cell_type") != "markdown":
            return False
        for cell in (old, new):
            if not re.fullmatch(r"[A-Za-z0-9 .,;!?\n\r\t]+", "".join(cell.pop("source"))):
                return False
        if old != new:
            return False
        changed = True
    return changed and before == after


def select(root, base, target, changes, manifests, inventory):
    require(inventory == focused.FOCUSED_BROWSER_INVENTORY, "browser identities changed")
    full, _ = focused.chapter_selection(["UNCLASSIFIED:global"], manifests, inventory)
    chapters, browsers, scope_wrap, scope_reading, reasons = set(), set(), set(), set(), []
    mode = "chapter-local"
    for status, path in changes:
        if status != "M":
            reasons.append(f"{status}:{path}: addition/deletion/type/mode uncertainty")
            continue
        # Reject executable bit or file type changes even when reported as M.
        old_mode = git(root, "ls-tree", base, "--", path).split(b" ", 1)[0]
        new_mode = git(root, "ls-tree", target, "--", path).split(b" ", 1)[0]
        if old_mode != b"100644" or new_mode != old_mode:
            reasons.append(f"{path}: unsupported mode change")
            continue
        if path in METADATA:
            continue
        if path in NOTEBOOKS:
            chapter = NOTEBOOKS[path]
            try:
                before_raw = manifest_bytes(root, base, path)
                after_raw = manifest_bytes(root, target, path)
                if notebook_dependencies(before_raw) != notebook_dependencies(after_raw):
                    reasons.append(f"{path}: structural or dependency references changed")
                    continue
                prose = prose_only(before_raw, after_raw)
            except (ValueError, TypeError, KeyError):
                reasons.append(f"{path}: unclassifiable notebook")
                continue
            chapters.add(chapter)
            scope_reading.add(chapter)
            if prose:
                continue
            if chapter in (3, 4):
                scope_wrap.add(chapter)
            if chapter == 3:
                browsers.update((1, 3))
            elif chapter == 4:
                browsers.update(range(4, 20))
            continue
        if path in STATIC_LOCAL or path in FIGURES:
            chapter, indices = (STATIC_LOCAL | FIGURES)[path]
            chapters.add(chapter)
            browsers.update(indices)
            continue
        reasons.append(f"{path}: shared or unaudited dependency")
    if reasons:
        mode = "comprehensive"
        indices = full
        chapters = set(PAGES)
    elif not chapters:
        mode = "metadata-only" if changes else "no-change"
        indices = dict(full, rendered=[], browser=[])
    else:
        if scope_wrap:
            browsers.add(2)
        if scope_reading:
            browsers.add(20)
        indices = dict(full, browser=sorted(browsers))
    resolved = focused.plan(*(indices[k] for k in focused.KEYS), manifests, inventory)
    if mode == "chapter-local":
        resolved["browser"] = [list(command) for command in resolved["browser"]]
        # Optional development-only subscopes: unchanged full manifest commands
        # remain in use for comprehensive mode and every existing workflow.
        for command in resolved["browser"]:
            if command[0] == "tools/test_code_wrap_browser.py":
                command.extend(v for n in sorted(scope_wrap) for v in ("--chapter", str(n)))
            if command[0] == "tools/test_reading_browser.py":
                command.extend(v for n in sorted(scope_reading) for v in ("--chapter", str(n)))
    return dict(mode=mode, chapters=sorted(chapters), reasons=reasons,
                selection=indices, commands=resolved)


def make_plan(root, base, target):
    root = Path(root).resolve()
    base_tree = tree_for(root, base)
    require(sha(target) and git(root, "cat-file", "-t", target).strip() == b"tree",
            "invalid proposed tree")
    preflight_raw = manifest_bytes(root, target, "tools/preflight_suites.json")
    browser_raw = manifest_bytes(root, target, "tools/browser_suites.json")
    for label, raw in (("preflight", preflight_raw), ("browser", browser_raw)):
        require(dependency.blob_id(raw) == dependency.PINS[label],
                f"{label} manifest changed: full inventory re-audit required")
    changes = diffs(root, base_tree, target)
    selected = select(root, base_tree, target, changes, json.loads(preflight_raw), json.loads(browser_raw))
    return dict(schema=1, base=base, base_tree=base_tree, target_tree=target,
                manifest_blobs=dependency.PINS, changes=changes,
                publication_eligible=False, required_milestone_invocations=80, **selected)


def check_index_flags(root):
    # Git can hide modified worktree inputs behind assume-unchanged/skip-worktree.
    entries = git(root, "ls-files", "-v", "-z").split(b"\0")
    require(all(not row or row[:1] == b"H" for row in entries),
            "unsupported assume-unchanged, skip-worktree or conflict entries")


def staged_plan(root, base):
    root = Path(root).resolve()
    tree_for(root, base)
    check_index_flags(root)
    git(root, "merge-base", "--is-ancestor", base, "HEAD")
    # Include staged additions, modifications/deletions and already committed
    # local changes since the accepted remote base; never silently ignore edits.
    require(not git(root, "diff", "--name-only", "-z"), "unstaged changes exist")
    require(not git(root, "ls-files", "--others", "--exclude-standard", "-z"), "untracked files exist")
    target = git(root, "write-tree").decode().strip()
    result = make_plan(root, base, target)
    require(git(root, "write-tree").decode().strip() == target
            and not git(root, "diff", "--name-only", "-z")
            and not git(root, "ls-files", "--others", "--exclude-standard", "-z"),
            "index or working tree changed while planning")
    return result


def verified_plan(root, base, raw):
    root = Path(root).resolve()
    require_clean(root)
    check_index_flags(root)
    tree_for(root, base)
    head = git(root, "rev-parse", "HEAD").decode().strip()
    git(root, "merge-base", "--is-ancestor", base, head)
    target = tree_for(root, head)
    expected = make_plan(root, base, target)
    require(type(raw) is bytes and raw == canonical(expected),
            "plan does not match actual committed Git changes")
    require_clean(root)
    require(git(root, "rev-parse", "HEAD").decode().strip() == head, "HEAD changed")
    return expected, head


def runtime_key():
    packages = sorted((d.metadata["Name"], d.version) for d in importlib.metadata.distributions())
    return digest(canonical([sys.version, packages, sys.executable]))


def cache_record(root, head, tree):
    return dict(schema=1, root=str(root.resolve()), commit=head, tree=tree, runtime=runtime_key())


def warm_cache(root, plan):
    if plan["mode"] != "chapter-local":
        return False
    try:
        marker = root / CACHE
        return (not marker.is_symlink() and json.loads(marker.read_bytes()) ==
                cache_record(root, plan["base"], plan["base_tree"])
                and (root/"_build/html/index.html").is_file()
                and (root/"_build/.doctrees/environment.pickle").is_file())
    except (OSError, ValueError):
        return False


def build(root, plan, output):
    """Reuse only the immediately preceding successful local build cache."""
    require(not (root/"_build").is_symlink(), "linked build root")
    warm = warm_cache(root, plan)
    marker = root / CACHE
    marker.unlink(missing_ok=True)  # invalidate before any work, also on failure
    require_clean(root)
    asset = root/isolated.ASSET
    require(isolated.digest(asset) == isolated.ACCEPTED_SHA, "protected asset differs")
    if warm:
        # Sphinx detects changed source mtimes; content remains unchanged.
        for status, name in plan["changes"]:
            if status == "M":
                os.utime(root/name, None)
        with tempfile.TemporaryDirectory(prefix="modernphysics-prepush-") as tmp:
            env, generated = isolated.kernel_environment(root, Path(tmp))
            subprocess.run(["jupyter-book", "build", "."], cwd=root, env=env, check=True)
            if any(name == "Chapter_3/experimental-quantum-physics.ipynb"
                   for _, name in plan["changes"]):
                require(generated.is_file(), "changed Chapter 3 did not exercise PNG redirect")
            if generated.exists():
                require(generated.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n", "invalid redirected PNG")
    else:
        subprocess.run(["jupyter-book", "clean", ".", "--all"], cwd=root, check=True)
        isolated.build(root)
    require_clean(root)
    require(isolated.digest(asset) == isolated.ACCEPTED_SHA, "protected asset changed")
    subprocess.run([sys.executable, "tools/clean_rendered_thebe.py", "--html", "_build/html",
                    "--report", str(output/"thebe-cleanup.json")], cwd=root, check=True)
    return "incremental" if warm else "cold-comprehensive-build"


def execute(root, base, raw, output, workers=2):
    root = Path(root).resolve()
    output = Path(output).resolve()
    require(not output.is_relative_to(root), "diagnostics must be outside checkout")
    require(root == ROOT.resolve(), "execution must use the current repository tools")
    require(os.environ.get("GITHUB_ACTIONS") != "true", "local nondeploying execution only")
    require(workers in (1, 2, 4), "invalid workers")
    plan, head = verified_plan(root, base, raw)
    require(not (root/"_build").is_symlink(), "linked build root")
    output.mkdir(parents=True, exist_ok=False)
    marker = root / CACHE
    # Retain an existing marker only until build consumes it. No failed check
    # may leave a reusable marker.
    selected = plan["commands"]
    report = dict(plan=plan, commit=head, success=False, publication_eligible=False,
                  stages=[])
    def check(name, fn):
        report["stages"].append(name)
        require(fn() == 0, f"{name} failed")
    try:
        check("source", lambda: focused.preflight.run(selected["source"], output/"source"))
        check("scientific", lambda: focused.preflight.run(selected["scientific"], output/"scientific",
              workers=workers, parallel_group=focused.preflight.AUDITED))
        if selected["build"]:
            report["build_mode"] = build(root, plan, output)
            check("rendered", lambda: focused.preflight.run(selected["rendered"], output/"rendered"))
        if selected["browser"]:
            check("browser", lambda: focused.browser.run(selected["browser"], output/"browser",
                  workers=workers, timeout_overrides=focused.browser.SUITE_TIMEOUTS))
        require_clean(root)
        require(git(root, "rev-parse", "HEAD").decode().strip() == head, "HEAD changed during execution")
        if selected["build"]:
            marker.write_bytes(canonical(cache_record(root, head, plan["target_tree"])))
        report["success"] = True
    finally:
        if not report["success"]:
            marker.unlink(missing_ok=True)
        (output/"prepush-report.json").write_bytes(canonical(report))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("plan", "verify", "execute"))
    parser.add_argument("--base", required=True, help="independently retrieved accepted development SHA")
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    require(not args.plan.resolve().is_relative_to(ROOT.resolve()), "plan must be outside checkout")
    if args.action == "plan":
        data = staged_plan(ROOT, args.base)
        with args.plan.open("xb") as handle:
            handle.write(canonical(data))
        print(json.dumps(data, indent=2))
    elif args.action == "verify":
        data, _ = verified_plan(ROOT, args.base, args.plan.read_bytes())
        print(json.dumps(data, indent=2))
    else:
        require(args.output is not None, "execute requires external --output directory")
        execute(ROOT, args.base, args.plan.read_bytes(), args.output)


if __name__ == "__main__":
    main()
