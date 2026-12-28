import unittest, hashlib, tempfile
from unittest.mock import patch
from pathlib import Path
import numpy as np
from matplotlib.patches import Circle
import generate_bohr_layout as new
import generate_bohr_figures as old
from PIL import Image
class Layout(unittest.TestCase):
    def test_geometry(self):
        for fn, prior in [(new.orbital,old.orbital),(new.energy,old.energy)]:
            figs=[]
            with patch.object(new,'save',side_effect=lambda fig,*args:figs.append(fig)), patch.object(old,'save',side_effect=lambda fig,*args:figs.append(fig)):
                fn(); prior()
            a,b=figs
            for f in figs: f.canvas.draw()
            self.assertEqual(tuple(a.get_size_inches()),(11.5,6))
            x,y=a.axes[0],b.axes[0]
            self.assertEqual(x.get_ylim(),y.get_ylim()); self.assertEqual(x.get_xlim(),y.get_xlim()); self.assertEqual(x.get_yscale(),y.get_yscale())
            self.assertEqual([p.radius for p in x.patches if isinstance(p,Circle)],[p.radius for p in y.patches if isinstance(p,Circle)])
            for l,m in zip(x.lines,y.lines): np.testing.assert_array_equal(l.get_xydata(),m.get_xydata())
            self.assertEqual([t.get_text() for t in x.texts],[t.get_text() for t in y.texts])
            self.assertGreater(x.bbox.height,y.bbox.height)
            boxes=[t.get_window_extent(a.canvas.get_renderer()) for t in a.texts]
            for box in boxes:
                self.assertGreaterEqual(box.x0,x.bbox.x1); self.assertLessEqual(box.x1,a.bbox.x1); self.assertGreaterEqual(box.y0,0); self.assertLessEqual(box.y1,a.bbox.y1)
            self.assertTrue(all(not p.overlaps(q) for i,p in enumerate(boxes) for q in boxes[i+1:]))
    def test_reproducible(self):
        with tempfile.TemporaryDirectory() as d:
            for fn in (new.orbital,new.energy): fn(Path(d))
            for p in new.OUT.iterdir(): self.assertEqual(hashlib.sha256(p.read_bytes()).digest(),hashlib.sha256((Path(d)/p.name).read_bytes()).digest())
        sizes=[]
        for p in new.OUT.glob("*.png"):
            with Image.open(p) as im: sizes.append(im.size)
        self.assertEqual(len(set(sizes)),1)
if __name__=='__main__': unittest.main()
