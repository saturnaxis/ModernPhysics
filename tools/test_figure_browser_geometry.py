"""Regression fixture for hosted F05 failure and strict geometry checks."""
import unittest
from figure_browser_geometry import assert_geometry

class GeometryTests(unittest.TestCase):
    def setUp(self):
        self.g = dict(loaded=True, alt='figure', w=806.40625, h=434.21875,
                      left=337.59375, right=1144, pl=337.59375, pr=1144,
                      outerWidth=822.40625, nw=874, nh=470, viewport=1440, vh=900)

    def test_hosted_content_box(self):
        assert_geometry(self.g, wide=True)
        self.assertGreater(abs(self.g['w']-min(self.g['outerWidth'],900)), 3)

    def test_reject_undersize(self):
        with self.assertRaises(AssertionError):
            assert_geometry(dict(self.g,w=790,h=790*470/874,left=345.796875,right=1135.796875),wide=True)

    def test_reject_off_center(self):
        g=dict(self.g,pl=330,pr=1152,w=900,h=900*470/874,left=330,right=1230)
        with self.assertRaises(AssertionError): assert_geometry(g,wide=True)
        g=dict(self.g,pl=300,pr=1300,w=900,h=900*470/874,left=310,right=1210)
        with self.assertRaises(AssertionError): assert_geometry(g,wide=True)

    def test_reject_distortion(self):
        with self.assertRaises(AssertionError): assert_geometry(dict(self.g,h=400),wide=True)

    def test_reject_viewport_overflow(self):
        with self.assertRaises(AssertionError): assert_geometry(dict(self.g,viewport=1100),wide=True)

    def test_intrinsic_and_height_limits(self):
        assert_geometry(dict(self.g,w=874,h=470,pl=100,pr=1300,left=263,right=1137))
        w=300*874/470
        assert_geometry(dict(self.g,w=w,h=300,pl=100,pr=1300,left=700-w/2,right=700+w/2,vh=500))

if __name__=='__main__': unittest.main()
