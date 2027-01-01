# -*- coding: utf-8 -*-
"""اختبارات حارس تمايز الفيلم وصيغه الست (أمرا المالك 2026-12-14 و2026-12-17). لا شبكة ولا توليد."""
import copy
import datetime as dt
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import film_distinct_guard as g  # noqa: E402
import format_structures as fs  # noqa: E402

TODAY = dt.date(2026, 12, 20)
AFTER = dt.date(2027, 2, 1)

GEO = {
    "channel": "history", "format": "إعادة_بناء_جغرافية", "slug": "pyrenees-crossing",
    "topic": "عبور عبد الرحمن الغافقي جبال البرانس إلى فرنسا وبلاط الشهداء",
    "angle": "نعيد بناء الطريق نفسه: الممرات والماء والمسافات التي فرضت على الجيش أين يقاتل ومتى",
    "central_question": "كيف عبر جيش كامل جبال البرانس، وأين ضاقت عليه الأرض حتى حسمت المعركة؟",
    "structure": ["خطاف_تضاريس: ممر ثلجي فوق جيش", "سؤال_المسار", "خريطة_كلية",
                  "ممر_ضيق", "عدو_عند_الممر", "عبور_التضاريس",
                  "اشتباك_الممر", "ليل_العبور", "نتيجة_جغرافية", "أثر_المسار_اليوم"],
    "duration_min": 10.5, "title": "جبال أغلقت الطريق: كيف عبر الغافقي البرانس؟",
    "thumbnail_concept": "خريطة جبال البرانس وممر واحد مضيء بين قمم ثلجية",
    "description_opening": "بين الأندلس وفرنسا جدار من الجبال لا يعبره جيش إلا من ممرات معدودة. نتبع الطريق ممرًا ممرًا.",
    "hero": "عبد الرحمن الغافقي", "era": "العصر الأموي", "theatre": "جبال البرانس وفرنسا",
    "thumbnail_class": "خريطة", "opening_form": "خريطة_متحركة",
    "cta_position_pct": 47, "bridge_position_pct": 42,
    "performance": {"tone": "هادئة واثقة", "rhythm": "بطيء عند الخرائط سريع عند العبور"},
    "shot_mix": {"خرائط": 20, "تضاريس": 30, "اشتباك": 25, "مسير_وحركة": 15, "طبيعة_وأجواء": 10},
}
DECISION = {
    "channel": "history", "format": "تحليل_قرار", "slug": "nur-al-din-egypt-decision",
    "topic": "قرار نور الدين محمود إرسال شيركوه إلى مصر وكلفة فتح جبهة ثانية",
    "angle": "نضع البدائل التي كانت على الطاولة وكلفة كل بديل بما كان يعرفه صاحب القرار وقتها",
    "central_question": "هل كان إرسال الجيش إلى مصر مغامرة أم الضرورة الوحيدة الباقية؟",
    "structure": ["خطاف_لحظة_قرار: أمر يخرج من دمشق", "سؤال_البدائل", "سياق_القرار",
                  "بدائل_مطروحة", "كلفة_كل_بديل", "ضغط_الوقت", "لحظة_القرار",
                  "عواقب_مباشرة", "عواقب_بعيدة", "حكم_القرار"],
    "duration_min": 9.2, "title": "قرار فتح جبهة ثانية: لماذا أرسل نور الدين جيشه إلى مصر؟",
    "thumbnail_concept": "مجلس قرار ولوح عليه سهمان: مصر والشام",
    "description_opening": "كان العدو على أبواب الشام، فقرر نور الدين أن يفتح جبهة أخرى بعيدة. لماذا؟",
    "hero": "نور الدين محمود", "era": "العصر الزنكي", "theatre": "مصر",
    "thumbnail_class": "مجلس_قرار", "opening_form": "لحظة_قرار",
    "cta_position_pct": 54, "bridge_position_pct": 48,
    "performance": {"tone": "تحليلية مشدودة", "rhythm": "وقفات قبل كل بديل وتسارع عند العواقب"},
    "shot_mix": {"مجلس_قرار": 30, "خرائط": 15, "اشتباك": 25, "مسير_وحركة": 20, "عمارة_وحصون": 10},
}
PLAN = {  # تحقيق روايات
    "channel": "history", "format": "تحقيق_روايات", "slug": "tariq-speech-investigation",
    "topic": "اختلاف الروايات في خطبة طارق بن زياد وعدد جيشه عند فتح الأندلس",
    "angle": "نزن رواية الخطبة المشهورة وعدد الجيش بأسانيدها وتواريخ تدوينها أمام المشاهد",
    "central_question": "هل قال طارق خطبته المشهورة حقًا، وكم كان عدد من عبر معه البحر؟",
    "structure": ["وثيقة_مفتوحة: خطبة بلا سند قديم", "سؤال_مركزي", "راوٍ_متأخر", "رواية_مناقضة",
                  "ميزان_الإسناد", "رقم_يستحيل", "مواجهة_الروايات",
                  "حكم_مرجح", "حدود_الحكم"],
    "duration_min": 13.5, "title": "خطبة لم تُدوَّن إلا بعد قرون: ماذا قال طارق فعلًا؟",
    "thumbnail_concept": "وثيقة قديمة مفتوحة وبجانبها سفينة تحترق في الخلفية",
    "description_opening": "الخطبة الأشهر في فتح الأندلس لا تظهر في أقدم المصادر. نضع الروايات جنبًا إلى جنب ونزنها.",
    "hero": "طارق بن زياد", "era": "فتح الأندلس", "theatre": "الأندلس",
    "thumbnail_class": "وثيقة_وبطاقة", "opening_form": "وثيقة_مفتوحة",
    "cta_position_pct": 61, "bridge_position_pct": 54,
    "performance": {"tone": "محققة رصينة", "rhythm": "إيقاع متأنٍّ عند الوزن وحاد عند المواجهة"},
    "shot_mix": {"وثائق_وبطاقات": 25, "خرائط": 10, "اشتباك": 30, "تضاريس": 15, "مسير_وحركة": 20},
}
OLD = {
    "slug": "old", "channel": "history", "format": "سرد_أحداث", "status": "public",
    "topic": "معركة القادسية", "titles": ["يوم الفيلة في القادسية"],
    "central_question": "كيف صمد المسلمون أمام الفيلة؟", "angle": "",
    "structure": ["خطاف_لحظة", "سؤال_مصير", "تمهيد_سريع", "تصعيد", "اشتباك", "حسم", "خاتمة_مصير"],
    "thumbnails": ["فيل ضخم أمام فرسان"], "duration_min": 8.0,
    "description_opening": "أربعة أيام من القتال على ضفاف العتيق.",
    "hero": "سعد بن أبي وقاص", "era": "الخلافة الراشدة", "theatre": "العراق",
    "thumbnail_class": "جيشان_من_بعيد", "opening_form": "افتتاح_بارد_لحظة",
    "cta_position_pct": 50, "bridge_position_pct": 45,
}


