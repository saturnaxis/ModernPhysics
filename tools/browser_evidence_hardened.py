"""Nondeploying browser evidence review. Never authorizes test omission.

Trust anchors must be acquired independently from protected CI, not from the
receipt or an arbitrary repository file. No hosted issuer is enabled here.
"""
import hashlib
import importlib.metadata
import json
import os
import platform
import re
import stat
import subprocess
import sys
from pathlib import Path, PurePosixPath

from chapter_certification import canonical, digest

REPOSITORY = "saturnaxis/ModernPhysics"
WORKFLOW = ".github/workflows/pages.yml"
MANIFEST = "tools/browser_suites.json"
MANIFEST_BLOB = "22709e407bf0252fe005c4050bd8371036d4f5b0"
MANIFEST_SHA256 = "109d240788dc63e57c405ff87484b741c2f1b82cad26dda3fe254536477d4609"
ENV_KEYS = {"python", "packages", "platform", "chromium", "fonts", "launch", "process"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def hex_id(value, length):
    return isinstance(value, str) and re.fullmatch(f"[0-9a-f]{{{length}}}", value) is not None


def keys(value, expected):
    require(type(value) is dict and set(value) == set(expected), "invalid schema fields")


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def decode(raw):
    require(type(raw) is bytes, "evidence must be immutable bytes")
    value = json.loads(raw, object_pairs_hook=unique_pairs)
    require(canonical(value) == raw, "noncanonical evidence")
    return value


def safe_name(name):
    return (isinstance(name, str) and name and "\\" not in name
            and not any(ord(c) < 32 for c in name)
            and not PurePosixPath(name).is_absolute()
            and PurePosixPath(name).as_posix() == name
            and not {"..", ".", ".git"}.intersection(name.split("/")))


def inventory(value, source=False):
    require(type(value) is dict and bool(value), "empty inventory")
    for name, item in value.items():
        require(safe_name(name), "unsafe inventory path")
        if source:
            keys(item, {"mode", "sha256"})
            require(item["mode"] in ("100644", "100755"), "unsupported Git mode")
            item = item["sha256"]
        require(hex_id(item, 64), "invalid digest")


def file_bytes(path):
    # Reject links and special files; hold an open descriptor for the read.
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as handle:
        before = os.fstat(handle.fileno())
        require(stat.S_ISREG(before.st_mode), "not a regular file")
        raw = handle.read()
        after = os.fstat(handle.fileno())
        require((before.st_size, before.st_mtime_ns, before.st_ctime_ns)
                == (after.st_size, after.st_mtime_ns, after.st_ctime_ns),
                "file changed during read")
    return raw


def tree(root):
    require(root.is_dir() and not root.is_symlink(), "invalid inventory root")
    result = {}
    for path in sorted(root.rglob("*")):
        require(not path.is_symlink(), "linked inventory path")
        if path.is_dir():
            continue
        name = path.relative_to(root).as_posix()
        result[name] = digest(file_bytes(path))
    inventory(result)
    return result


def measure_environment():
    """Measure actual local runtime. Missing Chromium/fonts => no evidence."""
    import playwright
    from playwright.sync_api import sync_playwright

    packages = sorted((d.metadata["Name"], d.version)
                      for d in importlib.metadata.distributions())
    require(bool(packages) and all(n and v for n, v in packages), "missing packages")
    fonts = subprocess.check_output(["fc-list", "--format=%{file}\\n"], text=True)
    font_paths = sorted(set(fonts.splitlines()))
    require(bool(font_paths), "missing fonts")
    font_hashes = {name: digest(file_bytes(Path(name).resolve())) for name in font_paths}
    launch = {"headless": True}
    with sync_playwright() as p:
        binary = Path(p.chromium.executable_path)
        require(binary.is_file(), "Chromium unavailable")
        browser = p.chromium.launch(**launch)
        try:
            chromium = {"version": browser.version,
                        "installation": tree(binary.parent.parent.parent),
                        "driver": tree(Path(playwright.__file__).resolve().parent)}
        finally:
            browser.close()
    os_release = Path("/etc/os-release")
    require(os_release.is_file(), "missing OS identity")
    return {
        "python": digest(canonical([sys.version, digest(file_bytes(Path(sys.executable).resolve()))])),
        "packages": digest(canonical(packages)),
        "platform": digest(canonical([platform.platform(), platform.machine(),
                                      digest(file_bytes(os_release.resolve()))])),
        "chromium": digest(canonical(chromium)),
        "fonts": digest(canonical(font_hashes)),
        "launch": digest(canonical(launch)),
        # Hash process settings without recording their possibly sensitive values.
        "process": digest(canonical(dict(os.environ))),
    }


def git(root, *args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=root)


def clean_head(root):
    require(not git(root, "status", "--porcelain", "--untracked-files=all", "--ignored"),
            "dirty, ignored or untracked inputs")
    return git(root, "rev-parse", "HEAD").decode().strip()


def source_tree(root, commit):
    result = {}
    for row in git(root, "ls-tree", "-rz", commit).split(b"\0"):
        if not row:
            continue
        metadata, raw_name = row.split(b"\t", 1)
        mode, kind, oid = metadata.decode().split()
        name = raw_name.decode("utf-8")
        require(safe_name(name) and kind == "blob" and mode in ("100644", "100755"),
                "unsupported source entry")
        path = root / name
        require(path.resolve() == path.absolute() and not path.is_symlink(),
                "linked source path")
        raw = git(root, "cat-file", "blob", oid)
        require(file_bytes(path) == raw, "worktree differs from committed object")
        require(bool(path.stat().st_mode & stat.S_IXUSR) == (mode == "100755"),
                "worktree mode differs")
        result[name] = {"mode": mode, "sha256": digest(raw)}
    inventory(result, source=True)
    return result


def suites(root, commit):
    raw = git(root, "show", f"{commit}:{MANIFEST}")
    blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    require(blob == MANIFEST_BLOB, "browser manifest changed")
    values = json.loads(raw)
    require(type(values) is list and len(values) == 20, "incomplete browser inventory")
    require(all(type(v) is list and v and all(type(s) is str and s for s in v)
                for v in values), "invalid suite")
    require(len({tuple(v) for v in values}) == 20, "duplicate suite")
    return values


def capture(root, rendered):
    root, rendered = Path(root).absolute(), Path(rendered).absolute()
    require(root.resolve() == root and rendered.resolve() == rendered,
            "linked or ambiguous capture root")
    require(root != rendered and root not in rendered.parents and rendered not in root.parents,
            "rendered capture must be isolated")
    commit = clean_head(root)
    tree_oid = git(root, "rev-parse", f"{commit}^{{tree}}").decode().strip()
    source = source_tree(root, commit)
    output = tree(rendered)
    environment = measure_environment()
    commands = suites(root, commit)
    require(all(command[0] in source for command in commands), "missing suite source")
    require(clean_head(root) == commit and source_tree(root, commit) == source
            and tree(rendered) == output and measure_environment() == environment
            and clean_head(root) == commit, "inputs changed during capture")
    raw = canonical(dict(schema=2, commit=commit, tree=tree_oid, source=source,
                         rendered=output, environment=environment, manifest=MANIFEST_BLOB))
    validate_snapshot(raw)
    return raw


def validate_snapshot(raw):
    value = decode(raw)
    keys(value, {"schema", "commit", "tree", "source", "rendered", "environment", "manifest"})
    require(type(value["schema"]) is int and value["schema"] == 2, "unknown schema")
    require(hex_id(value["commit"], 40) and hex_id(value["tree"], 40)
            and value["manifest"] == MANIFEST_BLOB, "invalid provenance")
    inventory(value["source"], source=True)
    inventory(value["rendered"])
    keys(value["environment"], ENV_KEYS)
    require(all(hex_id(v, 64) for v in value["environment"].values()), "invalid environment")
    require(MANIFEST in value["source"] and value["source"][MANIFEST]["sha256"] == MANIFEST_SHA256,
            "missing or changed manifest")
    return value


def verify_receipt(raw, snapshot, commands, run, artifact, anchor):
    """Validate a successful whole-browser receipt against independent CI metadata.

    The anchor's receipt digest must be independently derived from the retrieved
    artifact and protected workflow identity, as in chapter_receipts.py.
    This offline verifier does not retrieve or authenticate GitHub itself.
    """
    try:
        captured = validate_snapshot(snapshot)
        receipt = decode(raw)
        keys(receipt, {"schema", "repository", "commit", "tree", "snapshot_sha256",
                       "run_id", "run_attempt", "results"})
        require(type(receipt["schema"]) is int and receipt["schema"] == 2, "unknown receipt schema")
        require(receipt["repository"] == REPOSITORY and receipt["commit"] == captured["commit"]
                and receipt["tree"] == captured["tree"]
                and receipt["snapshot_sha256"] == digest(snapshot), "receipt input mismatch")
        require(type(commands) is list and len(commands) == 20
                and len({tuple(c) for c in commands}) == 20, "invalid expected suites")
        require(type(receipt["results"]) is list and len(receipt["results"]) == 20,
                "missing results")
        for result, command in zip(receipt["results"], commands):
            keys(result, {"command", "returncode"})
            require(result["command"] == command and type(result["returncode"]) is int
                    and result["returncode"] == 0, "failed or unexpected browser invocation")
        for item in (receipt["run_id"], receipt["run_attempt"], artifact["id"]):
            require(type(item) is int and item > 0, "invalid hosted identity")
        require(anchor["protected_workflow_verified"] is True
                and anchor["repository"] == REPOSITORY and anchor["workflow"] == WORKFLOW
                and anchor["commit"] == captured["commit"] and anchor["tree"] == captured["tree"]
                and anchor["receipt_sha256"] == digest(raw)
                and anchor["run_id"] == receipt["run_id"] == run["id"]
                and anchor["run_attempt"] == receipt["run_attempt"] == run["run_attempt"]
                and run["repository"]["full_name"] == REPOSITORY
                and run["path"] == WORKFLOW and run["head_branch"] == "main"
                and run["event"] == "push" and run["status"] == "completed"
                and run["conclusion"] == "success" and run["head_sha"] == captured["commit"]
                and anchor["artifact_id"] == artifact["id"]
                and artifact["workflow_run"]["id"] == run["id"] and artifact["expired"] is False
                and hex_id(anchor["artifact_sha256"], 64)
                and artifact["digest"] == "sha256:" + anchor["artifact_sha256"],
                "untrusted hosted provenance")
        return True
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError):
        return False


def review(previous, current, receipt, run, artifact, anchor, root, rendered):
    """Whole-tree equivalence only; all gates remain comprehensive regardless."""
    result = dict(equivalent=False, authenticated_receipt=False, advisory_only=True,
                  publication_eligible=False, required_invocations=80, browser_required=20)
    try:
        a, b = validate_snapshot(previous), validate_snapshot(current)
        # Tie both snapshots to real Git objects and the pinned manifest.
        for value in (a, b):
            commit = value["commit"]
            require(git(root, "rev-parse", f"{commit}^{{tree}}").decode().strip() == value["tree"],
                    "unverified Git tree")
        git(root, "merge-base", "--is-ancestor", a["commit"], b["commit"])
        require(capture(root, rendered) == current, "unverified current capture")
        require(all(a[k] == b[k] for k in ("tree", "source", "rendered", "environment", "manifest")),
                "dependency inventory differs")
        commands = suites(root, a["commit"])
        result["authenticated_receipt"] = verify_receipt(receipt, previous, commands, run, artifact, anchor)
        result["equivalent"] = result["authenticated_receipt"]
    except Exception:  # Any capture/probe failure requires comprehensive validation.
        return result
    return result
