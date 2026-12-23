# -*- coding: utf-8 -*-
"""تعريض كل صورة قبل التدريج: الداكن يُقرأ، والمضيء لا يحترق، ولقطات الصورة الواحدة بجدول واحد."""
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

import look
import media4k_guard
import rehearsal


def night(seed=0):
    r = np.random.default_rng(seed)
    return np.clip(r.normal(0.14, 0.09, (68, 120)), 0, 0.6)


class T(unittest.TestCase):
    def test_night_becomes_readable(self):
        g = night()
        y = look.exposure_lut(g)[(g * 255).astype(int)] / 255.0
        self.assertGreater(y.mean(), 0.25)
        self.assertGreater(y.std(), g.std() * 1.3)

    def test_bright_picture_keeps_its_light(self):
        g = np.clip(np.random.default_rng(1).normal(0.5, 0.22, (68, 120)), 0, 1)
        y = look.exposure_lut(g)[(g * 255).astype(int)] / 255.0
        self.assertLess(abs(y.mean() - g.mean()), 0.05)

    def test_curve_never_goes_back(self):
        self.assertTrue((np.diff(look.exposure_lut(night(2)).astype(int)) >= 0).all())

    def test_same_picture_same_light(self):
        with tempfile.TemporaryDirectory() as t:
            for i, v in enumerate((30, 60)):
                Image.new("RGB", (64, 36), (v, v, v)).save(Path(t) / ("%d.png" % i))
            a, b = look.exposures([Path(t) / "0.png", Path(t) / "1.png"], ["I1", "I1"])
            self.assertIs(a, b)

    def test_rehearsal_placeholder_passes_tv_light(self):
        with tempfile.TemporaryDirectory() as t:
            s = []
            for k in ("I01", "I02", "I03"):
                rehearsal.pattern(k, Path(t) / (k + ".jpg"), (960, 540))
                g = np.asarray(Image.open(Path(t) / (k + ".jpg")).convert("L").resize((480, 270))) / 255.0
                s.append((g.mean(), g.std()))
            self.assertEqual(media4k_guard.evaluate_luma(s), [])


if __name__ == "__main__":
    unittest.main()
