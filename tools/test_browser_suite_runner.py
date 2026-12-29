import tempfile
import unittest
from pathlib import Path
import json
from run_browser_suites import run

class Aggregation(unittest.TestCase):
    def test_failure_does_not_stop_later_suite(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            self.assertEqual(run([['-c','raise SystemExit(7)'],['-c','print("later suite")']],p),1)
            results=json.loads((p/'summary.json').read_text())
            self.assertEqual([r['exit_code'] for r in results],[7,0])
    def test_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run([['-c','pass']],Path(tmp)),0)
    def test_empty_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run([],Path(tmp)),1)

if __name__=='__main__': unittest.main()
