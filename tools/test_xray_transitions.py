import hashlib
import tempfile
import unittest
from pathlib import Path
from PIL import Image
import generate_xray_transitions as f

class XrayTests(unittest.TestCase):
    def test_shell_order(self):
        self.assertEqual(list(f.LEVELS),list('KLMN'))
        self.assertEqual(sorted(f.LEVELS.values()),list(f.LEVELS.values()))
    def test_emission_endpoints(self):
        self.assertEqual([(a,b) for a,b,_,_ in f.TRANSITIONS],[('L','K'),('M','K'),('M','L'),('N','L')])
        for a,b,_,_ in f.TRANSITIONS: self.assertGreater(f.LEVELS[a]-f.LEVELS[b],0)
    def test_reproduction_and_canvas(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); f.vacancy(p); f.transitions(p)
            for asset in f.OUT.iterdir():
                self.assertEqual(hashlib.sha256(asset.read_bytes()).digest(),hashlib.sha256((p/asset.name).read_bytes()).digest())
                if asset.suffix=='.png':
                    with Image.open(asset) as im: self.assertEqual(im.size,(2070,1080))
if __name__=='__main__': unittest.main()
