# -*- coding: utf-8 -*-
"""مؤثرات الريلز على فعلها وكلمتها، وما خالف اسمه أو كلامه يوقف (أمر المالك 2026-12-24)."""
import json
import unittest

import numpy as np

import reel_sfx as g
import sfx_sounds
import sfx_cues

BLOCKS = {"b1": dict(id="b1", text="فَلَمَّا اقْتَرَبَ عَثَرَتْ فَرَسُهُ، فَسَقَطَ!", imgs=["x"]),
          "b2": dict(id="b2", text="ثُمَّ عَادَ وَحِيدًا إِلَى بَيْتِهِ.", imgs=["x", "y"])}
REELS = [dict(id="r", blocks=["b1", "b2"])]
BED = dict(sound="ريح_خفيفة", loop=True, db=-20)


def sheet(*cues, **images):
    return dict(v=2, images={"x": [BED, *cues], "y": [BED], **images})


def run(sh, shots=((0.0, 1.0), (0.0, 1.0))):
    a = np.full(3 * g.SR, 0.2, np.float32)
    a[g.SR:2 * g.SR] = 0                                             # سكتة ثانية كاملة في وسط الكلام
    tl = dict(total=6.5, spans=[["x", 0.0, 4.5], ["y", 4.5, 6.5]])
    return g.place(tl, [(0.0, a), (3.2, a)], REELS[0], BLOCKS, sh, list(shots))


class ReelSfx(unittest.TestCase):
    def bad(self, sh):
        return " ".join(g.sheet_errors(sh, BLOCKS, REELS))

    def test_old_sheet_and_unplaced_hit_stop(self):
        self.assertIn("قديمة", self.bad({"x": []}))
        self.assertIn("بلا موضع", self.bad(sheet(dict(sound="سقوط_جسد", db=-8))))
        self.assertIn("بلا موضع", self.bad(sheet(dict(sound="سقوط_جسد", db=-8, see=1.0))))
        self.assertIn("ليست في كلام", self.bad(sheet(dict(sound="سقوط_جسد", db=-8, word="البحر"))))
        self.assertEqual(self.bad(sheet(dict(sound="سقوط_جسد", db=-8, word="فَسَقَطَ"))), "")

    def test_shout_needs_spoken_reason(self):
        self.assertIn("لا يدلّ", self.bad(sheet(dict(sound="صياح_رجال", db=-12, see=0.5, what="رجال يجرّون السفينة"))))
        self.assertEqual(self.bad(sheet(dict(sound="صهيل", db=-12, see=0.5, what="ترفع الفرس رأسها"))), "")

    def test_word_hit_follows_speech_and_pause(self):
        ev, bad = run(sheet(dict(sound="سقوط_جسد", db=-8, word="فَسَقَطَ")))
        t = [e["t"] for e in ev if not e.get("loop")]
        self.assertEqual((bad, len(t)), ([], 1))
        self.assertTrue(2.3 < t[0] < 3.0, t)

    def test_seen_hit_moves_with_clip_start_and_slowdown(self):
        c = dict(sound="صهيل", db=-12, see=2.0, what="ترفع الفرس رأسها")
        ev, bad = run(sheet(c), ((1.0, 1.2), None))
        self.assertEqual(bad, [])
        self.assertAlmostEqual(next(e["t"] for e in ev if not e.get("loop")), 1.2, 2)
        self.assertTrue(run(sheet(c), ((3.0, 1.0), None))[1])       # الفعل قبل الجزء المستعمل: لا يُسمع، فيوقف
        self.assertTrue(run(sheet(c), (None, None))[1])             # صورة ثابتة لا فعل فيها

    def test_loud_sound_is_silent_when_the_words_move_on(self):
        self.assertTrue(run(sheet(dict(sound="صهيل", db=-12, see=4.2, what="تلتفت إلى الخلف")))[1])        # عند 4.2 ث الكلام عن البيت
        self.assertEqual(run(sheet(dict(sound="صهيل", db=-12, see=4.2, what="ترفع الفرس رأسها")))[1], [])   # والفرس تصهل أمام العين
        self.assertIn("لا يدلّ", self.bad(sheet(dict(sound="صياح_رجال", db=-12, see=0.5, what="رجال في قتال يصيحون"))))

    def test_library_has_no_file_that_sounds_like_something_else(self):
        self.assertEqual([e for e in sfx_sounds.check() if "غير ما يُسمع" in e], [])
        self.assertIn("بشر", sfx_sounds.misheard("موج", {"expected": .8, "top": [["Waves, surf", .8], ["Speech", .28]]}))
        self.assertIn("أوضح", sfx_sounds.misheard("حفر_تراب", {"expected": .16, "top": [["Cap gun", .73]]}))
        self.assertIsNone(sfx_sounds.misheard("همهمة_جموع", {"expected": .9, "top": [["Speech", .9]]}))

    def test_film_visual_hit_needs_what_was_seen(self):
        cue = {"id": "c", "event": "neigh", "visual": "فرس ترفع رأسها"}
        self.assertTrue(sfx_cues.seen_errors({"cues": [cue]}))
        self.assertFalse(sfx_cues.seen_errors({"cues": [dict(cue, seen="عند 1.4 ث ترفع رأسها")]}))
        self.assertFalse(sfx_cues.seen_errors({"cues": [dict(cue, anchor="فرسه")]}))


if __name__ == "__main__":
    unittest.main()
