"""Verify the F05 trajectory refinement without weakening the original gates."""
import hashlib
import json
from pathlib import Path
import unittest
import numpy as np
from PIL import Image
import generate_differential_scattering as original
import generate_f05_trajectory as revised

ROOT=Path(__file__).resolve().parents[1]

class F05Trajectory(unittest.TestCase):
    def test_unchanged_geometry(self):
        for name in ('B','DB','THETA','DTHETA','R','TILT'):
            self.assertEqual(getattr(original,name),getattr(revised,name))
        angles=np.linspace(original.THETA,original.THETA+original.DTHETA,31)
        phi=np.linspace(0,2*np.pi,31)
        np.testing.assert_array_equal(original.project(original.ring(angles,phi)),revised.project(revised.ring(angles,phi)))
        base=ROOT/'Design/candidates/rutherford'
        with Image.open(base/'F05-differential-scattering.png') as a, Image.open(base/'F05-differential-scattering-v1.3.06.05.01.png') as b:
            self.assertEqual(a.size,b.size)
            # Left panel, including its title and differential area, is exactly unchanged.
            box=(0,0,int(a.width*.47),a.height)
            np.testing.assert_array_equal(np.asarray(a.crop(box)),np.asarray(b.crop(box)))

    def test_physical_trajectory(self):
        m=revised.MODEL
        b=revised.B_EXAMPLE
        self.assertLess(original.B,b)
        self.assertLess(b,original.B+original.DB)
        xyz,vel=revised.example_trajectory()
        physical=xyz[:,:2]*revised.DETECTOR_RADIUS/revised.R
        radius=np.linalg.norm(physical,axis=1)
        np.testing.assert_allclose(.5*m.mass*np.sum(vel**2,axis=1)+m.coupling/radius,m.energy,atol=1e-12)
        np.testing.assert_allclose(m.mass*(physical[:,0]*vel[:,1]-physical[:,1]*vel[:,0]),-m.mass*m.speed*b,atol=1e-12)
        self.assertAlmostEqual(np.linalg.norm(xyz[-1]),revised.R)
        self.assertGreater(radius[0],revised.DETECTOR_RADIUS)
        self.assertGreater(vel[0,0],0)
        self.assertGreater(vel[-1,1],0)
        self.assertLess(abs(radius.min()-m.closest(b)),2e-5)
        exit_angle=np.arctan2(xyz[-1,1],xyz[-1,0])
        for angle in (exit_angle,m.angle(b)):
            self.assertLess(original.THETA,angle)
            self.assertLess(angle,original.THETA+original.DTHETA)
        # Actual finite-radius hit is not conflated with the asymptotic angle.
        self.assertGreater(exit_angle,m.angle(b))

    def test_candidate_registry(self):
        manifest=json.loads((ROOT/'Design/CHAPTER04_F05_TRAJECTORY_CANDIDATE.json').read_text())
        self.assertEqual(manifest['status'],'trajectory-revision-pending-author-acceptance')
        for name,expected in manifest['sha256'].items():
            self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),expected,name)
        self.assertEqual(len(manifest['previous_author_approved_criteria']),4)
        self.assertFalse(manifest['integrated'])

if __name__=='__main__':
    unittest.main()
