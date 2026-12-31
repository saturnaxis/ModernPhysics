"""Execute the real credential wrapper with synthetic local Git configuration."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / "tools/retention_git_transport.sh"
KEY = "http.https://github.com/.extraheader"

class CredentialTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.checkout = self.root / "checkout"
        self.bare = self.root / "journal.git"
        subprocess.run(["git", "init", str(self.checkout)], check=True, capture_output=True)
        subprocess.run(["git", "init", "--bare", str(self.bare)], check=True, capture_output=True)
        self.env = {k:v for k,v in os.environ.items() if not k.startswith("GIT_CONFIG_")}
        self.marker = self.root / "executed"

    def invoke(self, *args):
        return subprocess.run(["bash", str(HELPER), *args], cwd=self.checkout,
                              env=self.env, capture_output=True, text=True)

    def configure(self, value):
        subprocess.run(["git", "-C", str(self.checkout), "config", "--local", KEY, value], check=True)

    def test_real_git_isolated_transport(self):
        self.configure("AUTHORIZATION: basic synthetic-fixture")
        result = self.invoke("git", "--git-dir", str(self.bare), "config", "--get", KEY)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "AUTHORIZATION: basic synthetic-fixture")

    def test_missing_and_blank_fail_closed(self):
        for value in (None, "", "   "):
            if value is not None:
                self.configure(value)
            result = self.invoke("touch", str(self.marker))
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Missing checkout authentication", result.stderr)
            self.assertFalse(self.marker.exists())

    def test_inherited_config_fails_closed(self):
        self.configure("AUTHORIZATION: basic synthetic-fixture")
        self.env["GIT_CONFIG_COUNT"] = "1"
        result = self.invoke("touch", str(self.marker))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unexpected inherited Git configuration", result.stderr)
        self.assertFalse(self.marker.exists())

    def test_workflow_scope_and_order(self):
        w = (ROOT / "Design/archive/trusted-retention-rehearsal.yml").read_text()
        self.assertFalse((ROOT / ".github/workflows/trusted-retention-rehearsal.yml").exists())
        self.assertNotIn("GIT_CONFIG_COUNT", w)
        self.assertEqual(w.count("bash tools/retention_git_transport.sh"), 1)
        self.assertLess(w.index("name: rehearsal-custody-"), w.index("bash tools/retention_git_transport.sh"))
        self.assertIn('python tools/live_retention_rehearsal.py retain ', w)
        self.assertIn("environment: preview-retention-rehearsal", w)
        self.assertNotIn("deploy-pages", w)

if __name__ == "__main__":
    unittest.main(verbosity=2)
