# -*- coding: utf-8 -*-
"""الكلام أولاً، وسرعة الصوت (أمر المالك 2026-12-29)."""
import json
import os
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice_first as vf  # noqa: E402
import voice_tempo  # noqa: E402

SR = 48000


def scene():
    """كلام مصنوع (3 ث كلام، 2 ث وقفة، 3 ث كلام) ومؤثّر عريض النطاق يغطيه."""
    r = np.random.default_rng(1)
    t = np.arange(8 * SR) / SR
    v = r.normal(0, .1, len(t)) * (0.55 + 0.45 * np.sin(2 * np.pi * 4 * t))
    v[3 * SR:5 * SR] = 0
    return v.astype(np.float32), r.normal(0, .05, len(t)).astype(np.float32)


class Clear(unittest.TestCase):
    def test_masking_removed_pause_kept(self):
        v, o = scene()
        self.assertTrue(vf.gate(v, o, SR))
        c = vf.clear(v, o, SR)
        m = [z for z in vf.measure(v, c, SR).values() if isinstance(z, dict)]   # ضجيج دائم بقوة الكلام: أقسى من أي ورقة إشارات
        self.assertTrue(all(z["near"] <= vf.SHARE_MAX and z["median"] >= 13 for z in m), m)
        self.assertEqual(len(c), len(o))
        p = slice(int(3.6 * SR), int(4.6 * SR))
        self.assertGreater(np.sqrt((c[p] ** 2).mean()), 0.8 * np.sqrt((o[p] ** 2).mean()))     # الوقفة موضع المؤثّر

    def test_quiet_effect_untouched_under_speech(self):
        v, o = scene()
        o = o * 0.01
        c = vf.clear(v, o, SR)
        s = slice(SR, 2 * SR)
        self.assertLess(np.abs(c[s] - o[s]).max(), 1e-4)

    def test_silent_voice_passthrough(self):
        _, o = scene()
        np.testing.assert_array_equal(vf.clear(np.zeros_like(o), o, SR), o)

    def test_block_seams(self):                              # فوق 60 ث يُعالَج على قطع: لا طقطقة عند الوصل
        v, o = scene()
        v, o = np.tile(v, 9), np.tile(o * .01, 9)
        self.assertLess(np.abs(vf._clear(v, o, SR, -200.0) - vf.clear(v, o, SR)).max(), 0.02)


class Tempo(unittest.TestCase):
    def proj(self, **k):
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "publish.json"), "w") as f:
            json.dump(k, f)
        return d

    def test_values(self):
        self.assertEqual(voice_tempo.of(self.proj()), 1.05)              # الأفلام السابقة لا يتغير توقيتها
        self.assertEqual(voice_tempo.of(self.proj(voice_tempo=1.0)), 1.0)
        for bad in (0.92, 1.3):
            with self.assertRaises(SystemExit):
                voice_tempo.of(self.proj(voice_tempo=bad))

    def test_chain(self):
        self.assertEqual(voice_tempo.chain(self.proj()), "atempo=1.05,adeclick,dynaudnorm")
        self.assertEqual(voice_tempo.chain(self.proj(voice_tempo=1)), "adeclick,dynaudnorm")
        self.assertEqual(voice_tempo.chain(self.proj(voice_tempo=1), "atempo=1.05,adeclick,highpass=f=70"), "adeclick,highpass=f=70")
        with self.assertRaises(SystemExit):
            voice_tempo.chain(self.proj(), "atempo=1.05,adeclick,aecho=0.8:0.9:60:0.3")


if __name__ == "__main__":
    unittest.main()
