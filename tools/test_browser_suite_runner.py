import tempfile
import unittest
from pathlib import Path
import json
from run_browser_suites import run

class Aggregation(unittest.TestCase):
    def test_failure_does_not_stop_later_suite(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            self.assertEqual(run([['-c','raise SystemExit(7)'],['-c','print("later suite")']],p,workers=2),1)
            results=json.loads((p/'summary.json').read_text())
            self.assertEqual([r['exit_code'] for r in results],[7,0])
    def test_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run([['-c','pass']],Path(tmp)),0)
    def test_empty_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run([],Path(tmp)),1)
    def test_parallel_isolation_and_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            # Both workers must reach a rendezvous before either can finish.
            code='import os,time; from pathlib import Path; d=Path(os.environ["MP_BROWSER_DIAGNOSTICS"]); (d/"ready").touch(); end=time.monotonic()+5\nwhile len(list(d.parent.glob("*/ready")))<2:\n assert time.monotonic()<end; time.sleep(.02)\nassert Path(os.environ["TMPDIR"]).parent==d'
            suites=[['-c',code],['-c',code+'\nprint("second")']]
            self.assertEqual(run(suites,p,workers=2,estimates={tuple(suites[1]):10}),0)
            r=json.loads((p/'summary.json').read_text()); m=json.loads((p/'metrics.json').read_text())
            self.assertEqual([x['suite'] for x in r],suites)
            self.assertEqual(len({x['worker'] for x in r}),2)
            self.assertEqual(len({x['diagnostics'] for x in r}),2)
            self.assertEqual(m['executed'],2)
    def test_timeout_and_missing_script(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            self.assertEqual(run([['-c','import time; time.sleep(30)'],['missing-browser-test.py'],['-c','pass']],p,timeout=8,workers=2),1)
            r=json.loads((p/'summary.json').read_text())
            self.assertEqual([x['exit_code'] for x in r],[124,2,0])
    def test_sequential_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); suites=[['-c','pass'],['-c','print(2)']]
            self.assertEqual(run(suites,p,workers=1,estimates={tuple(suites[1]):100}),0)
            r=json.loads((p/'summary.json').read_text())
            self.assertLessEqual(r[0]['start_offset_seconds'],r[1]['start_offset_seconds'])
            self.assertEqual({x['worker'] for x in r},{1})

if __name__=='__main__': unittest.main()
