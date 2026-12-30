"""Regression tests for protected asset build isolation and failure propagation."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import build_book_isolated as isolation
from validated_artifact import digest, require_clean


class IsolationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.top = Path(tmp.name)
        self.root = self.top/'repo'
        self.asset = self.root/isolation.ASSET
        self.asset.parent.mkdir(parents=True)
        self.asset.write_bytes(b'accepted fixture')
        (self.root/'.gitignore').write_text('_build/\n')
        for args in (['init', '-q'], ['add', '.'],
                     ['-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-qm', 'fixture']):
            subprocess.run(['git', *args], cwd=self.root, check=True)
        self.sha = digest(self.asset)

    def test_kernel_profile_and_relative_absolute_file_saves(self):
        scratch = self.top/'scratch'
        env, generated = isolation.kernel_environment(self.root, scratch)
        # A fresh IPython instance exercises the same startup mechanism without sockets.
        command = (
            'from matplotlib.figure import Figure; import io; from pathlib import Path; '
            f'fig=Figure(); fig.savefig({self.asset.name!r}); '
            f'fig.savefig(Path({str(self.asset)!r})); '
            'fig.savefig("unprotected.png"); buf=io.BytesIO(); fig.savefig(buf,format="png"); '
            'assert buf.getvalue().startswith(b"\\x89PNG")')
        subprocess.run([sys.executable, '-m', 'IPython', '-c', command],
                       cwd=self.asset.parent, env=env, check=True)
        self.assertEqual(digest(self.asset), self.sha)
        self.assertTrue(generated.read_bytes().startswith(b'\x89PNG'))
        self.assertTrue((self.asset.parent/'unprotected.png').is_file())

    @unittest.skipUnless(os.environ.get('GITHUB_ACTIONS') == 'true',
                         'hosted kernel socket test; local sandbox may prohibit sockets')
    def test_real_notebook_kernel(self):
        import nbformat
        from nbclient import NotebookClient
        env, generated = isolation.kernel_environment(self.root, self.top/'kernel-scratch')
        nb = nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell(
            'from matplotlib.figure import Figure; '
            f'Figure().savefig({self.asset.name!r})')])
        with patch.dict(os.environ, env):
            NotebookClient(nb, timeout=60, kernel_name='python3').execute(cwd=str(self.asset.parent))
        self.assertEqual(digest(self.asset), self.sha)
        self.assertTrue(generated.read_bytes().startswith(b'\x89PNG'))
        require_clean(self.root)

    def test_scratch_inside_checkout_rejected(self):
        with self.assertRaisesRegex(ValueError, 'outside checkout'):
            isolation.kernel_environment(self.root, self.root/'scratch')

    def test_accepted_registry_matches(self):
        baseline = json.loads((isolation.ROOT/'Design/CHAPTER03_VISUAL_BASELINE.json').read_text())
        self.assertIn(isolation.ACCEPTED_SHA, json.dumps(baseline))
        self.assertEqual(digest(isolation.ROOT/isolation.ASSET), isolation.ACCEPTED_SHA)

    def invoke(self, effect):
        real_run = subprocess.run
        def fake_run(args, **kw):
            if args[0] != 'jupyter-book':
                return real_run(args, **kw)
            self.assertEqual(args, ['jupyter-book', 'build', '.', '--all'])
            self.assertEqual(kw['cwd'], self.root)
            return effect(Path(kw['env']['IPYTHONDIR']).parent/isolation.ASSET.name)
        with patch.object(isolation, 'ACCEPTED_SHA', self.sha), patch.object(isolation.subprocess, 'run', side_effect=fake_run):
            isolation.build(self.root)

    def evidence(self):
        return json.loads((self.root/isolation.REPORT).read_text())

    def successful_build(self, generated):
        generated.write_bytes(b'\x89PNG\r\n\x1a\nfixture')
        return subprocess.CompletedProcess([], 0)

    def test_success_and_cleanup(self):
        self.invoke(self.successful_build)
        report = self.evidence()
        self.assertTrue(report['success'])
        self.assertEqual(report['before_sha256'], report['after_sha256'])
        self.assertNotEqual(report['generated_sha256'], self.sha)
        require_clean(self.root)

    def test_dirty_path_failure_is_not_hidden(self):
        def dirty(generated):
            (self.root/'unexpected path').touch()
            return self.successful_build(generated)
        with self.assertRaisesRegex(ValueError, 'dirty.*unexpected path'):
            self.invoke(dirty)
        self.assertFalse(self.evidence()['success'])
        self.assertTrue((self.root/'unexpected path').exists())

    def test_asset_overwrite_fails_without_restoration(self):
        def overwrite(generated):
            self.asset.write_bytes(b'changed fixture')
            return self.successful_build(generated)
        with self.assertRaisesRegex(ValueError, 'dirty.*Ulrey1918'):
            self.invoke(overwrite)
        self.assertFalse(self.evidence()['success'])
        self.assertEqual(self.asset.read_bytes(), b'changed fixture')

    def test_missing_redirect_and_failed_build(self):
        for code, message in [(0, 'redirect was not exercised'), (1, 'build exited 1')]:
            with self.subTest(code=code), self.assertRaisesRegex(ValueError, message):
                self.invoke(lambda output: subprocess.CompletedProcess([], code))
            self.assertFalse(self.evidence()['success'])

    def test_dirty_input_rejected_before_build(self):
        (self.root/'untracked').touch()
        with self.assertRaisesRegex(ValueError, 'dirty.*untracked'):
            self.invoke(lambda output: self.fail('dirty checkout reached build'))


if __name__ == '__main__':
    unittest.main()
