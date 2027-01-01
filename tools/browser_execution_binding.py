"""Standalone, nondeploying browser execution evidence; no skip authority.

Requires Linux bubblewrap and network namespace isolation. No unsealed fallback.
Hosted metadata and digest anchors must be obtained independently of the ZIP.
"""
import argparse
import io
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile

import browser_evidence_hardened as h
from chapter_certification import canonical, digest

RUNTIME = ("/usr", "/bin", "/lib", "/lib64", "/etc", "/opt")
POLICY = "bwrap-readonly-network-isolated-v1"
MAX_LOG = 8 * 1024 * 1024
MAX_ARCHIVE = 200 * 1024 * 1024


def expected_commands(manifest):
    h.require(type(manifest) is bytes and digest(manifest) == h.MANIFEST_SHA256,
              "unpinned browser manifest")
    commands = json.loads(manifest)
    h.require(len(commands) == 20 and len({tuple(c) for c in commands}) == 20,
              "invalid command inventory")
    return commands


def copy_inputs(root, rendered, target, snapshot):
    """Copy only pinned bytes; verify against the captured inventories."""
    record = h.validate_snapshot(snapshot)
    target.mkdir(mode=0o700)
    for name, item in record["source"].items():
        h.require(name != "_build" and not name.startswith("_build/"),
                  "source/rendered collision")
        raw = h.file_bytes(root / name)
        h.require(digest(raw) == item["sha256"], "source changed during staging")
        dest = target / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
        dest.chmod(0o555 if item["mode"] == "100755" else 0o444)
    for name, checksum in record["rendered"].items():
        raw = h.file_bytes(rendered / name)
        h.require(digest(raw) == checksum, "rendered changed during staging")
        dest = target / "_build/html" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
        dest.chmod(0o444)
    verify_inputs(target, snapshot)


def verify_inputs(target, snapshot):
    record = h.validate_snapshot(snapshot)
    expected = {name: item["sha256"] for name, item in record["source"].items()}
    expected.update({"_build/html/" + name: checksum
                     for name, checksum in record["rendered"].items()})
    h.require(h.tree(target) == expected, "staged input inventory changed")
    for name in expected:
        mode = stat.S_IMODE((target / name).stat().st_mode)
        executable = record["source"].get(name, {}).get("mode") == "100755"
        h.require(mode == (0o555 if executable else 0o444), "staged mode changed")


