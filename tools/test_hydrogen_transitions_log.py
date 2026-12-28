"""F07 logarithmic binding-energy revision, preserving the accepted spectrum."""
import hashlib
import json
from pathlib import Path
import unittest
from unittest.mock import patch
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
from matplotlib.colors import to_rgb
from scipy.constants import h,c,elementary_charge
from PIL import Image
import xml.etree.ElementTree as ET
import generate_hydrogen_spectra as original
import generate_hydrogen_transitions_log as revised

ROOT=Path(__file__).resolve().parents[1]

class LogTransitions(unittest.TestCase):
    def capture(self):
        figs=[]
        with patch.object(original,'save',side_effect=lambda fig,*_:figs.append(fig)):revised.transitions()
        self.assertEqual(len(figs),1)
        self.addCleanup(plt.close,figs[0]);figs[0].canvas.draw()
        return figs[0]

    def test_physical_energies(self):
        self.assertAlmostEqual(revised.E0,13.6,places=1)
        ns=np.arange(1,7)
        np.testing.assert_allclose(revised.binding_energy(ns)*ns**2,np.full(6,revised.E0))
        for n,upper in original.SERIES.values():
            for k in upper:
                delta=revised.binding_energy(n)-revised.binding_energy(k)
                self.assertGreater(delta,0)
                self.assertAlmostEqual(delta,h*c/elementary_charge/(original.wavelength(n,k)*1e-9),places=12)

    def test_actual_log_axis_and_arrows(self):
        fig=self.capture();ax=fig.axes[0]
        self.assertEqual(ax.get_yscale(),'log')
        self.assertTrue(ax.yaxis_inverted())
        self.assertGreater(min(ax.get_ylim()),0)
        np.testing.assert_allclose([l.get_ydata()[0] for l in ax.lines],revised.binding_energy(np.arange(1,7)))
        # Equal binding-energy ratios occupy equal display distances.
        ys=ax.transData.transform([[1,1],[1,2],[1,4]])[:,1]
        self.assertAlmostEqual(ys[1]-ys[0],ys[2]-ys[1],places=10)
        arrows={p.get_gid():p for p in ax.patches if isinstance(p,FancyArrowPatch)}
        self.assertEqual(len(arrows),10)
        for series,(n,upper) in original.SERIES.items():
            for k in upper:
                a,b=arrows[f'{series}-{k}-to-{n}']._posA_posB
                np.testing.assert_allclose([a[1],b[1]],[revised.binding_energy(k),revised.binding_energy(n)])
                self.assertEqual(a[0],b[0])
                self.assertGreater(ax.transData.transform(a)[1],ax.transData.transform(b)[1])
                color=original.COLORS[k] if series=='Balmer' else original.GRAY
                np.testing.assert_allclose(arrows[f'{series}-{k}-to-{n}'].get_edgecolor()[:3],to_rgb(color))
        renderer=fig.canvas.get_renderer();bounds=fig.bbox
        for text in [*fig.texts,*ax.texts,ax.yaxis.label,*ax.get_yticklabels()]:
            box=text.get_window_extent(renderer)
            self.assertGreaterEqual(box.x0,bounds.x0-1,text.get_text())
            self.assertLessEqual(box.x1,bounds.x1+1,text.get_text())
            self.assertGreaterEqual(box.y0,bounds.y0-1,text.get_text())
            self.assertLessEqual(box.y1,bounds.y1+1,text.get_text())

    def test_registry_and_original_preservation(self):
        reg=json.loads((ROOT/'Design/CHAPTER04_F07_LOG_CANDIDATE.json').read_text())
        prev=json.loads((ROOT/'Design/CHAPTER04_F07_CANDIDATE.json').read_text())
        self.assertEqual(reg['status'],'logarithmic-transition-pending-author-acceptance')
        self.assertEqual(len(reg['previous_author_approved_criteria']),3)
        for name,expected in {**prev['sha256'],**reg['sha256']}.items():
            self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),expected,name)
        base=revised.OUT/'F07-hydrogen-transitions-v1.3.06.07.01'
        svg=ET.parse(Path(str(base)+'.svg')).getroot()
        width,height=map(float,svg.attrib['viewBox'].split()[2:])
        with Image.open(Path(str(base)+'.png')) as im:
            self.assertAlmostEqual(width/height,im.width/im.height,places=2)
            im.verify()

if __name__=='__main__':unittest.main()