def plan(**kw):
    p = copy.deepcopy(PLAN)
    p.update(kw)
    return p


def as_film(p):
    f = copy.deepcopy(p)
    f["status"] = "public"
    f["thumbnails"] = [p["thumbnail_concept"]]
    return f


class FormatStructures(unittest.TestCase):
    def test_six_formats_defined_with_thrill_constants_undiluted(self):
        self.assertEqual(set(fs.FORMATS), {"تحقيق_روايات", "إعادة_بناء_جغرافية", "تحليل_قرار",
                                           "فقه_وأخلاق_حرب", "سرد_أحداث", "سيرة_وثيقة"})
        c = fs.THRILL_CONSTANTS
        self.assertEqual((c["hook_max_words"], c["cold_open_sec"]), (16, 10))
        self.assertEqual(c["central_question_window_sec"], (10, 60))
        self.assertGreaterEqual(c["cliffhanger_chapters_min_pct"], 70)
        self.assertLessEqual(c["rehook_max_gap_sec"], 45)
        self.assertLessEqual(c["avg_shot_max_sec"], 6)
        self.assertGreaterEqual(c["climax_min_pct"], 45)
        ranges = {k: v["duration_min_range"] for k, v in fs.FORMATS.items()}
        self.assertEqual(ranges, {"تحقيق_روايات": (11.0, 15.0), "إعادة_بناء_جغرافية": (9.0, 12.0),
                                  "تحليل_قرار": (9.0, 12.0), "فقه_وأخلاق_حرب": (8.0, 11.0),
                                  "سرد_أحداث": (8.0, 9.5), "سيرة_وثيقة": (9.0, 13.0)})
        # أمر المالك 2026-12-19: كل فيلم طويل ≥8 د لتُفعَّل الإعلانات الوسطى، بلا حشو
        self.assertTrue(all(lo >= 8.0 for lo, _ in ranges.values()), ranges)
        for fmt, spec in fs.FORMATS.items():
            self.assertTrue(set(spec["stages"]) <= set(fs.STAGE_CODES), fmt)
            self.assertTrue(set(spec["required_stages"]) <= set(spec["stages"]), fmt)
            self.assertIn(spec["climax_stage"], spec["stages"], fmt)
            self.assertTrue(spec["opening_forms"] and spec["closing_form"], fmt)
            self.assertTrue(set(spec["thumbnail_classes"]) <= set(fs.THUMBNAIL_CLASSES), fmt)
            self.assertTrue(set(spec["opening_forms"]) <= set(fs.OPENING_FORMS), fmt)
            self.assertTrue(set(spec["shot_mix_min"]) <= set(fs.SHOT_CLASSES), fmt)
            self.assertTrue(spec["visual_fingerprint"] and spec["thrill_how"], fmt)
        self.assertNotIn("سرد_أحداث", fs.PRE_REVIEW_FORMATS)
        self.assertEqual(len(fs.PRE_REVIEW_FORMATS), 5)