def sandbox_command(target, scratch, browser_cache, command):
    """Only runtime roots, sealed inputs, and per-invocation scratch are visible."""
    launcher = shutil.which("bwrap")
    h.require(launcher is not None and sys.platform == "linux", "bubblewrap unavailable")
    python = Path(sys.executable).resolve()
    h.require(any(python.is_relative_to(p) for p in map(Path, RUNTIME)),
              "Python outside supported runtime roots")
    args = [launcher, "--die-with-parent", "--unshare-pid", "--unshare-net",
            "--unshare-ipc", "--unshare-uts", "--cap-drop", "ALL", "--clearenv"]
    for path in RUNTIME:
        if Path(path).exists():
            args += ["--ro-bind", path, path]
    args += ["--dev", "/dev", "--proc", "/proc",
             "--ro-bind", str(browser_cache), "/browser-cache",
             "--ro-bind", str(target), "/work",
             "--bind", str(scratch), "/scratch",
             "--tmpfs", "/tmp", "--chdir", "/work"]
    for key, value in {"PATH": "/usr/bin:/bin", "HOME": "/scratch",
                       "TMPDIR": "/scratch", "TEMP": "/scratch", "TMP": "/scratch",
                       "XDG_CACHE_HOME": "/scratch/cache", "XDG_CONFIG_HOME": "/scratch/config",
                       "MPLCONFIGDIR": "/scratch/mpl", "MP_BROWSER_DIAGNOSTICS": "/scratch/diagnostics",
                       "PLAYWRIGHT_BROWSERS_PATH": "/browser-cache",
                       "LC_ALL": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1"}.items():
        args += ["--setenv", key, value]
    return args + ["--", str(python), "-B", *command]


def invoke(target, scratch, cache, command, timeout):
    """Actual subprocess exit status; failure/timeout never becomes success."""
    scratch.mkdir(mode=0o700)
    argv = sandbox_command(target, scratch, cache, command)
    with tempfile.TemporaryFile() as log:
        process = subprocess.run(argv, stdout=log, stderr=subprocess.STDOUT,
                                 stdin=subprocess.DEVNULL, timeout=timeout, check=False)
        h.require(log.tell() <= MAX_LOG, "execution log too large")
        log.seek(0)
        return process.returncode, log.read()


def runtime_identity(target, scratch, cache):
    program = ("import sys,json; sys.path.insert(0,'/work/tools'); "
               "import browser_evidence_hardened as h; "
               "print(json.dumps(h.measure_environment(),sort_keys=True))")
    code, log = invoke(target, scratch, cache, ["-c", program], 180)
    h.require(code == 0, "sealed runtime probe failed")
    value = json.loads(log)
    h.keys(value, h.ENV_KEYS)
    h.require(all(h.hex_id(v, 64) for v in value.values()), "invalid sealed runtime identity")
    return value


def browser_cache():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        binary = Path(p.chromium.executable_path)
        h.require(binary.is_file(), "Chromium unavailable")
        return binary.resolve().parent.parent.parent


def execute(root, rendered, run_id, run_attempt):
    """Return a ZIP only after all 20 actual invocations pass in sealed inputs."""
    h.require(all(type(v) is int and v > 0 for v in (run_id, run_attempt)),
              "invalid execution identity")
    root, rendered = Path(root).absolute(), Path(rendered).absolute()
    h.require(root.resolve() == root and rendered.resolve() == rendered, "linked input roots")
    for path in (root, rendered):
        h.require(not any(path.is_relative_to(base) for base in map(Path, RUNTIME)),
                  "input overlaps runtime mount")
    snapshot = h.capture(root, rendered)
    info = h.validate_snapshot(snapshot)
    manifest = h.file_bytes(root / h.MANIFEST)
    commands = expected_commands(manifest)
    cache = browser_cache()
    h.require(not any(p == cache or p.is_relative_to(cache) or cache.is_relative_to(p)
                      for p in (root, rendered)), "input overlaps browser cache")
    with tempfile.TemporaryDirectory(prefix="mp-sealed-") as temp:
        base = Path(temp)
        target = base / "inputs"
        copy_inputs(root, rendered, target, snapshot)
        before = runtime_identity(target, base / "probe-before", cache)
        results, logs = [], {}
        for index, command in enumerate(commands, 1):
            verify_inputs(target, snapshot)
            # Use established comprehensive timeout budgets.
            code, log = invoke(target, base / f"suite-{index:02}", cache, command,
                               600 if index == 1 else 180)
            verify_inputs(target, snapshot)
            h.require(type(code) is int and code == 0, f"browser invocation {index} failed")
            name = f"logs/{index:02}.log"
            logs[name] = log
            results.append(dict(command=command, returncode=code, log_sha256=digest(log)))
        after = runtime_identity(target, base / "probe-after", cache)
        verify_inputs(target, snapshot)
        h.require(before == after, "sealed runtime changed")
        h.require(h.capture(root, rendered) == snapshot, "original input changed")
        receipt = canonical(dict(schema=3, repository=h.REPOSITORY, commit=info["commit"],
                                 tree=info["tree"], snapshot_sha256=digest(snapshot),
                                 run_id=run_id, run_attempt=run_attempt, policy=POLICY,
                                 runtime=before, results=results))
        return pack({"snapshot.json": snapshot, "manifest.json": manifest,
                     "receipt.json": receipt, **logs})


def pack(files):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_STORED) as archive:
        for name, data in sorted(files.items()):
            archive.writestr(name, data)
    raw = output.getvalue()
    h.require(len(raw) <= MAX_ARCHIVE, "artifact too large")
    return raw


