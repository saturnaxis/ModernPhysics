import unittest
from unittest.mock import patch
import dependency_selection as d
import dependency_selection_review as review
import run_focused_validation as f


class Integration(unittest.TestCase):
    def setUp(self):
        self.p = (f.ROOT/'tools/preflight_suites.json').read_bytes()
        self.b = (f.ROOT/'tools/browser_suites.json').read_bytes()

    def test_actual(self):
        for path, expected in zip(d.LOCAL, ([2,3,4,17,18,19,20], [2,3,4,5,6,20], [2,3,11,12,13,20])):
            result, mode = d.propose([path], self.p, self.b, f.chapter_selection)
            self.assertEqual(mode, 'candidate-only')
            self.assertEqual(result['browser'], expected)
            self.assertEqual(len(result['scientific']),35)
            self.assertEqual(len(result['rendered']),13)

    def test_fallback(self):
        for paths in [[], ['UNCLASSIFIED:'+next(iter(d.LOCAL))], ['_static/shared.css'], list(d.LOCAL)]:
            result, mode = d.propose(paths,self.p,self.b,f.chapter_selection)
            self.assertEqual(mode,'comprehensive')
            self.assertEqual(len(result['browser']),20)

    def test_drift(self):
        for p,b in [(self.p+b' ',self.b),(self.p,self.b+b' ')]:
            with self.assertRaises(ValueError):
                d.propose([],p,b,f.chapter_selection)

    def test_dirty(self):
        with patch.object(f,'provenance',return_value={'clean':False}):
            with self.assertRaises(ValueError): review.review('a'*40)

    def test_report(self):
        with patch.object(f,'provenance',return_value={'clean':True}), patch.object(f,'changed_paths',return_value=[next(iter(d.LOCAL))]):
            result=review.review('a'*40)
            self.assertFalse(result['publication_eligible'])
            self.assertEqual(result['required_invocations'],80)

    def test_race(self):
        with patch.object(f,'provenance',side_effect=[{'clean':True},{'clean':False}]), patch.object(f,'changed_paths',return_value=[]):
            with self.assertRaises(ValueError): review.review('a'*40)

if __name__ == '__main__': unittest.main()
