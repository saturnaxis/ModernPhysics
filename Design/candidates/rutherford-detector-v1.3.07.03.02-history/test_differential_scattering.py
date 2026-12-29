"""Verify F05 candidate geometry, differential limit and candidate provenance."""
import hashlib
import json
import math
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
from generate_differential_scattering import B, DB, MODEL, THETA, DTHETA, R, TILT, ring, project

ROOT=Path(__file__).resolve().parents[1]

class DifferentialGeometry(unittest.TestCase):
    def test_boundary_mapping(self):
        self.assertGreater(DTHETA,0)
        self.assertAlmostEqual(MODEL.angle(B),THETA+DTHETA)
        self.assertAlmostEqual(MODEL.angle(B+DB),THETA)
        for theta in (THETA,THETA+DTHETA):
            self.assertAlmostEqual(MODEL.a/math.tan(theta/2),B+DB if theta==THETA else B)

    def test_detector_ring(self):
        phi=np.linspace(0,2*math.pi,721)
        for theta in (THETA, THETA+DTHETA):
            xyz=ring(theta,phi)
            np.testing.assert_allclose(np.linalg.norm(xyz,axis=1),R,atol=1e-12)
            np.testing.assert_allclose(xyz[:,0],R*math.cos(theta),atol=1e-12)
            np.testing.assert_allclose(np.linalg.norm(xyz[:,1:],axis=1),R*math.sin(theta),atol=1e-12)
            projected=project(xyz)
            self.assertAlmostEqual(np.ptp(projected[:,1]),2*R*math.sin(theta))
            self.assertAlmostEqual(np.ptp(projected[:,0]),2*R*math.sin(theta)*math.sin(TILT))
            # Orthographic projection remains inside the projected sphere.
            self.assertLessEqual(np.linalg.norm(projected,axis=1).max(), R+1e-12)

    def test_differential_limit(self):
        for theta in np.deg2rad([5,15,30,60,90,120,150,175]):
            dtheta=1e-6
            b=MODEL.a/math.tan(theta/2)
            inner=MODEL.a/math.tan((theta+dtheta)/2)
            # Exact finite incident area and detector solid angle.
            annulus=math.pi*(b-inner)*(b+inner)
            omega=4*math.pi*math.sin(theta+dtheta/2)*math.sin(dtheta/2)
            predicted=MODEL.a**2/(4*math.sin(theta/2)**4)
            self.assertLess(abs(annulus/omega/predicted-1),3e-5)
            area=R**2*omega
            first_order=2*math.pi*R**2*math.sin(theta)*dtheta
            self.assertLess(abs(area/first_order-1),1e-5)

    def test_candidate_registry(self):
        manifest=json.loads((ROOT/'Design/CHAPTER04_F05_CANDIDATE.json').read_text())
        self.assertEqual(manifest['status'],'candidate-pending-author-acceptance')
        for name,expected in manifest['sha256'].items():
            historical = 'Design/candidates/rutherford/test_differential_scattering-v1.3.06.05.py' if name == 'tools/test_differential_scattering.py' else name
            self.assertEqual(hashlib.sha256((ROOT/historical).read_bytes()).hexdigest(),expected,name)
        base=ROOT/'Design/candidates/rutherford/F05-differential-scattering'
        svg=ET.parse(base.with_suffix('.svg')).getroot()
        width,height=map(float,svg.attrib['viewBox'].split()[2:])
        with Image.open(base.with_suffix('.png')) as im:
            im.verify()
        with Image.open(base.with_suffix('.png')) as im:
            self.assertAlmostEqual(width/height,im.width/im.height,places=2)
        # The original candidate remains archived; the accepted revision is now integrated.
        nb=json.loads((ROOT/'Chapter_4/structure-of-the-atom.ipynb').read_text())
        source='\n'.join(''.join(c['source']) for c in nb['cells'])
        self.assertNotIn('src="particle_deflection.png"',source)
        self.assertEqual(source.count('```{figure} F05-differential-scattering.svg'),1)
        self.assertIn(':name: fraction-scattered-fig',source)

if __name__=='__main__':
    unittest.main()
