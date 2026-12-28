import unittest, tempfile, hashlib, json
from pathlib import Path
from PIL import Image, ImageChops
import generate_bohr_panels as new
import generate_bohr_layout as base
class Panels(unittest.TestCase):
    def test_geometry_and_reproducibility(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d); new.orbital(d)
            for p in new.OUT.iterdir(): self.assertEqual(p.read_bytes(),(d/p.name).read_bytes())
        with Image.open(base.OUT/'F06-bohr-orbital-radii.png') as a, Image.open(new.OUT/'F06-bohr-orbital-radii.png') as b:
            self.assertEqual(a.size,b.size)
            box=(0,0,int(a.width*.64),a.height)
            self.assertIsNone(ImageChops.difference(a.crop(box).convert('RGB'),b.crop(box).convert('RGB')).getbbox())
    def test_prior_candidate(self):
        root=base.OUT.parents[2]
        registry=json.loads((root/'Design/CHAPTER04_F06_LAYOUT_CANDIDATE.json').read_text())
        for p,h in registry['sha256'].items(): self.assertEqual(hashlib.sha256((root/p).read_bytes()).hexdigest(),h)
if __name__=='__main__': unittest.main()
