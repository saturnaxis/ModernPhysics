import copy
import io
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import warnings
import zipfile

import browser_execution_binding as e
import browser_evidence_hardened as h


class ExecutionBinding(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.root = self.base / "source"
        self.rendered = self.base / "rendered"
        self.root.mkdir()
        self.rendered.mkdir()
        (self.root / "tools").mkdir()
        shutil.copyfile(Path(__file__).with_name("browser_suites.json"), self.root / h.MANIFEST)
        self.manifest = (self.root / h.MANIFEST).read_bytes()
        self.commands = e.expected_commands(self.manifest)
        for command in self.commands:
            (self.root / command[0]).write_text("print('fixture')\n")
        (self.rendered / "index.html").write_text("fixture")
        h.git(self.root, "init", "-q")
        h.git(self.root, "config", "user.email", "fixture@example.invalid")
        h.git(self.root, "config", "user.name", "Fixture")
        h.git(self.root, "add", ".")
        h.git(self.root, "commit", "-qm", "fixture")
        self.runtime = dict.fromkeys(h.ENV_KEYS, "a"*64)
        probe = patch.object(h, "measure_environment", return_value=self.runtime)
        probe.start()
        self.addCleanup(probe.stop)
        self.snapshot = h.capture(self.root, self.rendered)
        self.info = h.validate_snapshot(self.snapshot)
        self.receipt = dict(schema=3, repository=h.REPOSITORY, commit=self.info["commit"],
                            tree=self.info["tree"], snapshot_sha256=h.digest(self.snapshot),
                            run_id=1, run_attempt=2, policy=e.POLICY, runtime=self.runtime,
                            results=[dict(command=c, returncode=0, log_sha256=h.digest(b"log"))
                                     for c in self.commands])
        self.files = {"snapshot.json": self.snapshot, "manifest.json": self.manifest,
                      **{f"logs/{i:02}.log": b"log" for i in range(1, 21)}}
        self.run_info = dict(repository={"full_name": h.REPOSITORY}, path=h.WORKFLOW,
                             head_branch="main", event="push", status="completed",
                             conclusion="success", head_sha=self.info["commit"], id=1, run_attempt=2)
        self.artifact = dict(id=3, workflow_run={"id": 1}, expired=False)
        self.anchor = dict(repository=h.REPOSITORY, workflow=h.WORKFLOW, protected_workflow_verified=True,
                           commit=self.info["commit"], tree=self.info["tree"], run_id=1, run_attempt=2,
                           artifact_id=3)

    def archive(self):
        self.files["receipt.json"] = h.canonical(self.receipt)
        return e.pack(self.files)

    def check(self, raw=None, reanchor=True):
        raw = self.archive() if raw is None else raw
        if reanchor:
            self.anchor["artifact_sha256"] = h.digest(raw)
            self.anchor["receipt_sha256"] = h.digest(h.canonical(self.receipt))
            self.artifact["digest"] = "sha256:" + h.digest(raw)
        result = e.verify_artifact(raw, self.snapshot, self.run_info, self.artifact, self.anchor)
        self.assertFalse(result["publication_eligible"])
        self.assertEqual((result["required_invocations"], result["browser_required"]), (80, 20))
        return result["verified"]

    def test_verified_artifact(self):
        self.assertTrue(self.check())

    def test_wrong_archive_digest(self):
        raw = self.archive()
        self.assertTrue(self.check(raw))
        self.assertFalse(self.check(raw + b"x", reanchor=False))

    def test_log_tamper_even_when_reanchored(self):
        self.files["logs/01.log"] = b"changed"
        self.assertFalse(self.check())

    def test_missing_log(self):
        del self.files["logs/20.log"]
        self.assertFalse(self.check())

    def test_unexpected_member(self):
        self.files["../outside"] = b"bad"
        self.assertFalse(self.check())

    def test_duplicate_member(self):
        raw = io.BytesIO(self.archive())
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            with zipfile.ZipFile(raw, "a") as z:
                z.writestr("logs/01.log", b"log")
        self.assertFalse(self.check(raw.getvalue()))

    def test_bad_manifest(self):
        self.files["manifest.json"] = b"[]"
        self.assertFalse(self.check())

    def test_snapshot_mismatch(self):
        self.files["snapshot.json"] = b"{}"
        self.assertFalse(self.check())

    def test_failed_or_bool_result(self):
        for code in (1, False):
            self.receipt["results"][0]["returncode"] = code
            self.assertFalse(self.check())

    def test_reordered_commands(self):
        self.receipt["results"].reverse()
        self.assertFalse(self.check())

    def test_unsealed_policy(self):
        self.receipt["policy"] = "unsealed"
        self.assertFalse(self.check())

    def test_untrusted_metadata(self):
        self.anchor["protected_workflow_verified"] = False
        self.assertFalse(self.check())

    def test_expired_artifact(self):
        self.artifact["expired"] = True
        self.assertFalse(self.check())

    def test_wrong_attempt(self):
        self.run_info["run_attempt"] = 3
        self.assertFalse(self.check())

    def test_staging_and_mutation(self):
        target = self.base / "staged"
        e.copy_inputs(self.root, self.rendered, target, self.snapshot)
        e.verify_inputs(target, self.snapshot)
        path = target / "_build/html/index.html"
        path.chmod(0o644)
        path.write_text("modified")
        with self.assertRaises(ValueError):
            e.verify_inputs(target, self.snapshot)

    def test_staging_rejects_original_mutation(self):
        (self.rendered / "index.html").write_text("modified")
        with self.assertRaises(ValueError):
            e.copy_inputs(self.root, self.rendered, self.base / "staged", self.snapshot)

    def test_execution_aggregates_actual_result_interface(self):
        with patch.object(e, "browser_cache", return_value=self.base / "cache"), \
             patch.object(e, "runtime_identity", return_value=self.runtime), \
             patch.object(e, "invoke", return_value=(0, b"log")) as invoked:
            raw = e.execute(self.root, self.rendered, 1, 2)
        self.assertEqual([call.args[3] for call in invoked.call_args_list], self.commands)
        self.assertEqual([call.args[4] for call in invoked.call_args_list], [600]+[180]*19)
        self.assertTrue(self.check(raw))

    def test_execution_stops_on_failure(self):
        with patch.object(e, "browser_cache", return_value=self.base / "cache"), \
             patch.object(e, "runtime_identity", return_value=self.runtime), \
             patch.object(e, "invoke", side_effect=[(0,b"log"), (1,b"failure")]) as invoked:
            with self.assertRaises(ValueError):
                e.execute(self.root, self.rendered, 1, 2)
        self.assertEqual(invoked.call_count, 2)

    def test_execution_rejects_runtime_change(self):
        changed = dict(self.runtime, fonts="b"*64)
        with patch.object(e, "browser_cache", return_value=self.base / "cache"), \
             patch.object(e, "runtime_identity", side_effect=[self.runtime, changed]), \
             patch.object(e, "invoke", return_value=(0, b"log")):
            with self.assertRaises(ValueError):
                e.execute(self.root, self.rendered, 1, 2)

    def test_seal_mandatory_in_command(self):
        with patch.object(e.shutil, "which", return_value="/usr/bin/bwrap"):
            command = e.sandbox_command(self.base/"inputs", self.base/"scratch",
                                        self.base/"cache", self.commands[0])
        self.assertIn("--unshare-net", command)
        self.assertIn("--clearenv", command)
        i = command.index("/work")
        self.assertEqual(command[i-2], "--ro-bind")
        self.assertEqual(command[-len(self.commands[0]):], self.commands[0])

    def test_no_sandbox_fallback(self):
        with patch.object(e.shutil, "which", return_value=None):
            with self.assertRaises(ValueError):
                e.sandbox_command(self.base, self.base, self.base, self.commands[0])

    def test_real_exit_status_and_timeout(self):
        # Exercise the subprocess adapter independently of the kernel sandbox.
        with patch.object(e, "sandbox_command", return_value=["/bin/sh","-c","printf failure; exit 7"]):
            code, log = e.invoke(self.root, self.base/"child", self.base, [], 5)
        self.assertEqual((code, log), (7, b"failure"))
        with patch.object(e, "sandbox_command", return_value=["/bin/sleep","2"]):
            with self.assertRaises(subprocess.TimeoutExpired):
                e.invoke(self.root, self.base/"timeout", self.base, [], 0.05)

    def test_real_sandbox_probe(self):
        if not shutil.which("bwrap"):
            self.skipTest("bubblewrap unavailable")
        target = self.base/"staged"
        e.copy_inputs(self.root, self.rendered, target, self.snapshot)
        cache = self.base/"cache"
        cache.mkdir()
        # If kernel policy prevents the required namespace, actual invocation
        # fails; the runtime probe must reject rather than use a plain process.
        with self.assertRaises(ValueError):
            e.runtime_identity(target, self.base/"probe", cache)

    def test_real_readonly_mount(self):
        # Independent kernel test: no network namespace needed for this mount-only probe.
        # The production command still requires network isolation.
        bwrap = shutil.which("bwrap")
        if not bwrap:
            self.skipTest("bubblewrap unavailable")
        target = self.base/"staged"
        e.copy_inputs(self.root, self.rendered, target, self.snapshot)
        cmd = [bwrap, "--ro-bind", "/", "/", "--ro-bind", str(target), "/tmp",
               "--", "/bin/sh", "-c", "cat /tmp/_build/html/index.html && echo x >> /tmp/_build/html/index.html"]
        process = subprocess.run(cmd, capture_output=True, timeout=10)
        if b"fixture" not in process.stdout:
            self.skipTest("kernel does not support read-only namespace probe")
        self.assertNotEqual(process.returncode, 0)
        e.verify_inputs(target, self.snapshot)


if __name__ == "__main__":
    unittest.main()
