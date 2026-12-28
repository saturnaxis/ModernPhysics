"""Verify F07 vacuum wavelengths, actual artist positions, contrast, and candidates."""
import hashlib
import json
import re
import unittest
from pathlib import Path
from unittest.mock import patch
import xml.etree.ElementTree as ET
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.patches import FancyArrowPatch
from scipy.constants import Rydberg, electron_mass, proton_mass
from PIL import Image
import generate_hydrogen_spectra as hydrogen

ROOT=Path(__file__).resolve().parents[1]

def luminance(rgb):
    rgb=np.asarray(rgb)[:3]
    linear=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    return float(linear@np.array([.2126,.7152,.0722]))

def contrast(a,b):
    vals=sorted((luminance(a),luminance(b)))
    return (vals[1]+.05)/(vals[0]+.05)

class HydrogenSpectra(unittest.TestCase):
    def test_wavelength_model(self):
        donor=(ROOT/'_static/hydrogen-spectral-series.html').read_text()
        self.assertEqual(hydrogen.RH,float(re.search(r'const RH=([\d.eE+-]+),',donor)[1]))
        self.assertLess(abs(hydrogen.RH/(Rydberg/(1+electron_mass/proton_mass))-1),1e-6)
        waves=[hydrogen.wavelength(2,k) for k in hydrogen.BALMER]
        np.testing.assert_allclose(waves,[656.47,486.27,434.17,410.29],atol=.005)
        self.assertEqual([k for k in range(3,101) if 400<=hydrogen.wavelength(2,k)<=700],list(hydrogen.BALMER))
        for _,(n,upper) in hydrogen.SERIES.items():
            values=[hydrogen.wavelength(n,k) for k in upper]
            self.assertTrue(np.all(np.diff(values)<0))
            self.assertTrue(all(v>1e9*n*n/hydrogen.RH for v in values))
            if n==1: self.assertTrue(all(v<400 for v in values))
            if n==3: self.assertTrue(all(v>700 for v in values))
        with self.assertRaises(ValueError): hydrogen.wavelength(2,2)

    def capture(self,draw):
        figs=[]
        with patch.object(hydrogen,'save',side_effect=lambda fig,*_:figs.append(fig)):draw()
        self.assertEqual(len(figs),1)
        self.addCleanup(plt.close,figs[0])
        figs[0].canvas.draw()
        return figs[0]

    def text_bounds(self,fig):
        renderer=fig.canvas.get_renderer(); bounds=fig.bbox
        for text in [*fig.texts,*fig.axes[0].texts,fig.axes[0].xaxis.label]:
            box=text.get_window_extent(renderer)
            self.assertGreaterEqual(box.x0,bounds.x0-1,text.get_text())
            self.assertLessEqual(box.x1,bounds.x1+1,text.get_text())
            self.assertGreaterEqual(box.y0,bounds.y0-1,text.get_text())
            self.assertLessEqual(box.y1,bounds.y1+1,text.get_text())

    def test_spectrum_artist_geometry(self):
        fig=self.capture(hydrogen.spectrum); ax=fig.axes[0]
        self.assertEqual(ax.get_xscale(),'linear')
        self.assertEqual(tuple(ax.get_xlim()),hydrogen.VISIBLE)
        lines={l.get_gid():l for l in ax.lines if l.get_gid()}
        self.assertEqual(len(lines),8)
        dark=to_rgb(hydrogen.DARK)
        cmap=hydrogen.continuum_cmap()
        for k in hydrogen.BALMER:
            x=hydrogen.wavelength(2,k)
            e,a=lines[f'emission-{k}'],lines[f'absorption-{k}']
            np.testing.assert_allclose(e.get_xdata(),[x,x])
            np.testing.assert_array_equal(e.get_xdata(),a.get_xdata())
            self.assertAlmostEqual(np.ptp(e.get_ydata()),np.ptp(a.get_ydata()))
            self.assertEqual(e.get_linewidth(),a.get_linewidth())
            self.assertGreaterEqual(contrast(to_rgb(e.get_color()),dark),3)
            self.assertGreaterEqual(contrast(cmap((x-400)/300),dark),3)
        self.assertEqual(len({l.get_linewidth() for l in lines.values()}),1)
        self.assertEqual(len({round(float(np.ptp(l.get_ydata())),8) for l in lines.values()}),1)
        self.text_bounds(fig)

    def test_transition_geometry(self):
        fig=self.capture(hydrogen.transitions);ax=fig.axes[0]
        patches=[p for p in ax.patches if isinstance(p,FancyArrowPatch)]
        self.assertEqual(len(patches),10)
        arrows={p.get_gid():p for p in patches}
        for series,(n,upper) in hydrogen.SERIES.items():
            for k in upper:
                arrow=arrows[f'{series}-{k}-to-{n}']
                a,b=arrow._posA_posB  # declared data-coordinate anchors of actual artist
                self.assertEqual((a[1],b[1]),(k,n))
                self.assertEqual(a[0],b[0])
                color=hydrogen.COLORS[k] if series=='Balmer' else hydrogen.GRAY
                np.testing.assert_allclose(arrow.get_edgecolor()[:3],to_rgb(color))
        self.assertEqual([l.get_ydata()[0] for l in ax.lines],list(range(1,7)))
        self.text_bounds(fig)

    def test_candidate_registry(self):
        reg=json.loads((ROOT/'Design/CHAPTER04_F07_CANDIDATE.json').read_text())
        self.assertEqual(reg['status'],'candidate-pending-author-acceptance')
        for name,expected in reg['sha256'].items():
            self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),expected,name)
        for name in ('F07-hydrogen-balmer-spectrum','F07-hydrogen-transitions'):
            base=hydrogen.OUT/name
            svg=ET.parse(base.with_suffix('.svg')).getroot()
            w,h=map(float,svg.attrib['viewBox'].split()[2:])
            with Image.open(base.with_suffix('.png')) as im:
                self.assertAlmostEqual(w/h,im.width/im.height,places=2)
                im.verify()
        nb=json.loads((ROOT/'Chapter_4/structure-of-the-atom.ipynb').read_text())
        source='\n'.join(''.join(c['source']) for c in nb['cells'])
        self.assertIn('src="hydrogen_spectrum.gif"',source)
        self.assertIn(':name: hydrogen-energy-fig',source)
        self.assertNotIn('F07-hydrogen-',source)

if __name__=='__main__':unittest.main()
