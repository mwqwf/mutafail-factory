# -*- coding: utf-8 -*-
"""التحريك الهجين: القريب لا يتشوّه، والسماء لا تجرّ معها ما أمامها، وكل بنود الوصف تعمل."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import numpy as np
    import hybrid_motion as h
except ImportError:
    np = None

BOX = [[.4, .3], [.6, .3], [.6, .9], [.4, .9]]
SKY = [[0, 0], [1, 0], [1, .5], [0, .5]]


@unittest.skipIf(np is None, "numpy أو cv2 غير مثبتة")
class Hybrid(unittest.TestCase):
    def setUp(self):
        self.im = np.random.default_rng(1).integers(60, 200, (270, 480, 3), dtype=np.uint8)
        self.dep = np.zeros((270, 480), np.uint8)
        self.dep[81:243, 192:288] = 255

    def test_every_key_renders(self):
        s = h.Scene(self.im, self.dep, dict(seconds=1, camera=dict(zoom=[1.02, 1.1], par=20, shake=2, gallop=2), flames=[[.1, .1, .05, .1, .2]],
            cloth=[dict(poly=BOX, **{"from": [.5, .3], "to": [.5, .9]})], sway=[dict(poly=BOX, pivot=[.5, .9])], lift=[dict(poly=BOX, by=[0, -9])],
            crowd=[dict(poly=BOX)], water=[dict(poly=SKY, glint=.3)], clouds=[dict(poly=SKY, v=[4, 0])], dust=[dict(at=[.5, .9], r=[.2, .1])],
            motes=[dict(poly=SKY)], rays=[dict(poly=SKY)], movers=[dict(poly=BOX, toward=[.6, .3])]))
        f = s.frame(.5)
        self.assertEqual((f.shape, f.dtype), ((1080, 1920, 3), np.uint8))

    def test_clouds_stay_behind_near_objects(self):
        s = h.Scene(self.im, self.dep, dict(seconds=2, clouds=[dict(poly=SKY, v=[9, 0])]))
        dx, _ = s.field(2)
        self.assertLess(abs(dx[int(s.h * .4), s.w // 2]), .5)
        self.assertGreater(abs(dx[int(s.h * .1), s.w // 8]), 3)


if __name__ == "__main__":
    unittest.main()
