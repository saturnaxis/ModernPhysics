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


if __name__ == '__main__':
    unittest.main()
