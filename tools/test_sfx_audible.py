import unittest

import numpy as np

import sfx_audible as sa
import voice_first as vf

SR = 48000


def scene(level):
    """كلام 12 ث (ضجيج متقطع في نطاق الكلام) وثلاث ضربات بمستوى level."""
    r = np.random.default_rng(1)
    t = np.arange(12 * SR) / SR
    voice = (r.normal(0, 0.12, len(t)) * (np.sin(2 * np.pi * 3 * t) > -0.3)).astype(np.float32)
    stem = np.zeros(len(t), np.float32)
    for at in (1, 5, 9):
        stem[at * SR:at * SR + SR] = r.normal(0, level, SR)
    hits = sa.windows([{"id": "c%d" % k, "t": float(at)} for k, at in enumerate((1, 5, 9))], 12.0)
    return voice, stem, np.zeros_like(stem), hits


class Audible(unittest.TestCase):
    def test_quiet_hits_are_named(self):
        v, s, b, h = scene(0.002)
        self.assertEqual(3, len(sa.hits_missing(v, vf.clear(v, s, SR)[:len(v)], h)))

    def test_lift_makes_them_heard(self):
        v, s, b, h = scene(0.006)
        x, up = sa.lift(v, s, b, h)
        self.assertEqual([], sa.hits_missing(v, x, h))
        self.assertTrue((up > 0).all() and (up <= sa.MAX_UP).all())

    def test_loud_hits_are_not_raised(self):
        v, s, b, h = scene(0.3)
        self.assertEqual(0, sa.lift(v, s, b, h)[1].max())

    def test_silent_source_cannot_be_hidden(self):
        v, s, b, h = scene(0.0)
        self.assertEqual(3, len(sa.hits_missing(v, sa.lift(v, s, b, h)[0], h)))


if __name__ == "__main__":
    unittest.main()
