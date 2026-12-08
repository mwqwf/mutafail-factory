"""Independent real-contract regressions for packaging, demand, and reel isolation."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from editorial_selection import check_selection, selection_evidence


def good_selection():
    names = ("إغلاق الطريق الرئيسي", "عودة الشاهد الوحيد", "الرسالة المنتظرة")
    yt = "https://www.youtube.com/watch?v="
    d = {
        "selected_id": "a",
        "candidates": [
            {
                "id": key, "topic": title, "source_url": "https://studio.youtube.com/channel/sample/analytics",
                "observed_at": "2026-12-07", "evidence": f"demand-{key}",
                "measure": {"name": "عمليات بحث", "value": i + 7, "unit": "بحث"},
                "audience": {"status": "unavailable", "detail": "بيانات الجمهور غير متاحة لهذه الفترة"},
                "similar": [
                    {"title": "وصول الشاهد المبكر", "source_url": yt + f"similar-{i}", "observed_at": "2026-12-06",
                     "measure": {"name": "مشاهدات أربعة أيام", "value": 1000 + i, "unit": "مشاهدة"},
                     "evidence": f"similar-{key}"},
                ],
                "conflict": "صلاحية القرار تحت ضغط المهلة", "confrontation": "يحاول البطل إقناع حارس الطريق",
                "prior_films_checked": [{"title": "عودة الشاهد في الفجر", "source_url": yt + ("previous-film" if key == "a" else f"past-{i}")}],
                "non_repeat_reason": "هذا الموضوع يتبع مسار الرسالة دون العودة إلى قصة الفيلم السابق"
            }
            for i, (key, title) in enumerate(zip("abc", names))
        ],
        "comparison": [
            {"candidate_id": key, "why": why}
            for key, why in (("a", "أفضل دليل على البحث في القناة"), ("b", "اهتمام أقل في فترة الرصد"),
                             ("c", "طلب غير ثابت بالمقارنة"))
        ],
        "selection_reason": "يوازن بين الطلب المثبت وتماسك المواجهة المركزية",
    }
    p = {
        "selected_id": "a",
        "concepts": [
            {
                "id": key, "title": name, "asset": f"concept-{key}",
                "focus": focus, "composition": composition,
                "dramatic_element": element, "conflict": "محاولة توصيل الرسالة قبل إغلاق الطريق",
                "phone": {"asset": f"phone-{key}", "observation": "الرمز واضح في المعاينة الصغيرة"},
                "tv": {"asset": f"tv-{key}", "observation": "المواجهة واضحة دون ازدحام التفاصيل"},
                "content_match": "ترتبط بتطور الإغلاق الظاهر في المشهد",
                "important_elements_clear": True, "uncluttered": True,
            }
            for key, name, focus, composition, element in (
                ("a", "هل يصل حامل الرسالة؟", "حامل الرسالة أمام الحارس", "مواجهة من جهتين عند البوابة", "الرسالة المختومة"),
                ("b", "ماذا أغلق الحارس؟", "يد الحارس نحو الباب", "لقطة قريبة للمزلاج", "المفتاح في اليد"),
                ("c", "من أنقذ الرسالة؟", "الشاهد الخارج من الممر", "خط قطري يقود إلى الممر", "علامة الشاهد البارزة"),
            )
        ],
    }
    e = {
        "prior_film": {"id": "previous-film", "title": "سبب إغلاق الطريق", "url": yt + "previous-film",
                       "relationship": "يشرح قرار الحارس السابق الذي تعود إليه خاتمة الفيلم"},
        "transition": "يودع البطل شاهد الطريق ثم يحيل إلى قصة القرار السابق",
        "start_ms": 390000, "end_ms": 420000, "climax_end_ms": 365000,
        "scene_id": "scene-13", "evidence": "end-screen-asset",
    }
    return {"demand": d, "packaging": p, "end_screen": e}


def good_reel():
    return {"reel": {"onset_ms": 1000, "conflict": "رسالة واحدة قبل الإغلاق", "climax_ms": 20000,
                     "climax": "يتلقى الحارس الرسالة", "ending": "تتصل الخاتمة بحركة اليد الافتتاحية",
                     "opening_evidence": "reel-open", "closing_evidence": "reel-close"}}


class EditorialSelectionTests(unittest.TestCase):
    def film(self, x, *, export=False):
        return check_selection(x, 420000, reel=False, export=export)

    def reel(self, x, duration=27000, *, export=True):
        return check_selection(x, duration, reel=True, export=export)

    def test_good_film_without_analytics_forecast_matches_both_stages(self):
        for export in (False, True):
            with self.subTest(export=export):
                self.assertEqual([], self.film(good_selection(), export=export))

    def test_demand_missing_date_unique_candidates_comparison_and_proof(self):
        for case in ("date", "candidate", "comparison", "evidence"):
            with self.subTest(case=case):
                d = good_selection()
                a = d["demand"]
                if case == "date":
                    a["candidates"][0]["observed_at"] = "yesterday"
                elif case == "candidate":
                    a["candidates"][1]["id"] = a["candidates"][0]["id"]
                elif case == "comparison":
                    a["comparison"].pop()
                elif case == "evidence":
                    a["candidates"][1]["similar"][0].pop("evidence")
                self.assertTrue(self.film(d))

    def test_duplicate_visual_concepts_and_missing_device_evidence_refused(self):
        for case in ("same-asset", "same-composition", "missing-tv"):
            with self.subTest(case=case):
                d = good_selection()
                a, b, _ = d["packaging"]["concepts"]
                if case == "same-asset":
                    b["asset"] = a["asset"]
                elif case == "same-composition":
                    for key in ("focus", "composition", "dramatic_element"):
                        b[key] = a[key]
                elif case == "missing-tv":
                    b.pop("tv")
                self.assertTrue(self.film(d, export=True))

    def test_end_screen_never_orphans_previous_film_or_cuts_climax(self):
        for case in ("interrupt-climax", "wrong-video"):
            with self.subTest(case=case):
                d = good_selection()
                if case == "interrupt-climax":
                    d["end_screen"]["start_ms"] = 340000
                else:
                    d["end_screen"]["prior_film"]["id"] = "unrelated"
                self.assertTrue(self.film(d, export=True))

    def test_reel_is_independent_and_opens_within_a_second(self):
        d = good_reel()
        self.assertEqual([], self.reel(d))
        self.assertTrue(self.film(d))
        d["reel"]["onset_ms"] = 1001
        self.assertTrue(self.reel(d))

    def test_soft_reel_target_and_long_reel_requires_review(self):
        for duration in (24000, 29000, 60000):
            with self.subTest(duration=duration):
                self.assertEqual([], self.reel(good_reel(), duration))
        d = good_reel()
        self.assertTrue(self.reel(d, 61000))
        d["reel"].update(long_review={"reason": "مشهد واحد يتطلب إبقاء رد الفعل كاملًا", "evidence": "long-reel-clip"})
        self.assertEqual([], self.reel(d, 61000))
        self.assertIn("long-reel-clip", {i for i, _ in selection_evidence(d, reel=True)})


if __name__ == "__main__":
    unittest.main()
