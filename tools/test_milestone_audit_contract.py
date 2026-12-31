"""Offline milestone audit contract; never installs packages or deploys."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

# Exact shell body from authoritative main ddbeb4d4cfd94ef96cde8ef64a16009278c571a6.
AUDIT = "set -euo pipefail\nif [[ ! \"$(cat VERSION)\" =~ ^1\\.([3-9]|1[0-2])\\.00$ ]]; then exit 0; fi\npython -m pip install pip-audit\npython -m pip_audit --strict\npython -m pip_audit --strict -r requirements-figures.txt\nprintf -- \"-r %s/Manim/requirements.txt\\n-c %s/constraints-security.txt\\n\" \"$PWD\" \"$PWD\" > /tmp/manim-audit.txt\npython -m pip_audit --strict -r /tmp/manim-audit.txt\n"

class MilestoneAudit(unittest.TestCase):
    def exercise(self, version, failure=0):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "VERSION").write_text(version + "\n")
            log = root / "calls"
            output = root / "manim-audit.txt"
            # Redirect only the fixed output path to isolate concurrent tests.
            script = AUDIT.replace("/tmp/manim-audit.txt", str(output))
            stub = root / "python"
            stub.write_text("""#!/bin/bash
printf '%s\\n' "$*" >> "$AUDIT_LOG"
n=$(wc -l < "$AUDIT_LOG")
if [[ "$n" == "$FAIL_CALL" ]]; then exit 17; fi
""")
            stub.chmod(0o755)
            env = dict(os.environ, PATH=str(root)+os.pathsep+os.environ["PATH"],
                       AUDIT_LOG=str(log), FAIL_CALL=str(failure))
            result = subprocess.run(["bash", "-c", script], cwd=root, env=env,
                                    capture_output=True, text=True)
            calls = log.read_text().splitlines() if log.exists() else []
            expected = ["-m pip install pip-audit", "-m pip_audit --strict",
                        "-m pip_audit --strict -r requirements-figures.txt",
                        "-m pip_audit --strict -r "+str(output)]
            if version != "1.4.00":
                self.assertEqual(result.returncode, 0)
                self.assertEqual(calls, [])
                self.assertFalse(output.exists())
            else:
                self.assertEqual(calls, expected[:failure] if failure else expected)
                self.assertEqual(result.returncode, 17 if failure else 0, result.stderr)
                if not failure or failure == 4:
                    self.assertEqual(output.read_text(),
                        f"-r {root}/Manim/requirements.txt\n-c {root}/constraints-security.txt\n")
                else:
                    self.assertFalse(output.exists())

    def test_milestone(self):
        self.exercise("1.4.00")

    def test_subrelease(self):
        self.exercise("1.3.09.02")

    def test_fail_closed(self):
        for failure in range(1, 5):
            with self.subTest(failure=failure):
                self.exercise("1.4.00", failure)

if __name__ == "__main__":
    unittest.main()
