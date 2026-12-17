# -*- coding: utf-8 -*-
"""اختبارات حارس البصمة المرئية (أمر المالك 2026-12-14). لا شبكة ولا توليد."""
import copy
import datetime as dt
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fingerprint_guard as g  # noqa: E402

DESC = "رقمان لجيش الروم.\n\nالمصادر:\n- تاريخ الطبري\n- فتوح البلدان للبلاذري\n- البداية والنهاية"
FP = {
    "runtime_s": 840, "kind": "battle",
    "source_cards": [
        {"at_s": 260, "dur_s": 3, "claim": "جيش الروم مئتا ألف", "book": "تاريخ الطبري", "volume": "3",
         "page": "570", "grade": "ضعيف مشهور", "voice": "وهذا العدد مشهور ولا يثبت", "asset": "cards/s1.png"},
        {"at_s": 420, "dur_s": 3, "claim": "انحياز خالد بالخيل", "book": "فتوح البلدان", "volume": "1",
         "page": "160", "grade": "ثابت", "voice": "وهذا ثابت عند أهل المغازي", "asset": "cards/s2.png"},
        {"at_s": 600, "dur_s": 3, "claim": "الواقوصة ابتلعت الروم", "book": "البداية والنهاية", "volume": "9",
         "page": "570", "grade": "حسن", "voice": "وخبر الواقوصة حسن", "asset": "cards/s3.png"},
    ],
    "weak_reports_kept": ["جيش الروم مئتا ألف"],
    "comparisons": [{"at_s": 480, "dur_s": 8, "reports": ["مئتا ألف", "أقل من خمسين ألفًا"],
                     "preferred": "أقل من خمسين ألفًا", "why": "المؤونة والطرق", "asset": "cards/c1.png"}],
    "myth_segment": {"at_s": 700, "dur_s": 45, "myth": "سلاسل الروم", "why_dropped": "لا سند لها"},
    "maps": [{"at_s": 300, "dur_s": 20, "battle": "اليرموك", "movement": "التفاف الخيل", "asset": "maps/m1.png"}],
    # بصمة مبكرة بلا نص مصدر: 18 ث؛ المجموع المرئي 17+20+18=55/840 ≈ 6.5٪
    "early_visual": [{"at_s": 60, "dur_s": 10, "kind": "خريطة"},
                     {"at_s": 120, "dur_s": 8, "kind": "تضاريس"}],
}
TITLE = "كم كان جيش الروم في اليرموك؟"


def fp(**kw):
    f = copy.deepcopy(FP)
    f.update(kw)
    return f


