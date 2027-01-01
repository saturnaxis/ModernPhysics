import copy
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import browser_evidence_hardened as e


class HardenedEvidence(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "source"
        self.out = Path(temp.name) / "rendered"
        self.root.mkdir()
        self.out.mkdir()
        e.git(self.root, "init", "-q")
        e.git(self.root, "config", "user.email", "fixture@example.invalid")
        e.git(self.root, "config", "user.name", "Fixture")
        manifest = self.root / e.MANIFEST
        manifest.parent.mkdir()
        shutil.copyfile(Path(__file__).with_name("browser_suites.json"), manifest)
        self.commands = json.loads(manifest.read_bytes())
        for command in self.commands:
            (self.root / command[0]).write_text("pass\n")
        self.commit()
        (self.out / "index.html").write_text("rendered")
        self.env = dict.fromkeys(e.ENV_KEYS, "a" * 64)
        probe = patch.object(e, "measure_environment", side_effect=lambda: dict(self.env))
        self.probe = probe.start()
        self.addCleanup(probe.stop)
        self.old = self.capture()
        old = e.validate_snapshot(self.old)
        self.record = dict(schema=2, repository=e.REPOSITORY, commit=old["commit"],
                           tree=old["tree"], snapshot_sha256=e.digest(self.old),
                           run_id=1, run_attempt=2,
                           results=[dict(command=c, returncode=0) for c in self.commands])
        self.run_info = dict(repository={"full_name": e.REPOSITORY}, path=e.WORKFLOW,
                             head_branch="main", event="push", status="completed",
                             conclusion="success", head_sha=old["commit"], id=1, run_attempt=2)
        self.artifact = dict(id=3, workflow_run={"id": 1}, expired=False, digest="sha256:" + "b"*64)
        self.anchor = dict(repository=e.REPOSITORY, workflow=e.WORKFLOW, protected_workflow_verified=True,
                           commit=old["commit"], tree=old["tree"], run_id=1, run_attempt=2,
                           artifact_id=3, artifact_sha256="b"*64,
                           receipt_sha256=e.digest(e.canonical(self.record)))

    def commit(self):
        e.git(self.root, "add", ".")
        e.git(self.root, "commit", "-qm", "fixture")

    def capture(self):
        return e.capture(self.root, self.out)

    def review(self, current=None):
        return e.review(self.old, current if current is not None else self.capture(),
                        e.canonical(self.record), self.run_info, self.artifact, self.anchor,
                        self.root, self.out)

    def reject(self, current=None):
        result = self.review(current)
        self.assertFalse(result["equivalent"])
        self.assertFalse(result["publication_eligible"])
        self.assertEqual((result["required_invocations"], result["browser_required"]), (80, 20))

    def reanchor(self):
        self.anchor["receipt_sha256"] = e.digest(e.canonical(self.record))

    def test_authenticated_exact(self):
        result = self.review()
        self.assertTrue(result["equivalent"])
        self.assertTrue(result["authenticated_receipt"])
        self.assertFalse(result["publication_eligible"])

    def test_empty_commit_equivalence(self):
        e.git(self.root, "commit", "--allow-empty", "-qm", "metadata")
        self.assertNotEqual(self.old, self.capture())
        self.assertTrue(self.review()["equivalent"])

    def test_unrelated_equal_tree(self):
        e.git(self.root, "checkout", "--orphan", "unrelated")
        e.git(self.root, "add", ".")
        e.git(self.root, "commit", "-qm", "unrelated root")
        self.assertNotEqual(e.validate_snapshot(self.old)["commit"], e.clean_head(self.root))
        self.reject()

    def test_assume_unchanged_source(self):
        name = self.commands[0][0]
        e.git(self.root, "update-index", "--assume-unchanged", name)
        (self.root / name).write_text("hidden dirty input")
        self.reject(self.old)

    def test_changed_tracked_bytes(self):
        (self.root / self.commands[0][0]).write_text("changed")
        self.commit()
        self.reject()

    def test_changed_rendered(self):
        (self.out / "index.html").write_text("changed")
        self.reject()

    def test_changed_environment(self):
        self.env["fonts"] = "f"*64
        self.reject()

    def test_mutation_during_capture(self):
        def mutate():
            (self.out / "index.html").write_text("changed")
            return self.env
        self.probe.side_effect = mutate
        with self.assertRaises(ValueError):
            self.capture()

    def test_dirty_ignored_and_untracked(self):
        for name in ("extra", self.commands[0][0]):
            path = self.root / name
            previous = path.read_bytes() if path.exists() else None
            path.write_text("dirty")
            self.reject(self.old)
            if previous is None:
                path.unlink()
            else:
                path.write_bytes(previous)
        (self.root / ".gitignore").write_text("ignored\n")
        self.commit()
        (self.root / "ignored").touch()
        self.reject(self.old)

    def test_symlink(self):
        (self.out / "link").symlink_to(self.out / "index.html")
        self.reject(self.old)

    def test_manifest_change(self):
        (self.root / e.MANIFEST).write_text("[]")
        self.commit()
        self.reject(self.old)

    def test_receipt_tampering(self):
        self.record["results"][0]["returncode"] = 1
        self.reject()
        self.reanchor()
        self.reject()

    def test_missing_or_duplicate_receipt_results(self):
        original = copy.deepcopy(self.record)
        for results in (original["results"][:-1], [original["results"][0]]*20):
            self.record = dict(original, results=results)
            self.reanchor()
            self.reject()

    def test_bad_returncode_type(self):
        self.record["results"][0]["returncode"] = False
        self.reanchor()
        self.reject()

    def test_untrusted_provenance(self):
        for field, value in (("protected_workflow_verified", False), ("artifact_sha256", "c"*64),
                             ("run_attempt", 1)):
            old = self.anchor[field]
            self.anchor[field] = value
            self.reject()
            self.anchor[field] = old
        self.run_info["path"] = ".github/workflows/focused-development.yml"
        self.reject()

    def test_expired_artifact(self):
        self.artifact["expired"] = True
        self.reject()

    def test_strict_snapshot_schema(self):
        value = e.validate_snapshot(self.old)
        for bad in (dict(value, extra=1), dict(value, schema=True), dict(value, source={}),
                    dict(value, commit="f"*40), dict(value, environment={"fake": "a"*64})):
            self.reject(e.canonical(bad))
        self.reject(self.old+b" ")
        self.reject(b'{"schema":2,"schema":2}')

    def test_unavailable_probe(self):
        self.probe.side_effect = RuntimeError("browser unavailable")
        self.reject(self.old)


if __name__ == "__main__":
    unittest.main()