class FilmDistinct(unittest.TestCase):
    def blocked(self, rule, p, films, today=TODAY):
        with self.assertRaises(g.Blocked) as c:
            g.check(p, films, today)
        self.assertIn("[%s]" % rule, str(c.exception.code))

    def test_three_formats_pass_in_sequence_against_real_registry(self):
        # السجل حتى الخندق: ما يُسجّل بعده يغيّر التناوب فلا يصلح ثابتًا للاختبار (عمّورية 2026-12-22)
        films = g.load_registry()
        films = films[:next(i for i, f in enumerate(films) if f["slug"] == "khandaq-amr-ibn-wudd") + 1]
        # التحقيق آخر فيلم عام (الخندق)، فلا يعود فورًا: الجغرافية ثم تحليل
        # القرار ثم التحقيق، وكل خطة تجتاز ضد السجل الحقيقي وما سبقها من السلسلة.
        self.blocked("D3", plan(), films)
        g.check(copy.deepcopy(GEO), films, TODAY)
        films = films + [as_film(GEO)]
        g.check(copy.deepcopy(DECISION), films, TODAY)
        films = films + [as_film(DECISION)]
        g.check(plan(), films, TODAY)

    def test_registry_statuses_and_filled_public_history(self):
        films = g.load_registry()
        films = films[:next(i for i, f in enumerate(films) if f["slug"] == "khandaq-amr-ibn-wudd") + 1]
        self.assertEqual(len(films), 37)
        by = {}
        for f in films:
            by.setdefault((f["channel"], f["status"]), []).append(f)
        self.assertEqual({k: len(v) for k, v in by.items()},
                         {("history", "public"): 14, ("history", "deleted"): 11,
                          ("history", "seed"): 5, ("hikayat", "public"): 4, ("hikayat", "seed"): 3})
        self.assertTrue(all(f["format"] in g.ALL_FORMATS for f in films))
        for f in by[("history", "public")]:
            for k in ("format", "structure", "angle", "description_opening", "hero", "era",
                      "theatre", "thumbnail_class", "opening_form", "duration_min"):
                self.assertTrue(f.get(k), (f["slug"], k))
            self.assertEqual(f["structure_source"], "inferred_2026-12-17")
            codes = fs.stage_codes(f["structure"])
            self.assertTrue(all(codes), f["slug"])
            self.assertTrue(set(codes) <= set(fs.spec_for(f["format"])["stages"]), f["slug"])
        deleted = {f["slug"]: f for f in by[("history", "deleted")]}
        for slug in ("walaja", "makhazin", "yt-xz6vw0XRBIY"):
            self.assertEqual(deleted[slug]["deleted_at"], "2026-12-17")
        for slug in ("nahavand", "badr", "yt-YWBxwkhWW08", "yt-CqOUp8e53xw",
                     "yt-JwE4y6omnfE", "yt-mRK2epbkkQE"):
            self.assertEqual(deleted[slug]["deleted_at"], "2026-12-16")
        for slug in ("yt-ox5Azpj_ERw", "yt-epWqFbFtPy0"):
            self.assertIsNone(deleted[slug]["deleted_at"])
        self.assertTrue(all(f["published"] is False for f in by[("history", "deleted")]))

    def test_missing_fields_blocked(self):
        self.blocked("D1", plan(angle=""), [OLD])
        self.blocked("D1", plan(structure=["وثيقة_مفتوحة", "رواية_أولى"]), [OLD])
        for k in ("hero", "era", "theatre", "thumbnail_class", "opening_form",
                  "cta_position_pct", "bridge_position_pct", "performance", "shot_mix"):
            p = plan()
            del p[k]
            self.blocked("D1", p, [OLD])
        self.blocked("D1", plan(performance={"tone": "رصينة"}), [OLD])

    def test_unknown_format_blocked(self):
        self.blocked("D2", plan(format="أي_شيء"), [OLD])

    def test_no_narrative_before_jan10_even_after_investigation_registered(self):
        narrative = plan(format="سرد_أحداث", duration_min=8.2, thumbnail_class="جيشان_من_بعيد",
                         opening_form="افتتاح_بارد_لحظة",
                         structure=["خطاف_لحظة", "سؤال_مصير", "تصعيد", "اشتباك", "حسم", "خاتمة_مصير"],
                         shot_mix={"اشتباك": 50, "تضاريس": 20, "مسير_وحركة": 30})
        done = dict(OLD, slug="inv", format="تحقيق_روايات", at="2026-12-18T10:00:00+00:00")
        self.blocked("D2", narrative, [OLD, done])
        self.blocked("D2", narrative, g.load_registry())
        # الصيغ القديمة أيضًا لا تدخل قبل قرار المراجعة، وتُقبل بعده بمواصفة أقرب صيغة
        legacy = plan(format="سيرة_شخصية", duration_min=10.0, thumbnail_class="رمز_واحد",
                      opening_form="أثر_يبقى",
                      structure=["خطاف_وثيقة", "سؤال_سيرة", "منعطف_وثيقة", "اختبار_كبير", "أثر_باق"],
                      shot_mix={"وثائق_وبطاقات": 25, "آثار_ومواقع": 20, "اشتباك": 25, "تضاريس": 30})
        self.blocked("D2", legacy, [OLD, done])
        g.check(legacy, [OLD], AFTER)
        g.check(narrative, [dict(OLD, format="تحقيق_روايات", hero="علي بن أبي طالب",
                                 structure=["وثيقة_مفتوحة", "سؤال_مركزي", "رواية_مناقضة",
                                            "مواجهة_الروايات", "حكم_مرجح"],
                                 era="عهد النبوة", theatre="المدينة المنورة",
                                 thumbnail_class="وثيقة_وبطاقة", opening_form="وثيقة_مفتوحة",
                                 cta_position_pct=47, bridge_position_pct=42, duration_min=13.0)], AFTER)

    def test_format_repeat_in_last_three_blocked(self):
        recent = [dict(OLD, slug="a", format="تحليل_قرار"),
                  dict(OLD, slug="b", format="تحقيق_روايات", topic="موضوع آخر تمامًا",
                       titles=["عنوان بعيد"], thumbnails=["صورة بعيدة"],
                       description_opening="مطلع مختلف كليًا.", central_question="سؤال بعيد؟",
                       structure=["خطاف_لحظة", "سؤال_مصير", "اشتباك", "حسم", "عاقبة"])]
        self.blocked("D3", plan(), recent)

    def test_khalid_second_time_in_last_three_blocked(self):
        recent = [dict(OLD, slug="a", format="تحليل_قرار", hero="نور الدين محمود",
                       era="العصر الزنكي", theatre="مصر", thumbnail_class="مجلس_قرار",
                       opening_form="لحظة_قرار", cta_position_pct=47, bridge_position_pct=42,
                       duration_min=9.5),
                  dict(OLD, slug="b", format="إعادة_بناء_جغرافية", hero="خالد بن الوليد",
                       era="الخلافة الراشدة", theatre="العراق", thumbnail_class="خريطة",
                       opening_form="خريطة_متحركة", cta_position_pct=54, bridge_position_pct=48,
                       duration_min=10.5, topic="عبور مفازة", titles=["مفازة بلا ماء"],
                       thumbnails=["صحراء واسعة"], description_opening="رمل لا ينتهي.",
                       central_question="أين الماء؟",
                       structure=["خطاف_تضاريس", "سؤال_المسار", "عبور_التضاريس", "نتيجة_جغرافية"])]
        self.blocked("D14", plan(hero="خالد بن الوليد"), recent)

    def test_hero_era_theatre_thumbnail_opening_rotation_blocked(self):
        base = [dict(OLD, slug="a", format="تحليل_قرار", hero="نور الدين محمود",
                     era="العصر الزنكي", theatre="مصر", thumbnail_class="مجلس_قرار",
                     opening_form="لحظة_قرار", cta_position_pct=47, bridge_position_pct=42,
                     duration_min=9.5)]
        self.blocked("D14", plan(hero="نور الدين محمود"), base)
        self.blocked("D14", plan(era="العصر الزنكي"), base)
        self.blocked("D14", plan(theatre="مصر"), base)
        self.blocked("D15", plan(thumbnail_class="مجلس_قرار"), base)  # ليست من فئات التحقيق أصلًا
        geo_recent = [dict(base[0], format="إعادة_بناء_جغرافية", thumbnail_class="وثيقة_وبطاقة",
                           opening_form="وثيقة_مفتوحة")]
        self.blocked("D15", plan(), geo_recent)

    def test_owner_exception_covers_named_era_only(self):
        import locks
        from unittest import mock
        base = [dict(OLD, slug="a", format="تحليل_قرار", hero="نور الدين محمود", era="العصر الزنكي", theatre="مصر",
                     thumbnail_class="مجلس_قرار", opening_form="لحظة_قرار", cta_position_pct=47, bridge_position_pct=42,
                     duration_min=9.5)]
        ex = {"key": "D14_era", "value": "العصر الزنكي", "slug": "one", "owner_decision": "نص المالك", "expires": "2999-01-01"}
        with mock.patch.object(locks, "load", return_value={"exceptions": [ex]}):
            self.blocked("D14", plan(era="العصر الزنكي", slug="other"), base)
            self.blocked("D14", plan(era="العصر الزنكي", slug="one", theatre="مصر"), base)
            self.blocked("D14", plan(era="العصر الزنكي", slug="one", hero="نور الدين محمود"), base)
            g._rotation(plan(era="العصر الزنكي", slug="one"), base, dt.date(2026, 12, 28))

    def test_cta_and_bridge_position_repeat_blocked(self):
        recent = [dict(OLD, slug="a", format="تحليل_قرار", hero="نور الدين محمود",
                       era="العصر الزنكي", theatre="مصر", thumbnail_class="مجلس_قرار",
                       opening_form="لحظة_قرار", cta_position_pct=59, bridge_position_pct=42,
                       duration_min=9.5)]
        self.blocked("D16", plan(), recent)  # نداء 61٪ قريب من 59٪
        recent[0].update(cta_position_pct=47, bridge_position_pct=52)
        self.blocked("D16", plan(), recent)  # جسر 54٪ قريب من 52٪
        self.blocked("D16", plan(cta_position_pct=44), [])
        self.blocked("D16", plan(bridge_position_pct=56), [])
        short = copy.deepcopy(DECISION)
        short.update(duration_min=9.0, cta_position_pct=45)  # 4.05 دقيقة: بعد الرابعة
        g.check(short, [], TODAY)
        fiqh = plan(format="فقه_وأخلاق_حرب", duration_min=8.0, cta_position_pct=45,
                    thumbnail_class="رمز_واحد", opening_form="موقف_أخلاقي",
                    structure=["خطاف_موقف", "سؤال_الحكم", "نص_ومبدأ", "اختبار_المبدأ", "ثمرة_المبدأ"],
                    shot_mix={"وثائق_وبطاقات": 20, "مجلس_قرار": 20, "اشتباك": 30, "تضاريس": 30})
        self.blocked("D16", fiqh, [])  # 45٪ من 8 دقائق قبل الدقيقة الرابعة

    def test_free_word_structure_and_template_blocked(self):
        self.blocked("D13", plan(structure=["رقمان متناقضان في كتابين", "من روى الرقم الأول",
                                            "من روى الرقم الثاني", "ميزان الإسناد",
                                            "ما تقوله الجغرافيا", "الحكم المرجح"]), [OLD])
        self.blocked("D13", plan(structure=["خطاف_لحظة", "سؤال_مصير", "تصعيد",
                                            "اشتباك", "حسم", "خاتمة_مصير"]), [OLD])  # قالب سرد بثوب تحقيق
        self.blocked("D13", plan(structure=["وثيقة_مفتوحة", "رواية_أولى", "رواية_مناقضة",
                                            "ميزان_الإسناد", "حكم_مرجح"]), [OLD])  # بلا مواجهة روايات

    def test_duration_range_and_near_last_two_blocked(self):
        self.blocked("D10", plan(duration_min=9.0), [])
        self.blocked("D10", plan(duration_min=16.0), [])
        recent = [dict(OLD, slug="a", format="تحليل_قرار", hero="نور الدين محمود",
                       era="العصر الزنكي", theatre="مصر", thumbnail_class="مجلس_قرار",
                       opening_form="لحظة_قرار", cta_position_pct=47, bridge_position_pct=42,
                       duration_min=12.5)]
        self.blocked("D10", plan(), recent)  # 13.5 ضمن ±10٪ من 12.5

    def test_shot_mix_minimums_blocked(self):
        self.blocked("D17", plan(shot_mix={"اشتباك": 70, "تضاريس": 30}), [])
        self.blocked("D17", plan(shot_mix={"وثائق_وبطاقات": 25, "خرائط": 10, "اشتباك": 30}), [])
        self.blocked("D17", plan(shot_mix={"وثائق_وبطاقات": 25, "خرائط": 10, "اشتباك": 30,
                                           "لقطات_جوية": 35}), [])

    def test_topic_repeat_blocked(self):
        self.blocked("D4", plan(topic="معركة القادسية"), [OLD])

    def test_angle_or_question_blocked(self):
        f = dict(OLD, central_question=PLAN["central_question"])
        self.blocked("D5", plan(), [f])

    def test_structure_blocked(self):
        f = dict(OLD, structure=PLAN["structure"][:4] + ["خاتمة_حكم"])
        self.blocked("D6", plan(), [f])

    def test_title_and_template_blocked(self):
        self.blocked("D7", plan(title="يوم الفيلة في القادسية"), [OLD])
        f = dict(OLD, titles=["فارس وحيد… قصة معركة الزلاقة"])
        self.blocked("D7", plan(title="جيش مذعور… قصة معركة حطين"), [f])

    def test_thumbnail_blocked(self):
        self.blocked("D8", plan(thumbnail_concept="فيل ضخم أمام فرسان"), [OLD])

    def test_description_opening_blocked(self):
        self.blocked("D9", plan(description_opening="أربعة أيام من القتال على ضفاف العتيق. وما بعدها."), [OLD])

    def test_soft_impression_blocked(self):
        f = dict(OLD, format="حوار_ومناظرة", duration_min=None, hero="رجل آخر",
                 era="عصر آخر", theatre="بلد آخر", thumbnail_class="رمز_واحد",
                 opening_form="موقف_أخلاقي", cta_position_pct=47, bridge_position_pct=42,
                 titles=["خطبة طارق وماذا قال فعلا"], thumbnails=["وثيقة قديمة وسفينة بعيدة"],
                 description_opening="الخطبة المشهورة في فتح الأندلس لا تظهر في المصادر الأولى.",
                 central_question="هل قال طارق خطبته، وكم كان عدد جيشه؟",
                 structure=["خطاف_موقف", "سؤال_الحكم", "نص_ومبدأ", "اختبار_المبدأ"])
        self.blocked("D11", plan(), [f], AFTER)

    def test_reused_slug_with_new_plan_blocked(self):
        f = {k: PLAN[k] for k in g.FIELDS}
        f["slug"] = PLAN["slug"]
        g.check(plan(), [f], TODAY)
        self.blocked("D12", plan(title="عنوان آخر"), [f])

    def test_no_bypass_env(self):
        for k in ("SKIP_POLICY", "GUARD_OFF", "PRIVATE_ALL_BYPASS", "FILM_DISTINCT_OFF"):
            os.environ[k] = "1"
        try:
            self.blocked("D2", plan(format="سرد_أحداث", duration_min=8.2,
                                    thumbnail_class="جيشان_من_بعيد", opening_form="افتتاح_بارد_لحظة",
                                    structure=["خطاف_لحظة", "سؤال_مصير", "تصعيد", "اشتباك", "حسم"],
                                    shot_mix={"اشتباك": 60, "تضاريس": 40}), [OLD])
        finally:
            for k in ("SKIP_POLICY", "GUARD_OFF", "PRIVATE_ALL_BYPASS", "FILM_DISTINCT_OFF"):
                os.environ.pop(k)

    def test_project_record_and_registered(self):
        with tempfile.TemporaryDirectory() as t:
            proj = Path(t) / PLAN["slug"]
            proj.mkdir()
            reg = Path(t) / "reg.json"
            with self.assertRaises(g.Blocked):
                g.check_project(proj, TODAY, reg)
            (proj / g.PLAN).write_text(json.dumps(PLAN, ensure_ascii=False), encoding="utf-8")
            g.check_project(proj, TODAY, reg)
            self.assertFalse(g.is_registered(proj, reg))
            g.record(proj, "VID", reg)
            self.assertTrue(g.is_registered(proj, reg))
            entry = json.loads(reg.read_text(encoding="utf-8"))["films"][0]
            self.assertEqual(entry["status"], "public")
            self.assertTrue(entry["published"])
            for k in ("hero", "era", "theatre", "thumbnail_class", "opening_form",
                      "cta_position_pct", "bridge_position_pct", "performance", "shot_mix"):
                self.assertEqual(entry[k], PLAN[k])
            g.check_project(proj, TODAY, reg)

    def test_wiring(self):
        pre = (HERE / "preproduction_gate.py").read_text(encoding="utf-8")
        self.assertIn('HERE / "film_distinct_guard.py"', pre)
        self.assertIn('"film_distinct_guard.py"', pre.split("TOOLS = ")[1].split(")")[0])
        self.assertIn('"film_plan.json"', pre.split("INPUTS = ")[1].split(")")[0])
        yt = (HERE / "yt_policy_guard.py").read_text(encoding="utf-8")
        self.assertIn("check_film_distinct(proj,", yt.split("def plan(")[1])
        self.assertIn("film_distinct_guard.record(proj, vid)", yt)
        pub = (HERE / "publish_youtube.py").read_text(encoding="utf-8")
        self.assertIn("else None, PROJ)", pub)


if __name__ == "__main__":
    unittest.main()
