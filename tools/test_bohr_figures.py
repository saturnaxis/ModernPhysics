"""Check F06 scientific scaling, rendered artist geometry and candidate identity."""
import hashlib
import json
from pathlib import Path
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from PIL import Image
from scipy.constants import physical_constants
import generate_bohr_figures as bohr

ROOT=Path(__file__).resolve().parents[1]

class BohrFigures(unittest.TestCase):
    def test_chapter_constants_and_scaling(self):
        np.testing.assert_array_equal(bohr.radii(bohr.N),[1,4,9,16,25])
        np.testing.assert_allclose(bohr.energies(bohr.N),[-13.6,-3.4,-13.6/9,-.85,-.544])
        self.assertTrue(np.all(np.diff(bohr.energies(bohr.N))>0))
        self.assertLess(abs(bohr.energies(10000)),1e-6)
        self.assertEqual(-bohr.energies(1),bohr.E0_EV)
        self.assertAlmostEqual(bohr.A0_NM,physical_constants['Bohr radius'][0]*1e9,places=3)
        self.assertAlmostEqual(bohr.E0_EV,physical_constants['Rydberg constant times hc in eV'][0],places=1)
        # Standing-wave condition from the existing illustration.
        r=bohr.radii(bohr.N)*bohr.A0_NM
        wavelength=2*np.pi*bohr.N*bohr.A0_NM
        np.testing.assert_allclose(bohr.N*wavelength,2*np.pi*r)

    def capture(self, draw):
        figs=[]
        with patch.object(bohr,'save',side_effect=lambda fig,*_:figs.append(fig)):
            draw()
        self.assertEqual(len(figs),1)
        self.addCleanup(plt.close,figs[0])
        figs[0].canvas.draw()
        return figs[0]

    def test_orbit_geometry(self):
        fig=self.capture(bohr.orbital); ax=fig.axes[0]
        circles=[p for p in ax.patches if isinstance(p,Circle)]
        self.assertEqual([p.radius for p in circles],list(bohr.radii(bohr.N)))
        self.assertTrue(all(p.center==(0,0) for p in circles))
        p=ax.transData.transform([[0,0],[1,0],[0,1]])
        self.assertAlmostEqual(np.linalg.norm(p[1]-p[0]),np.linalg.norm(p[2]-p[0]))
        # Only one electron marker, on n=3; nucleus marker is centered.
        markers=[line for line in ax.lines if line.get_marker()=='o']
        self.assertEqual(len(markers),2)
        self.assertEqual(float(np.hypot(*markers[0].get_xydata()[0])),0)
        self.assertAlmostEqual(float(np.hypot(*markers[1].get_xydata()[0])),9)
        self.check_text_bounds(fig)

    def test_energy_geometry(self):
        fig=self.capture(bohr.energy); ax=fig.axes[0]
        self.assertEqual(ax.get_yscale(),'linear')
        lines=[l for l in ax.lines if l.get_color()==bohr.BLUE]
        self.assertEqual(len(lines),5)
        for line,e in zip(lines,bohr.energies(bohr.N)):
            np.testing.assert_allclose(line.get_ydata(),[e,e])
        self.assertTrue(any(np.all(np.asarray(l.get_ydata())==0) for l in ax.lines))
        self.check_text_bounds(fig)
        # Offsetting crowded text has not shifted any real energy level.
        labels=[t for t in ax.texts if t.get_text().startswith('$n=')]
        self.assertEqual(len(labels),5)
        renderer=fig.canvas.get_renderer()
        boxes=[t.get_window_extent(renderer) for t in labels]
        self.assertTrue(all(not a.overlaps(b) for i,a in enumerate(boxes) for b in boxes[i+1:]))

    def check_text_bounds(self,fig):
        renderer=fig.canvas.get_renderer(); bounds=fig.bbox
        for text in [*fig.texts,*fig.axes[0].texts]:
            box=text.get_window_extent(renderer)
            self.assertGreaterEqual(box.x0,bounds.x0-1,text.get_text())
            self.assertLessEqual(box.x1,bounds.x1+1,text.get_text())
            self.assertGreaterEqual(box.y0,bounds.y0-1,text.get_text())
            self.assertLessEqual(box.y1,bounds.y1+1,text.get_text())

    def test_candidate_registry_and_integrated_notebook(self):
        reg=json.loads((ROOT/'Design/CHAPTER04_F06_CANDIDATE.json').read_text())
        self.assertEqual(reg['status'],'candidate-pending-author-acceptance')
        for name,expected in reg['sha256'].items():
            historical = 'Design/candidates/bohr/test_bohr_figures-v1.3.06.06.py' if name == 'tools/test_bohr_figures.py' else name
            self.assertEqual(hashlib.sha256((ROOT/historical).read_bytes()).hexdigest(),expected,name)
        for name in ('F06-bohr-orbital-radii','F06-bohr-energy-levels'):
            base=bohr.OUT/name
            svg=ET.parse(base.with_suffix('.svg')).getroot()
            width,height=map(float,svg.attrib['viewBox'].split()[2:])
            with Image.open(base.with_suffix('.png')) as im:
                self.assertAlmostEqual(width/height,im.width/im.height,places=2)
                im.verify()
        nb=json.loads((ROOT/'Chapter_4/structure-of-the-atom.ipynb').read_text())
        source='\n'.join(''.join(c['source']) for c in nb['cells'])
        self.assertNotIn('src="hydrogen_energy_levels.gif"',source)
        self.assertIn('src="hydrogen_spectrum.gif"',source)
        self.assertEqual(source.count(':name: hydrogen-energy-fig'),1)
        self.assertEqual(source.count('```{image} F06-bohr-orbital-radii.svg'),1)
        self.assertEqual(source.count('```{image} F06-bohr-energy-levels.svg'),1)

if __name__=='__main__':
    unittest.main()
