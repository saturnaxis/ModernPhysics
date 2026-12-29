"""Portable candidate checks: source data, physics, identity, and fresh-process generation."""
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import numpy as np
import generate_moseley_graph as g
from packaging.version import Version
from importlib.metadata import version

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

class MoseleyTests(unittest.TestCase):
    def test_historical_data(self):
        expected = {("K","alpha"):21,("K","beta"):13,("L","alpha"):23,("L","beta"):19,("L","phi"):6,("L","gamma"):10}
        for (s,line),count in expected.items():
            rows = g.measured(s,line)
            self.assertEqual(len(rows),count)
            zs,_,wl = zip(*rows)
            self.assertTrue(np.all(np.diff(zs)>0))
            self.assertTrue(np.all(np.diff(wl)<0))
        self.assertEqual(g.measured("K","alpha")[0],(13,"Al",8.364))
        self.assertEqual(g.measured("K","alpha")[-1],(47,"Ag",.560))
        self.assertEqual(g.measured("L","alpha")[0],(40,"Zr",6.091))
        self.assertEqual(g.measured("L","alpha")[-1],(79,"Au",1.287))
        self.assertNotIn(59,[r[0] for r in g.measured("L","alpha")])
        self.assertIn((59,"Pr",2.265),g.measured("L","beta"))

    def test_physics(self):
        self.assertAlmostEqual(float(g.root_frequency(1))**2*1e16, g.C*1e10, delta=1e4)
        for s in ("K","L"):
            z,_,wl=zip(*g.measured(s,"alpha"))
            observed=g.root_frequency(wl)
            guide=g.alpha_guide(z,s)
            self.assertLess(np.max(np.abs(guide/observed-1)),.025)
            self.assertGreater(float(np.corrcoef(z,observed)[0,1]),.999)
            self.assertTrue(np.all(np.diff(observed)>0))
        self.assertAlmostEqual(float(g.alpha_guide(2,"K"))**2*1e16,.75*g.C*g.R,delta=1)

    def test_candidate_hashes(self):
        r=json.loads((g.ROOT/"Design/CHAPTER04_F09_CANDIDATE.json").read_text())
        for name,h in r["sha256"].items():
            self.assertEqual(digest(g.ROOT/name),h,name)

    def test_legend_only_revision(self):
        original=g.ROOT/"Design/candidates/moseley-v1.3.06.09/F09-moseley-experimental.svg"
        revised=g.OUT/"F09-moseley-experimental.svg"
        ns={"s":"http://www.w3.org/2000/svg"}
        def physical_axes(path):
            return ET.tostring(ET.parse(path).find(".//s:g[@id='axes_1']",ns))
        self.assertEqual(physical_axes(original),physical_axes(revised))
        
    def test_reproduction(self):
        self.assertGreaterEqual(Version(version("pillow")),Version("13.0.0"))
        with tempfile.TemporaryDirectory() as d:
            paths=[Path(d)/x for x in ("a","b")]
            for p in paths:
                subprocess.run([sys.executable,str(g.ROOT/"tools/generate_moseley_graph.py"),"--out",str(p)],check=True,env={**os.environ,"MPLBACKEND":"Agg"})
            for ext in ("svg","png"):
                name=f"F09-moseley-experimental.{ext}"
                a,b=(p/name for p in paths)
                self.assertEqual(digest(a),digest(b),f"{name}: {version('matplotlib')=}, {version('pillow')=}")
                if ext=="svg":
                    for key in ("width","height","viewBox"):
                        self.assertEqual(ET.parse(a).getroot().attrib[key],ET.parse(g.OUT/name).getroot().attrib[key])
                else:
                    # Check PNG header only; do not decode image pixels.
                    self.assertEqual(struct.unpack(">II",a.read_bytes()[16:24]),(2070,1080))

if __name__=="__main__":
    unittest.main()
