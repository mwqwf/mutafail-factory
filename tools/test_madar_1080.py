# -*- coding: utf-8 -*-
"""اختبار حصر قناع مدار في مستطيل (بلا مدار ولا شبكة)."""
import argparse
import unittest

import numpy as np

import madar_1080 as M


class RegionTest(unittest.TestCase):
    def test_limit_zeroes_outside(self):
        out = M.limit(np.ones((10, 20), dtype=np.uint8), [(0.5, 0.0, 1.0, 0.5)])
        self.assertEqual(int(out.sum()), 50)
        self.assertEqual(int(out[:, :10].sum()) + int(out[5:].sum()), 0)

    def test_two_regions_add_up(self):
        out = M.limit(np.ones((10, 20), dtype=bool), [(0, 0, 0.5, 0.5), (0.5, 0.5, 1, 1)])
        self.assertEqual(int(out.sum()), 100)

    def test_bad_region_refused(self):
        for bad in ("0.5,0,0.2,1", "0,0,1", "0,0,1,1.2"):
            with self.assertRaises(argparse.ArgumentTypeError):
                M.parse_region(bad)


if __name__ == "__main__":
    unittest.main()
