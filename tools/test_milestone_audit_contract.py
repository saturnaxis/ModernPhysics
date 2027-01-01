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


class AuthoritativeAudit(unittest.TestCase):
    """Exercise the real prospective workflow shell with fake external commands."""
    def body(self, name):
        import yaml
        root = Path(__file__).resolve().parents[1]
        workflow = yaml.safe_load((root / '.github/workflows' / name).read_text())
        return next(s['run'] for s in workflow['jobs']['build']['steps']
                    if s.get('name') == 'Audit dependencies before chapter milestone')

    def exercise(self, version, failure=0):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            if version is not None:
                (root / 'VERSION').write_text(version + '\n')
            log, output = root / 'calls', root / 'manim-audit.txt'
            stub = '''#!/bin/bash
printf '%s %s\n' "$(basename "$0")" "$*" >> "$AUDIT_LOG"
n=$(wc -l < "$AUDIT_LOG")
if [[ "$n" == "$FAIL_CALL" ]]; then exit 17; fi
'''
            for tool in ('python', 'sudo', 'pkg-config'):
                path = root / tool
                path.write_text(stub)
                path.chmod(0o755)
            script = self.body('pages.yml').replace('/tmp/manim-audit.txt', str(output))
            env = dict(os.environ, PATH=str(root)+os.pathsep+os.environ['PATH'],
                       AUDIT_LOG=str(log), FAIL_CALL=str(failure))
            result = subprocess.run(['bash', '-c', script], cwd=root, env=env,
                                    capture_output=True, text=True)
            calls = log.read_text().splitlines() if log.exists() else []
            if version is None:
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(calls, [])
                return
            if version != '1.4.00':
                self.assertEqual(result.returncode, 0)
                self.assertEqual(calls, [])
                return
            self.assertEqual(len(calls), 11)
            self.assertEqual([c for c in calls if 'pip_audit' in c],
                ['python -m pip_audit --strict',
                 'python -m pip_audit --strict -r requirements-figures.txt',
                 'python -m pip_audit --strict -r '+str(output)])
            self.assertLess(calls.index('sudo apt-get install -y pkg-config libcairo2-dev libpango1.0-dev'),
                            calls.index('python -m pip_audit --strict -r '+str(output)))
            self.assertEqual(output.read_text(),
                             f'-r {root}/Manim/requirements.txt\n-c {root}/constraints-security.txt\n')
            for name in ('installed.log','figures.log','manim.log','scanner-install.log','setuptools.log'):
                self.assertTrue((root/'_build/security-audit'/name).is_file(), name)
            self.assertEqual(result.returncode, 1 if failure else 0, result.stderr)

    def test_exact_authoritative_scripts(self):
        pr = self.body('comprehensive-pr.yml')
        prefix, end, default = pr.partition("\nfi\n")
        self.assertTrue(end)
        release, boundary, strict = self.body('pages.yml').partition("\nfi\n")
        self.assertTrue(boundary)
        self.assertEqual(strict, default)
        self.assertIn('release_audit.py" --tagged || failed=1', release)
        self.assertTrue(release.endswith('exit "$failed"'))
        self.assertIn("refs/pull/21/merge", prefix)
        self.assertIn("python tools/milestone_security_exception.py --pr21 || failed=1", prefix)
        self.assertTrue(prefix.endswith('exit "$failed"'))
        self.assertIn('printf -- "-r %s/Manim/requirements.txt\\n-c %s/constraints-security.txt\\n" "$PWD" "$PWD" > /tmp/manim-audit.txt',
                      self.body('pages.yml'))
        self.exercise('1.4.00')

    def test_every_failure_retains_all_audits_and_blocks(self):
        for failure in range(1, 12):
            with self.subTest(failure=failure):
                self.exercise('1.4.00', failure)

    def test_subrelease_and_missing_version(self):
        self.exercise('1.3.11.02.05')
        self.exercise(None)

    def test_build_isolation_and_authenticated_order(self):
        import yaml
        root = Path(__file__).resolve().parents[1]
        for name in ('pages.yml', 'comprehensive-pr.yml'):
            with self.subTest(workflow=name):
                workflow = yaml.safe_load((root/'.github/workflows'/name).read_text())
                job = workflow['jobs']['build']
                self.assertEqual(set(workflow['jobs']), {'build'})
                steps = job['steps']
                names = [s.get('name') for s in steps]
                audit = names.index('Audit dependencies before chapter milestone')
                build = names.index('Build book')
                self.assertLess(names.index('Install pinned browser tooling'), audit)
                self.assertLess(audit, names.index('Validate active sources'))
                self.assertLess(audit, build)
                self.assertIn('python tools/build_book_isolated.py', steps[build]['run'])
                self.assertNotIn('jupyter-book build', steps[build]['run'])
                self.assertIn('set -euo pipefail', steps[build]['run'])
                self.assertNotIn('if', steps[audit])
                self.assertFalse(steps[audit].get('continue-on-error', False))
                retain = steps[names.index('Retain diagnostic reports')]
                self.assertEqual(retain['if'], 'always()')
                for path in ('_build/protected-asset-isolation.json','_build/security-audit/'):
                    self.assertIn(path, retain['with']['path'].splitlines())
                if name == 'pages.yml':
                    self.assertLess(names.index('Validate interactive controls and rendered tabs'),
                                    names.index('Package verified milestone candidate'))
                    self.assertEqual(steps[names.index('Package verified milestone candidate')]['if'],
                                     "github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main'")

if __name__ == "__main__":
    unittest.main()
