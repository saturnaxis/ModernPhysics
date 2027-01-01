import json
from pathlib import Path
import tempfile
import unittest
from run_preflight import run


class PreflightTests(unittest.TestCase):
    def test_success(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            self.assertEqual(run([['python', '-c', 'print(1)']], p), 0)
            self.assertEqual(json.loads((p/'summary.json').read_text())[0]['exit_code'], 0)

    def test_failure_is_strict(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            self.assertEqual(run([['python', '-c', 'raise SystemExit(7)'], ['python', '-c', 'print(2)']], p), 1)
            results = json.loads((p/'summary.json').read_text())
            self.assertEqual(len(results), 1)
            self.assertEqual(results[0]['exit_code'], 7)

    def test_missing_script_is_strict(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            self.assertEqual(run([['python', str(p/'missing.py')], ['python', '-c', 'print(2)']], p), 1)
            results = json.loads((p/'summary.json').read_text())
            self.assertEqual(len(results), 1)
            self.assertNotEqual(results[0]['exit_code'], 0)
            self.assertTrue((p/results[0]['log']).is_file())

    def test_empty_and_timeout(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            self.assertEqual(run([], p), 1)
            self.assertEqual(run([['python', '-c', 'import time; time.sleep(2)']], p, timeout=.1), 1)
            self.assertEqual(json.loads((p/'summary.json').read_text())[0]['exit_code'], 124)


    def test_parallel_group_and_fallback(self):
        commands = [['python', '-c', 'import tempfile; print(tempfile.gettempdir())'],
                    ['python', '-c', 'print(2)']]
        for workers in (1, 2):
            with tempfile.TemporaryDirectory() as d:
                p = Path(d)
                self.assertEqual(run(commands, p, workers=workers, parallel_group=commands), 0)
                records = json.loads((p/'summary.json').read_text())
                self.assertEqual([r['command'] for r in records], commands)
                self.assertEqual(len({r['diagnostics'] for r in records}), 2)
                self.assertIn(str(p/records[0]['diagnostics']/'tmp'), (p/records[0]['log']).read_text())
                metrics = json.loads((p/'metrics.json').read_text())
                self.assertEqual(metrics['executed'], 2)
                self.assertEqual(metrics['workers'], workers)
                self.assertTrue(metrics['success'])

    def test_parallel_failure_blocks_following_command(self):
        group = [['python', '-c', 'raise SystemExit(7)'],
                 ['python', '-c', 'print(2)']]
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            self.assertEqual(run(group + [['python', '-c', 'print(3)']], p,
                                 workers=2, parallel_group=group), 1)
            records = json.loads((p/'summary.json').read_text())
            self.assertEqual([r['exit_code'] for r in records], [7, 0])
            self.assertFalse(json.loads((p/'metrics.json').read_text())['success'])

    def test_invalid_group(self):
        a = ['python', '-c', 'print(1)']
        b = ['python', '-c', 'print(2)']
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                run([a, b, a], Path(d), workers=2, parallel_group=[a])
            with self.assertRaises(ValueError):
                run([a, b], Path(d), workers=2, parallel_group=[b, a])

    def test_audited_manifest(self):
        from run_preflight import AUDITED, ROOT
        manifest = json.loads((ROOT/'tools/preflight_suites.json').read_text())
        self.assertEqual([len(manifest[k]) for k in ('source', 'scientific', 'rendered')], [12, 35, 13])
        self.assertEqual(tuple(map(tuple, manifest['scientific'][19:23])), AUDITED)
        self.assertEqual(len(json.loads((ROOT/'tools/browser_suites.json').read_text())), 20)


if __name__ == '__main__':
    unittest.main()