def verify_artifact(raw, expected_snapshot, run, artifact, anchor):
    """Verify actual ZIP bytes against independent hosted metadata and anchor.

    The anchor must be obtained through protected, authenticated CI, not from
    this ZIP. Successful verification is diagnostic; never a publication gate.
    """
    result = dict(verified=False, advisory_only=True, publication_eligible=False,
                  required_invocations=80, browser_required=20)
    try:
        h.require(type(raw) is bytes and len(raw) <= MAX_ARCHIVE, "invalid artifact")
        checksum = digest(raw)
        h.require(artifact["digest"] == "sha256:" + checksum
                  and anchor["artifact_sha256"] == checksum, "artifact digest mismatch")
        names = {"snapshot.json", "receipt.json", "manifest.json"} | {
            f"logs/{i:02}.log" for i in range(1, 21)}
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            members = z.infolist()
            h.require(len(members) == len(names) and {m.filename for m in members} == names,
                      "unexpected, duplicate or missing artifact members")
            h.require(sum(m.file_size for m in members) <= MAX_ARCHIVE, "expanded artifact too large")
            for m in members:
                h.require(not stat.S_ISLNK(m.external_attr >> 16) and not m.is_dir()
                          and not m.flag_bits & 1, "unsupported artifact member")
                if m.filename.startswith("logs/"):
                    h.require(m.file_size <= MAX_LOG, "oversized log")
            files = {m.filename: z.read(m) for m in members}
        snapshot = files["snapshot.json"]
        info = h.validate_snapshot(snapshot)
        h.require(snapshot == expected_snapshot, "unexpected snapshot")
        commands = expected_commands(files["manifest.json"])
        receipt_raw = files["receipt.json"]
        receipt = h.decode(receipt_raw)
        h.keys(receipt, {"schema", "repository", "commit", "tree", "snapshot_sha256",
                         "run_id", "run_attempt", "policy", "runtime", "results"})
        h.require(type(receipt["schema"]) is int and receipt["schema"] == 3
                  and receipt["repository"] == h.REPOSITORY and receipt["commit"] == info["commit"]
                  and receipt["tree"] == info["tree"] and receipt["snapshot_sha256"] == digest(snapshot)
                  and receipt["policy"] == POLICY, "invalid execution receipt")
        h.keys(receipt["runtime"], h.ENV_KEYS)
        h.require(all(h.hex_id(v, 64) for v in receipt["runtime"].values()), "invalid runtime")
        h.require(type(receipt["results"]) is list and len(receipt["results"]) == 20, "incomplete results")
        for i, (record, command) in enumerate(zip(receipt["results"], commands), 1):
            h.keys(record, {"command", "returncode", "log_sha256"})
            h.require(record["command"] == command and type(record["returncode"]) is int
                      and record["returncode"] == 0
                      and record["log_sha256"] == digest(files[f"logs/{i:02}.log"]),
                      "invalid execution result")
        h.require(all(type(v) is int and v > 0 for v in (receipt["run_id"],
                  receipt["run_attempt"], artifact["id"], run["id"], run["run_attempt"],
                  anchor["run_id"], anchor["run_attempt"], anchor["artifact_id"])), "invalid hosted IDs")
        h.require(anchor["protected_workflow_verified"] is True
                  and anchor["repository"] == h.REPOSITORY and anchor["workflow"] == h.WORKFLOW
                  and anchor["commit"] == info["commit"] and anchor["tree"] == info["tree"]
                  and anchor["receipt_sha256"] == digest(receipt_raw)
                  and anchor["run_id"] == receipt["run_id"] == run["id"]
                  and anchor["run_attempt"] == receipt["run_attempt"] == run["run_attempt"]
                  and run["repository"]["full_name"] == h.REPOSITORY and run["path"] == h.WORKFLOW
                  and run["head_branch"] == "main" and run["event"] == "push"
                  and run["status"] == "completed" and run["conclusion"] == "success"
                  and run["head_sha"] == info["commit"] and artifact["expired"] is False
                  and anchor["artifact_id"] == artifact["id"]
                  and artifact["workflow_run"]["id"] == run["id"], "untrusted hosted provenance")
        result["verified"] = True
    except Exception:  # Fail closed for malformed receipts, unavailable evidence, or ZIP errors.
        pass
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("rendered", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--run-id", type=int, required=True)
    parser.add_argument("--run-attempt", type=int, required=True)
    args = parser.parse_args()
    h.require(not any(args.output.resolve().is_relative_to(p.resolve())
                      for p in (args.root, args.rendered)), "output overlaps inputs")
    raw = execute(args.root, args.rendered, args.run_id, args.run_attempt)
    with args.output.open("xb") as handle:
        handle.write(raw)
    print("Nondeploying browser execution artifact:", digest(raw))


if __name__ == "__main__":
    main()
