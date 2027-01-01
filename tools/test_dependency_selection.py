import json
import unittest
from unittest.mock import patch
import dependency_selection as d


class Selection(unittest.TestCase):
    def setUp(self):
        self.p = json.dumps({'scientific': [[]]*35, 'rendered': [[]]*13}).encode()
        self.b = json.dumps([[]]*20).encode()
        self.pins = {'preflight': d.blob_id(self.p), 'browser': d.blob_id(self.b)}

    def plan(self, paths, mode='presentation'):
        with patch.dict(d.PINS, self.pins):
            return d.propose(paths, self.p, self.b,
                             lambda *args: ({'browser': [4]}, mode))

    def test_local(self):
        result, mode = self.plan(['_static/rutherford-interactive.html'])
        self.assertEqual(mode, 'candidate-only')
        self.assertEqual(result['browser'], [2, 3, 4, 17, 18, 19, 20])
        self.assertEqual(len(result['scientific']), 35)
        self.assertEqual(len(result['rendered']), 13)

    def test_unknown(self):
        for paths in [[], ['_static/shared.css'], ['UNCLASSIFIED:_static/moseley-interactive.html'],
                      ['PROSE:Chapter_4/a.ipynb'], ['_static/moseley-interactive.html', 'VERSION']]:
            with self.subTest(paths=paths):
                result, mode = self.plan(paths)
                self.assertEqual(mode, 'comprehensive')
                self.assertEqual(len(result['browser']), 20)

    def test_existing_fallback(self):
        self.assertEqual(self.plan(['_static/moseley-interactive.html'], 'comprehensive')[1], 'comprehensive')

    def test_manifest_identity(self):
        with patch.dict(d.PINS, self.pins):
            for p, b in [(self.p+b' ', self.b), (self.p, self.b+b' ')]:
                with self.assertRaises(ValueError):
                    d.propose([], p, b, None)

    def test_order(self):
        paths = list(d.LOCAL)
        self.assertEqual(self.plan(paths), self.plan(reversed(paths)))


if __name__ == '__main__':
    unittest.main()
