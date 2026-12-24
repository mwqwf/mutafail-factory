# -*- coding: utf-8 -*-
"""اختبارات إصلاح موضع في فيلم مكتمل (tools/film_patch.py)."""
import subprocess as sp
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import film_patch as f  # noqa: E402

PATCH = {"id": "X", "from": 60, "to": 70, "dissolve": 10, "pre": 20, "post": 20}


class Numbers(unittest.TestCase):
    def test_stretch_covers_and_starts_at_normal_speed(self):
        p = f.stretch(40, 60)
        self.assertEqual(len(p), 60)
        self.assertEqual(p[0], 0)
        self.assertAlmostEqual(p[-1], 39, places=3)
        self.assertGreater(p[1], 0.95)
        self.assertTrue(all(b >= a for a, b in zip(p, p[1:])))

    def test_refuses_source_too_short_or_overlap(self):
        with self.assertRaises(ValueError):
            f.stretch(10, 40)
        with self.assertRaises(ValueError):
            f.check([PATCH, dict(PATCH, id="Y", **{"from": 85, "to": 95})], 200)
        with self.assertRaises(ValueError):
            f.check([PATCH], 80)


    def test_short_shot_holds_only_where_the_dissolve_hides_it(self):
        p = f.stretch(12, 29, 7)
        self.assertEqual((len(p), p[0], p[-1]), (29, 0, 11))
        self.assertTrue(all(b >= a for a, b in zip(p, p[1:])))
        with self.assertRaises(ValueError):
            f.stretch(12, 29)


class Film(unittest.TestCase):
    def test_two_places_in_one_segment(self):
        import numpy as np
        with tempfile.TemporaryDirectory() as d:
            src, out = d + "/a.mp4", d + "/b.mp4"
            sp.run([f.FF, "-v", "error", "-f", "lavfi", "-i", "color=c=0x404040:s=320x180:r=25:d=6", "-f", "lavfi", "-i",
                    "sine=f=300:d=6", "-vf", "drawbox=c=white:t=fill:enable='between(n,60,69)+between(n,95,104)'", "-c:v", "libx264",
                    "-g", "30", "-pix_fmt", "yuv420p", "-c:a", "aac", src], check=True)
            f.run(src, [dict(PATCH, post=8, pre=12), dict(PATCH, id="Y", pre=12, post=12, **{"from": 95, "to": 105})], out, review=True)
            b = np.frombuffer(sp.run([f.FF, "-v", "error", "-i", out, "-f", "rawvideo", "-pix_fmt", "gray", "-"], check=True,
                                     capture_output=True).stdout, np.uint8)
            self.assertEqual(len(b), 150 * 180 * 320)
            self.assertLess(b.max(), 90)

    def test_replaces_only_the_bad_frames(self):
        import numpy as np
        with tempfile.TemporaryDirectory() as d:
            src, out = d + "/a.mp4", d + "/b.mp4"
            # رمادي ثابت، وإطارات العيب 60–69 بيضاء
            sp.run([f.FF, "-v", "error", "-f", "lavfi", "-i", "color=c=0x404040:s=320x180:r=25:d=6", "-f", "lavfi", "-i",
                    "sine=f=300:d=6", "-vf", "drawbox=c=white:t=fill:enable='between(n,60,69)'", "-c:v", "libx264", "-g", "13",
                    "-bf", "2", "-pix_fmt", "yuv420p", "-c:a", "aac", src], check=True)
            f.run(src, [PATCH], out, review=True)
            get = lambda p: np.frombuffer(sp.run([f.FF, "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "gray", "-"], check=True,
                                                 capture_output=True).stdout, np.uint8).reshape(-1, 180, 320)
            a, b = get(src), get(out)
            self.assertEqual(len(a), len(b))
            self.assertGreater(a[65].mean(), 200)
            self.assertLess(b.max(), 90)
            self.assertTrue((a[:39] == b[:39]).all() and (a[104:] == b[104:]).all())


if __name__ == "__main__":
    unittest.main()
