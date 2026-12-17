# -*- coding: utf-8 -*-
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from datetime import datetime
from zoneinfo import ZoneInfo

import meta_gate as g

ALG = ZoneInfo("Africa/Algiers")


def pub(**kw):
    base = {
        "film": {
            "title": "«لفّوا رأسي بثوب!» قالها قائد الروم أمام جيش خالد بن الوليد",
            "description": (
                "قصة خالد بن الوليد في معركة أجنادين.\n"
                "قائد الروم يطلب أن يُلفّ رأسه بثوب.\n\n"
                "{CHAPTERS}\n\n"
                "المصادر: الواقدي وابن عساكر.\n"
            ),
        },
        "publishAt": "2027-01-20T16:30:00Z",  # 17:30 الجزائر، بعد قرار المراجعة
        "reels": [
            {"file": "r1.mp4", "publishAt": "2027-01-20T18:00:00Z"},
            {"file": "r2.mp4", "publishAt": "2027-01-25T18:00:00Z"},
        ],
    }
    # shallow merge for tests
    for k, v in kw.items():
        if k == "film" and isinstance(v, dict):
            base["film"] = {**base["film"], **v}
        else:
            base[k] = v
    return base


class MetaGateTests(unittest.TestCase):
    def test_good_payload_passes(self):
        errs, _ = g.check_pub(pub())
        self.assertEqual(errs, [])

    def test_title_without_search_term_fails(self):
        errs, _ = g.check_pub(pub(film={"title": "لفّوا رأسي بثوب! قالها القائد أمام الجيش"}))
        self.assertTrue(any("العنوان بلا لفظ" in e for e in errs), errs)

    def test_description_head_without_search_fails(self):
        errs, _ = g.check_pub(pub(film={"description": "ليلة باردة في المعسكر.\nرجل ينظر إلى الأفق.\n\n{CHAPTERS}\n\nالمصادر: الطبري.\n"}))
        self.assertTrue(any("السطران الأوّلان" in e for e in errs), errs)

    def test_missing_sources_fails(self):
        errs, _ = g.check_pub(pub(film={"description": "قصة خالد بن الوليد في أجنادين.\nمعركة فاصلة.\n\n{CHAPTERS}\n"}))
        self.assertTrue(any("بلا قائمة مصادر" in e for e in errs), errs)

    def test_publish_slot_outside_fails(self):
        # 16:00 الجزائر = 15:00Z
        errs, _ = g.check_pub(pub(publishAt="2027-01-20T15:00:00Z"))
        self.assertTrue(any("خارج الفترة الافتراضية" in e for e in errs), errs)

    def test_slot_at_2100_passes(self):
        # 21:00 الجزائر = 20:00Z
        errs, _ = g.check_pub(pub(publishAt="2027-01-20T20:00:00Z", reels=[
            {"file": "r1.mp4", "publishAt": "2027-01-21T16:30:00Z"},
        ]))
        self.assertEqual(errs, [])

    def test_short_before_review_decision_fails(self):
        errs, _ = g.check_pub(pub(reels=[{"file": "r1.mp4", "publishAt": "2027-01-09T18:00:00Z"}]))
        self.assertTrue(any("قبل قرار مراجعة" in e for e in errs), errs)
        errs, _ = g.check_pub(pub(publishAt="2026-12-20T16:30:00Z",
                                  reels=[{"file": "r1.mp4"}]))
        self.assertTrue(any("لا شورت قبل القرار" in e for e in errs), errs)

    def test_short_timing_after_review_has_no_next_day_rule(self):
        # في يوم الفيلم نفسه وبعد خمسة أيام: لا افتراض «اليوم التالي» بعد القرار
        errs, warns = g.check_pub(pub())
        self.assertEqual(errs, [])
        self.assertFalse(any("اليوم التالي" in w for w in warns), warns)

    def test_parse_z_to_algiers(self):
        dt = g.parse_when("2027-01-20T16:30:00Z")
        self.assertEqual(dt.tzinfo, ALG)
        self.assertEqual(dt.hour, 17)
        self.assertEqual(dt.minute, 30)
        self.assertTrue(g.in_slot(dt))

    def test_description_future_promise_fails(self):
        errs, _ = g.check_pub(pub(film={"description": (
            "قصة خالد بن الوليد في معركة أجنادين.\n"
            "الحلقة القادمة عن الرَّدَغة.\n\n"
            "{CHAPTERS}\n\n"
            "المصادر: الواقدي.\n"
        )}))
        self.assertTrue(any("وعد بفيلم" in e and "الوصف" in e for e in errs), errs)

    def test_end_screen_owner_rule_passes_all_forms(self):
        # قاعدة المالك 2026-12-17: اشتراك + الأفضل للمشاهد فقط، بكل صيغ التمثيل
        for plan in (
            {"elements": [{"type": "video", "style": "best_for_viewer"}, {"type": "subscribe"}]},
            ["subscribe", "best_for_viewer"],
            {"subscribe": True, "best_for_viewer": True},
            "اشتراك + الأفضل للمشاهد",
            "subscribe + best for viewer",
        ):
            errs, _ = g.check_pub(pub(end_screen=plan))
            self.assertEqual(errs, [], (plan, errs))

    def test_end_screen_playlist_or_specific_video_fails(self):
        for plan, needle in (
            ({"elements": [{"type": "subscribe"}, {"type": "playlist"}]}, "قائمة سلسلة"),
            (["subscribe", "best_for_viewer", "playlist"], "قائمة سلسلة"),
            ({"subscribe": True, "video_id": "abc123"}, "فيديو محدد"),
            ("اشتراك + فيديو اليرموك", "فيديو محدد"),
        ):
            errs, _ = g.check_pub(pub(end_screen=plan))
            self.assertTrue(any(needle in e for e in errs), (plan, errs))

    def test_end_screen_missing_element_fails(self):
        for plan, needle in (
            (["best_for_viewer"], "بلا عنصر اشتراك"),
            ({"subscribe": True}, "الأفضل للمشاهد"),
            ("بدون اشتراك + الأفضل للمشاهد", "بلا عنصر اشتراك"),
            ([], "بلا عنصر اشتراك"),
        ):
            errs, _ = g.check_pub(pub(end_screen=plan))
            self.assertTrue(any(needle in e for e in errs), (plan, errs))

    def test_search_term_from_topic_not_khalid(self):
        p = pub(
            film={
                "title": "ليلة سقط فيها حصن الشوبك أمام جيش صلاح الدين",
                "description": "حصن الشوبك على طريق الحجاز.\nصلاح الدين يحاصر الحصن.\n\n{CH}\n\nالمصادر: ابن الأثير.\n".replace("{CH}", "{CHAPTERS}"),
                "topic": "حصن الشوبك",
                "hero": "صلاح الدين الأيوبي",
                "theatre": "الأردن",
            },
            reels=[],
        )
        errs, _ = g.check_pub(p)
        self.assertEqual(errs, [], errs)
        # بلا موضوع صريح لا يكفي لفظ غير معروف
        p2 = pub(film={"title": "ليلة سقط فيها حصن الشوبك", "description": p["film"]["description"]}, reels=[])
        errs, _ = g.check_pub(p2)
        self.assertTrue(any("العنوان بلا لفظ" in e for e in errs), errs)


if __name__ == "__main__":
    unittest.main()
