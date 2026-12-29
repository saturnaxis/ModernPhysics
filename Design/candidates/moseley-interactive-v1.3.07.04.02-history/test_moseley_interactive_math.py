"""Typography revision: exact physical model, offline math outlines, existing UI fixture."""
import hashlib
import json
import re
import unittest
from unittest.mock import patch
import test_moseley_interactive as prior
from generate_moseley_interactive_math import ROOT,CAND,HTML,MATH,TEX,generate

class MathRevision(unittest.TestCase):
    def test_model_and_ui(self):
        html=HTML.read_text()
        model=re.search(r'<script id="model">(.*?)</script>',html,re.S).group(1)
        ui=re.search(r'<script id="ui">(.*?)</script>',html,re.S).group(1)
        self.assertEqual(model,prior.MODEL)
        self.assertEqual((CAND/'proposed-F09-tabs.md').read_bytes(),(prior.CAND/'proposed-F09-tabs.md').read_bytes())
        with patch.object(prior,'UI',ui):
            prior.MoseleyInteractive('test_ui_fixture').test_ui_fixture()
    def test_math(self):
        labels=json.loads(MATH.read_text())
        self.assertEqual({k:v['tex'] for k,v in labels.items()},TEX)
        for math in labels.values():
            self.assertGreater(math['w'],0)
            self.assertGreater(math['h'],0)
            self.assertTrue(math['d'].startswith('M'))
            self.assertIn('Z',math['d'])
        self.assertGreater(labels['root_button']['w'],labels['frequency_button']['w'])
        self.assertGreater(labels['root_axis']['h'],labels['frequency_axis']['h'])
        self.assertEqual(HTML.read_text(),generate())
        self.assertIn('id="root-button-math"',HTML.read_text())
        self.assertIn('id="frequency-axis-math"',HTML.read_text())
        self.assertIn('id="root-readout-math"',HTML.read_text())
    def test_registry(self):
        reg=json.loads((ROOT/'Design/CHAPTER04_MOSELEY_INTERACTIVE_MATH_CANDIDATE.json').read_text())
        for f,h in reg['sha256'].items():
            self.assertEqual(hashlib.sha256((ROOT/f).read_bytes()).hexdigest(),h,f)
        self.assertEqual(hashlib.sha256((ROOT/'Chapter_4/structure-of-the-atom.ipynb').read_bytes()).hexdigest(),reg['original_notebook_sha256'])
        self.assertFalse((ROOT/'_static/moseley-interactive.html').exists())

if __name__=='__main__':unittest.main()