class T(unittest.TestCase):
    def ok(self, f, **kw):
        a = dict(fmt="تحقيق_روايات", title=TITLE, description=DESC)
        a.update(kw)
        return g.check(f, **a)

    def bad(self, code, f, **kw):
        with self.assertRaises(g.Blocked) as c:
            self.ok(f, **kw)
        self.assertEqual(c.exception.code, code)

    def test_pass(self):
        self.assertIn("بطاقات مصدر: 3", self.ok(fp()))

    def test_missing_file(self):
        self.bad("F1", None)

    def test_too_few_cards(self):
        self.bad("F3", fp(source_cards=FP["source_cards"][:2]))

    def test_card_in_opening(self):
        c = copy.deepcopy(FP["source_cards"])
        c[0]["at_s"] = 100
        self.bad("F2", fp(source_cards=c))

    def test_card_too_long(self):
        c = copy.deepcopy(FP["source_cards"])
        c[1]["dur_s"] = 7
        self.bad("F3", fp(source_cards=c))

    def test_card_without_page(self):
        c = copy.deepcopy(FP["source_cards"])
        c[1]["page"] = ""
        self.bad("F3", fp(source_cards=c))

    def test_book_not_in_description(self):
        c = copy.deepcopy(FP["source_cards"])
        c[1]["book"] = "مغازي الواقدي"
        self.bad("F3", fp(source_cards=c))

    def test_cards_too_close(self):
        c = copy.deepcopy(FP["source_cards"])
        c[1]["at_s"] = 290
        self.bad("F3", fp(source_cards=c))

    def test_weak_report_needs_badge(self):
        c = copy.deepcopy(FP["source_cards"])
        c[0]["grade"] = "ثابت"
        self.bad("F4", fp(source_cards=c))

    def test_investigation_needs_comparison_and_myth(self):
        self.bad("F5", fp(comparisons=[]))
        self.bad("F6", fp(myth_segment=None))
        # بعد قرار المراجعة تعود المقارنة إلزامية للتحقيق وحده
        self.ok(fp(comparisons=[], myth_segment=None), fmt="سرد_أحداث", today=dt.date(2027, 2, 1))

    def test_comparison_mandatory_every_format_before_review(self):
        for fmt in ("سرد_أحداث", "تحليل_قرار", "إعادة_بناء_جغرافية", "سيرة_شخصية"):
            self.bad("F5", fp(comparisons=[]), fmt=fmt, today=dt.date(2026, 12, 20))

    def test_early_visual_required_for_three_formats(self):
        for fmt in ("تحقيق_روايات", "إعادة_بناء_جغرافية", "تحليل_قرار"):
            self.bad("F11", fp(early_visual=[]), fmt=fmt)
        f = fp(); del f["early_visual"]
        self.bad("F11", f, fmt="تحليل_قرار")

    def test_early_visual_rules(self):
        # بعد الدقيقة الثالثة
        self.bad("F11", fp(early_visual=[{"at_s": 200, "dur_s": 8, "kind": "خريطة"}]))
        # نوع غير معروف
        self.bad("F11", fp(early_visual=[{"at_s": 60, "dur_s": 8, "kind": "وجه"}]))
        # نص مصدر مبكر ممنوع: الثابت لا مصدر قبل الدقيقة الرابعة
        self.bad("F11", fp(early_visual=[{"at_s": 60, "dur_s": 8, "kind": "وثيقة", "book": "تاريخ الطبري"}]))
        # وثيقة بلا عنوان كتاب مقبولة
        self.ok(fp(early_visual=[{"at_s": 60, "dur_s": 10, "kind": "وثيقة_بلا_عنوان"},
                                 {"at_s": 120, "dur_s": 8, "kind": "مقارنة مشهدين"}]))

    def test_visual_minimum_six_percent(self):
        # بصمة مبكرة قصيرة وخرائط قصيرة: المجموع دون 6٪
        self.bad("F11", fp(early_visual=[{"at_s": 60, "dur_s": 2, "kind": "خريطة"}],
                           maps=[{"at_s": 300, "dur_s": 5, "battle": "اليرموك",
                                  "movement": "التفاف", "asset": "maps/m1.png"}]))

    def test_maps_cap_by_format(self):
        big = [{"at_s": 300, "dur_s": 168, "battle": "اليرموك", "movement": "التفاف",
                "asset": "maps/m1.png"}]  # 20٪ من 840
        self.bad("F7", fp(maps=big), fmt="تحقيق_روايات")
        self.ok(fp(maps=big), fmt="إعادة_بناء_جغرافية")
        huge = [dict(big[0], dur_s=336)]  # 40٪: فوق حد الجغرافية 35٪
        self.bad("F7", fp(maps=huge), fmt="إعادة_بناء_جغرافية")

    def test_myth_too_early(self):
        self.bad("F6", fp(myth_segment={"at_s": 300, "dur_s": 30, "myth": "x", "why_dropped": "y"}))

    def test_negative_title(self):
        self.bad("F6", fp(), title="اليرموك… والقصص التي لم تقع أصلا")

    def test_battle_needs_map(self):
        self.bad("F7", fp(maps=[]))
        self.ok(fp(maps=[], kind="story"), fmt="سرد_أحداث")

    def test_heavy_total(self):
        comps = [dict(FP["comparisons"][0], at_s=300 + 60 * i, dur_s=10) for i in range(4)]
        self.bad("F8", fp(comparisons=comps))

    def test_publish_duration_and_assets(self):
        self.bad("F9", fp(), video_s=500)
        with tempfile.TemporaryDirectory() as d:
            self.bad("F9", fp(), video_s=840, assets_root=Path(d))
            for e in [*FP["source_cards"], *FP["comparisons"], *FP["maps"]]:
                p = Path(d) / e["asset"]
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(b"x")
            self.ok(fp(), video_s=840, assets_root=Path(d))

    def test_project(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "fingerprint.json").write_text(json.dumps(FP, ensure_ascii=False), encoding="utf-8")
            (p / "film_plan.json").write_text(json.dumps({"format": "تحقيق_روايات", "title": TITLE},
                                                         ensure_ascii=False), encoding="utf-8")
            (p / "publish.json").write_text(json.dumps({"film": {"title": TITLE, "description": DESC}},
                                                       ensure_ascii=False), encoding="utf-8")
            self.assertEqual(g.main([d]), 0)
            self.assertEqual(g.main([d, "--publish", "840"]), 1)


    def test_f10_voice_required(self):
        f = fp(); del f["source_cards"][0]["voice"]
        with self.assertRaises(g.Blocked) as e:
            g.check(f, "سرد_أحداث", TITLE, DESC)
        self.assertEqual(e.exception.code, "F10")

    def test_f10_voice_no_source_words(self):
        f = fp(); f["source_cards"][1]["voice"] = "رواه البلاذري في الجزء الأول"
        with self.assertRaises(g.Blocked) as e:
            g.check(f, "سرد_أحداث", TITLE, DESC)
        self.assertEqual(e.exception.code, "F10")

    def test_f10_voice_short(self):
        f = fp(); f["source_cards"][2]["voice"] = "وهذا خبر طويل جدا يشرح كل تفاصيل الإسناد والرجال"
        with self.assertRaises(g.Blocked) as e:
            g.check(f, "سرد_أحداث", TITLE, DESC)
        self.assertEqual(e.exception.code, "F10")

    def test_f10_voice_in_script(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "fingerprint.json").write_text(json.dumps(FP, ensure_ascii=False), encoding="utf-8")
            (p / "publish.json").write_text(json.dumps({"film": {"title": TITLE, "description": DESC}}, ensure_ascii=False), encoding="utf-8")
            (p / "script.md").write_text("قصة بلا جمل الحكم", encoding="utf-8")
            with self.assertRaises(g.Blocked) as e:
                g.check_project(p)
            self.assertEqual(e.exception.code, "F10")
            (p / "script.md").write_text("وهذا العدد مشهور ولا يثبت. ثم وهذا ثابت عند أهل المغازي. وخبر الواقوصة حسن.", encoding="utf-8")
            g.check_project(p)

if __name__ == "__main__":
    unittest.main()
