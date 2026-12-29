"""Candidate science, provenance, identity and portable reproducibility checks."""
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import numpy as np
from packaging.version import Version
from importlib.metadata import version
import generate_franck_hertz as g

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

class FranckHertzTests(unittest.TestCase):
    def test_calibration_and_data(self):
        x,y=g.digitized()
        self.assertEqual(len(x),29)
        self.assertTrue(np.all(np.diff(x)>0))
        self.assertAlmostEqual(x[0],0)
        self.assertAlmostEqual(x[-1],15)
        self.assertAlmostEqual(y[0],0)
        self.assertTrue(np.all((y>=0)&(y<=350)))
        self.assertAlmostEqual(y[7],168.26,delta=1)
        self.assertAlmostEqual(y[18],270.11,delta=1)
        self.assertAlmostEqual(y[26],334.02,delta=1)

    def test_excitation_spacing(self):
        x,y=g.digitized()
        maxima=np.where((y[1:-1]>y[:-2]) & (y[1:-1]>y[2:]))[0]+1
        self.assertEqual(maxima.tolist(),[7,18,26])
        # Sampled maxima need not coincide with extrema of the original smooth curve.
        self.assertTrue(np.all(np.abs(np.diff(x[maxima])-4.9)<.25))
        self.assertGreater(y[7],y[12])
        self.assertGreater(y[18],y[22])
        self.assertAlmostEqual(4.9*1.602176634e-19,7.8506655066e-19,delta=1e-30)

    def test_source_and_candidate_identity(self):
        r=json.loads((g.ROOT/'Design/CHAPTER04_F10_F11_CANDIDATE.json').read_text())
        for name,h in r['sha256'].items():
            historical = "Design/candidates/test_franck_hertz-v1.3.06.10.py" if name == "tools/test_franck_hertz.py" else name
            self.assertEqual(digest(g.ROOT/historical),h,historical)
        p=g.ROOT/'_static/references/Franck-Hertz-Experiment-VH1914.pdf'
        self.assertTrue(p.read_bytes().startswith(b'%PDF-'))
        nb=json.loads((g.ROOT/'Chapter_4/structure-of-the-atom.ipynb').read_text())
        text='\n'.join(''.join(c['source']) for c in nb['cells'])
        self.assertEqual(text.count('../_static/references/Franck-Hertz-Experiment-VH1914.pdf'),1)
        self.assertIn('FranckHertzHgTube.jpg',text)
        self.assertIn('Franck-Hertz_en.svg',text)
        for stem in ('F10-franck-hertz-apparatus.svg','F11-franck-hertz-curve3.svg'):
            self.assertEqual(text.count('```{figure} '+stem),1)
            self.assertEqual(digest(g.ROOT/'Chapter_4'/stem),digest(g.OUT/stem))
        self.assertNotIn('upload.wikimedia.org/wikipedia/commons/thumb/4/44/FranckHertzHgTube.jpg',text)
        self.assertNotIn('upload.wikimedia.org/wikipedia/commons/thumb/f/f1/Franck-Hertz_en.svg',text)

    def test_reproduction(self):
        self.assertGreaterEqual(Version(version('pillow')),Version('13.0.0'))
        with tempfile.TemporaryDirectory() as d:
            paths=[Path(d)/n for n in ('a','b')]
            for p in paths:
                subprocess.run([sys.executable,str(g.ROOT/'tools/generate_franck_hertz.py'),'--out',str(p)],check=True)
            for name in sorted(p.name for p in g.OUT.iterdir()):
                a,b=(p/name for p in paths)
                self.assertEqual(digest(a),digest(b),f'{name}: matplotlib={version("matplotlib")}, pillow={version("pillow")}')
                if a.suffix=='.svg':
                    for key in ('width','height','viewBox'):
                        self.assertEqual(ET.parse(a).getroot().attrib[key],ET.parse(g.OUT/name).getroot().attrib[key])
                else:
                    self.assertEqual(struct.unpack('>II',a.read_bytes()[16:24]),(2070,1080))
if __name__=='__main__':
    unittest.main()
