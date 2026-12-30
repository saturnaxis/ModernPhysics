import json
import unittest
from pathlib import Path
from run_focused_validation import plan, select, ROOT
from run_preflight import AUDITED


class FocusedTests(unittest.TestCase):
    def setUp(self):
        self.m = json.loads((ROOT/'tools/preflight_suites.json').read_text())
        self.b = json.loads((ROOT/'tools/browser_suites.json').read_text())

    def test_invalid(self):
        for raw in ('0','36','1,1','x','1,'):
            with self.assertRaises(ValueError):
                select(raw,self.m['scientific'])
        with self.assertRaises(ValueError):
            plan('','','',self.m,self.b)

    def test_scientific(self):
        p = plan('2','','',self.m,self.b)
        self.assertEqual(p['source'],self.m['source'])
        self.assertEqual(p['scientific'],[self.m['scientific'][1]])
        self.assertFalse(p['build'])

    def test_audited_group(self):
        p = plan('21','','',self.m,self.b)
        self.assertEqual(tuple(map(tuple,p['scientific'])),AUDITED)

    def test_rendered(self):
        p = plan('','2','',self.m,self.b)
        self.assertTrue(p['build'])
        self.assertEqual(p['scientific'],self.m['scientific'])
        self.assertEqual(p['rendered'],[self.m['rendered'][1]])

    def test_browser(self):
        p = plan('','','1',self.m,self.b)
        self.assertTrue(p['build'])
        self.assertEqual(p['scientific'],self.m['scientific'])
        self.assertEqual(p['rendered'],self.m['rendered'])
        self.assertEqual(p['browser'],[self.b[0]])

    def test_inventory(self):
        self.assertEqual([len(self.m[k]) for k in ('source','scientific','rendered')]+[len(self.b)],[12,35,13,20])


if __name__ == '__main__':
    unittest.main()
