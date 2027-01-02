# -*- coding: utf-8 -*-
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brand_font
import caption_split as c
import reel_rules_gate as g
import soundza_fetch as z

try:
    import numpy as np
    import scipy  # noqa: F401
    import voice_first as vf
except ImportError:
    vf = None


class Captions(unittest.TestCase):
    def test_three_words_and_no_loss(self):
        for t in ("ثم صاحوا صيحة رجل واحد", "أيام صلاح الدين رحمه الله!", "قال عبد الله بن عمر رضي الله عنهما", "فلما جاء يوم الجمعة"):
            parts = c.split(t)
            self.assertEqual(" ".join(parts), t)
            self.assertFalse(any(map(c.too_long, parts)), parts)
        self.assertIn("رحمه الله!", c.split("أيام صلاح الدين رحمه الله!"))
        self.assertIn("رضي الله عنهما", c.split("قال عبد الله بن عمر رضي الله عنهما"))

    def test_tawhid_is_never_cut(self):
        for t in ("أشهد أن لا إله إلا الله وحده", "لا إله إلا الله!", "ولا إله إلا الله والله أكبر"):
            self.assertTrue(any("لا إله إلا الله" in p for p in c.split(t)), c.split(t))
            self.assertFalse(any(map(c.too_long, c.split(t))))
        self.assertTrue(c.too_long("حتى كاد يلتصق بالسور"))

    def test_font_files(self):
        for r in brand_font.WEIGHT:
            self.assertTrue(Path(brand_font.path(r)[0]).exists())


@unittest.skipIf(vf is None, "بلا numpy أو scipy")
class Audible(unittest.TestCase):
    def setUp(self):
        r = np.random.default_rng(1)
        t = np.arange(48000 * 6) / 48000
        self.v = (r.normal(0, .12, len(t)) * (np.sin(2 * np.pi * .8 * t) > -.3)).astype(np.float32)
        self.o = np.zeros_like(self.v)
        self.o[48000 * 2:48000 * 3] = (.1 * np.sin(2 * np.pi * 80 * t[:48000])).astype(np.float32)
        self.hits = [(2.0, 3.0, "دوي")]

    def test_silent_effect_is_refused(self):
        self.assertTrue(vf.absent(self.v, self.o * .01, self.hits))
        self.assertTrue(vf.absent(self.v, self.o, []))

    def test_cleared_effect_stays_audible(self):
        x = vf.clear(self.v, self.o)
        self.assertFalse([e for e in vf.absent(self.v, x, self.hits) if "لا يُسمع" in e])
        self.assertFalse(vf.gate(self.v, x))

    def test_same_limits(self):
        self.assertEqual((g.HIT_MIN, g.ALL_MIN, g.GAP_MAX, g.WORDS), (vf.HIT_MIN, vf.ALL_MIN, vf.GAP_MAX, c.MAX))


class Gate(unittest.TestCase):
    def test_only_factory_output_passes(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); (p / "fb").mkdir(); f = p / "fb" / "a.mp4"; f.write_bytes(b"x")
            (p / "publish.json").write_text(json.dumps(dict(reels=[dict(id="a", file="a.mp4")])))
            self.assertTrue(g.problems(p, p / "fb"))                      # بلا قياس
            ok = dict(hits=[-8.0], all=-14.0, gap=5.0, caption_words=3, sha256=[g.sha(f)])
            save = lambda **k: (p / "a.timeline.json").write_text(json.dumps(dict(rules=dict(ok, **k))))  # noqa: E731
            save(); self.assertEqual(g.problems(p, p / "fb"), [])
            for k in (dict(hits=[]), dict(all=-21.0), dict(caption_words=5), dict(sha256=["0"]), dict(gap=12.0)):
                save(**k); self.assertTrue(g.problems(p, p / "fb"), k)


class Soundza(unittest.TestCase):
    def test_reject(self):
        s = dict(title="Sword Clash 4", description="Two metallic blades collide.", tags=["sword"], duration=.9, type="sound_effect")
        self.assertIsNone(z.reject(s, "صليل"))
        for k in (dict(type="music"), dict(bpm=90), dict(duration=40), dict(description="A woman shouts as swords clash"), dict(title="Door"), dict(ai_generated=True)):
            x = dict(s, **k)
            if k.get("title"):
                x.update(description="", tags=[])
            self.assertTrue(z.reject(x, "صليل"), k)
