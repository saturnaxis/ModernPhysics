"""Mandatory portable generation checks; optional exact historical replay."""
import argparse
import hashlib
import json
import importlib.metadata as md
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from PIL import Image, ImageChops
import matplotlib.ft2font as ft

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / 'requirements-figures.txt'

def installed(name):
    try: return md.version(name)
    except md.PackageNotFoundError: return "not installed"

def environment():
    return f'Python {sys.version}; FreeType {ft.__freetype_version__}; ' + ', '.join(f'{line.split("==")[0]}={installed(line.split("==")[0])}' for line in LOCK.read_text().splitlines() if '==' in line)

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def generate(module, functions, target):
    # Fresh process avoids rcParams and font-cache state leaking across generators.
    code = f'import {module} as g; from pathlib import Path; ' + '; '.join(f'g.{fn}(Path({str(target)!r}))' for fn in functions)
    subprocess.run([sys.executable, '-c', code], cwd=ROOT/'tools', check=True, env={**os.environ,'MPLBACKEND':'Agg'})

class Reproduction(unittest.TestCase):
    def test_candidate_identity(self):
        registry=json.loads((ROOT/"Design/CHAPTER04_F08_CANDIDATE.json").read_text())
        for name, expected in registry["sha256"].items():
            self.assertEqual(digest(ROOT/name),expected,name)

    def test_generation(self):
        specs = [('generate_bohr_layout', ('orbital','energy'), 'bohr-layout-v1.3.06.07.04'), ('generate_bohr_panels', ('orbital',), 'bohr-layout-v1.3.06.07.04.01'), ('generate_xray_transitions', ('vacancy','transitions'), 'xray-v1.3.06.08')]
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp)
            for module, funcs, folder in specs:
                a,b=tmp/folder/'a',tmp/folder/'b'
                generate(module,funcs,a); generate(module,funcs,b)
                stored=ROOT/'Design/candidates'/folder
                self.assertEqual(sorted(p.name for p in stored.iterdir()),sorted(p.name for p in a.iterdir()))
                self.assertEqual(sorted(p.name for p in a.iterdir()),sorted(p.name for p in b.iterdir()))
                for p in sorted(a.iterdir()):
                    with self.subTest(file=f'{folder}/{p.name}'):
                        ref=stored/p.name
                        self.assertEqual(digest(p),digest(b/p.name),f'Non-deterministic {p.name}; {environment()}')
                        if EXACT:
                            self.assertEqual(digest(ref),digest(p),f'Historical mismatch {ref}; {environment()}')
                        if p.suffix=='.svg':
                            x,y=ET.parse(p).getroot(),ET.parse(ref).getroot()
                            for key in ('width','height','viewBox'): self.assertEqual(x.attrib[key],y.attrib[key],str(ref))
                        else:
                            with Image.open(p) as im, Image.open(ref) as original:
                                self.assertEqual(im.size,original.size,str(ref)); self.assertEqual(im.size,(2070,1080))
            # Compare the two freshly rendered orbital diagrams, not different environments.
            with Image.open(tmp/specs[0][2]/'a/F06-bohr-orbital-radii.png') as a, Image.open(tmp/specs[1][2]/'a/F06-bohr-orbital-radii.png') as b:
                box=(0,0,int(a.width*.64),a.height)
                self.assertIsNone(ImageChops.difference(a.crop(box).convert('RGB'),b.crop(box).convert('RGB')).getbbox())

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--historical-exact',action='store_true'); args=parser.parse_args(); EXACT=args.historical_exact
    print(environment(),flush=True)
    from packaging.version import Version
    if Version(installed("pillow")) < Version("13.0.0"):
        parser.error("Pillow >= 13.0.0 required; install the maintained figure requirements.")
    if EXACT:
        for line in LOCK.read_text().splitlines():
            if '==' in line:
                name,version=line.split('=='); assert md.version(name)==version, f'{name}: expected {version}, got {md.version(name)}'
    # Preserve protected historical test files unchanged; execute their portable scientific checks.
    for script, tests in [('test_bohr_layout.py',['Layout.test_geometry']),('test_bohr_panels.py',['Panels.test_prior_candidate']),('test_xray_transitions.py',['XrayTests.test_shell_order','XrayTests.test_emission_endpoints'])]:
        subprocess.run([sys.executable,str(ROOT/'tools'/script),*tests],check=True)
    unittest.main(argv=[sys.argv[0]])
