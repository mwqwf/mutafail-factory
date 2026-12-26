# -*- coding: utf-8 -*-
"""بوابة بناء الريل القصصي: تقبل بناءً سليماً، وترفض كل عيب بمفرده."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reel_story_gate as g  # noqa: E402

REEL = dict(id="r1", story=dict(hero="رجل", wants="النجاة", question="هل ينجو؟", answer="r1_9", share="r1_10"))


def blocks():
    out = [dict(id=f"r1_{i}", text="كلمة " * 10) for i in range(1, 11)]
    for i in (2, 5, 8):
        out[i]["speaker"] = "hero"
    return out


class StoryGate(unittest.TestCase):
    def bad(self, change=None, reel=None):
        b = blocks()
        if change:
            change(b)
        return " ".join(g.check(reel or REEL, b))

    def test_good(self):
        self.assertEqual(self.bad(), "")

    def test_little_dialogue(self):
        self.assertIn("الحوار", self.bad(lambda b: [x.pop("speaker", None) for x in b[3:]]))

    def test_quoted_by_narrator_counts(self):
        """كلام منقول يقوله الراوي (كلام النبي ﷺ أو امرأة) حوار، وإن لم يكن بصوت مستقل."""
        self.assertEqual(self.bad(lambda b: [x.update(quoted=bool(x.pop("speaker", None))) for x in b]), "")

    def test_openings_and_begging(self):
        self.assertIn("ابدأ من داخل الحدث", self.bad(lambda b: b[0].update(text="هَلْ تَعْلَمُ أن رجلاً نجا؟")))
        self.assertIn("لا طلب تفاعل", self.bad(lambda b: b[4].update(text="اِشْتَرِكْ " * 10)))
        self.assertIn("الجملة الأولى", self.bad(lambda b: b[0].update(text="كلمة " * 15)))

    def test_early_answer_and_missing_card(self):
        r = copy.deepcopy(REEL)
        r["story"].update(answer="r1_4", share="r1_5")
        self.assertIn("الجواب عند", self.bad(reel=r))
        self.assertIn("ليست في الختام", self.bad(reel=r))
        r["story"]["wants"] = ""
        self.assertIn("ينقصها wants", self.bad(reel=r))

    def test_length(self):
        self.assertIn("النطاق", self.bad(lambda b: [x.update(text="كلمة") for x in b]))


if __name__ == "__main__":
    unittest.main()
