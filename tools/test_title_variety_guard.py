# -*- coding: utf-8 -*-
"""اختبارات حارس تنوّع العناوين والأوصاف: قواعد عملية، ورفض مفسَّر، وإمكان إيجاد صيغة مقبولة دائمًا."""
import itertools
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import title_variety_guard as g  # noqa: E402

CAT = json.loads((HERE.parent / "ops" / "state" / "published_metadata_catalog.json").read_text(encoding="utf-8"))["films"]

TITLE_SAMPLES = {
    "سؤال": "كيف عبر خالد المفازة إلى الشام؟",
    "اقتباس_أولاً": "«اصبروا صبر الكرام»… يوم اليمامة",
    "اسم_أولاً": "فتح مكة: يوم دخل المسلمون البلد الحرام",
    "زمن_أو_مكان_أولاً": "في تبوك: جيش العسرة ومسيره الطويل",
    "خطّاف_ثم_تتمة": "نادى المنادي بالرحيل… فسار الجيش كله",
    "خبرية": "خالد بن الوليد يعبر النهر ليلًا ويفاجئ الحصن",
}
OPEN_SAMPLES = {
    "اقتباس": "«اصبروا صبر الكرام» قالها القائد يوم اشتد القتال.",
    "سؤال": "كيف ثبت الجيش بعد أن تفرّق الناس عنه؟",
    "زمن_أو_مكان": "في صباح يوم الجمعة خرج الجيش من المدينة.",
    "تعريف_بالموضوع": "فتح مكة: اليوم الذي دخل فيه المسلمون البلد الحرام.",
    "مشهد_سردي": "خرج القائد من المدينة ومعه أصحابه قبل الفجر.",
    "خبرية": "الجيش الذي عبر الصحراء كان أقل عددًا من خصمه.",
}


WORDS = ["النخلة", "الوادي", "الراية", "الحصن", "القافلة", "السفينة", "الجسر", "البئر", "المنبر", "الخيمة", "الربوة", "المضيق"]


TITLE_VARIANTS = {
    "سؤال": ["كيف {a} الجيش طريقه في الصحراء؟", "لماذا {a} القائد قبل المعركة؟", "من {a} الراية يوم اشتد القتال؟", "أين {a} الفرسان ليلة الهجوم؟", "متى {a} الخبر إلى المدينة؟"],
    "اقتباس_أولاً": ["«{a}»… يوم تبدّل فيه الموقف", "«{a}» كلمة قالها القائد لجنده", "«{a}» نداء سمعه الناس في الليل", "«{a}» عبارة حفظها الرواة", "«{a}» وصية قبل الرحيل"],
    "اسم_أولاً": ["{a}: اليوم الذي تبدّل فيه الميزان", "{a}: قصة القائد الذي ثبت", "{a}: خبر الفتح كما ترويه الكتب", "{a}: رحلة انتهت بنصر", "{a}: ليلة الحسم"],
    "زمن_أو_مكان_أولاً": ["في {a}: مسير الجيش الطويل", "يوم {a}: ساعة المواجهة", "سنة {a}: خبر وصل من بعيد", "عند {a}: لقاء الصفوف", "قبل {a}: استعداد المسلمين"],
    "خطّاف_ثم_تتمة": ["نادى {a} بالرحيل… فسار الناس كلهم", "سقطت {a} من يد حاملها… ثم عادت", "انتظر {a} طويلًا… ثم جاء الفرج", "ظن الناس {a} ضاعت… فإذا بها محفوظة", "غاب {a} يومًا… ثم ظهر"],
    "خبرية": ["{a} يعبر النهر ليلًا ويفاجئ الحصن", "{a} يثبت وحده أمام الصفوف", "{a} يحمل الرسالة إلى المدينة", "{a} يقود الجيش في طريق لم يسلكه أحد", "{a} يعود بالخبر بعد طول غياب"],
}


def uniq_title(sample: str, seed: int, step: int) -> str:
    import random
    form = g.classify_title(sample)
    rnd = random.Random("%s-%d-%d" % (form, seed, step))
    tpl = rnd.choice(TITLE_VARIANTS[form])
    a = " ".join(rnd.sample(WORDS + POOL, 3))
    return tpl.replace("{a}", a)


POOL = ["نخلة", "واد", "راية", "حصن", "قافلة", "سفينة", "جسر", "بئر", "منبر", "خيمة", "ربوة", "مضيق", "واحة", "قلعة",
        "سوق", "نهر", "جبل", "سهل", "بستان", "طريق", "مرسى", "غدير", "كثيب", "شعب", "تل", "عين", "مرج", "حقل"]


def uniq_words(tag: str) -> str:
    import random
    rnd = random.Random(tag)
    return " ".join(rnd.sample(POOL, 9)) + "."


OPEN_VARIANTS = {
    "اقتباس": ["«{a}» صاح بها الفارس قبل النزال.", "«{a}» كلمة قالها الشيخ لأهل المدينة.", "«{a}» نداء سمعه الجند في آخر الليل.", "«{a}» عبارة حفظها الرواة عن ذلك اليوم."],
    "سؤال": ["كيف {a} الجيش بعد طول المسير؟", "لماذا {a} القائد عن الطريق المعتاد؟", "من {a} الراية حين سقط حاملها؟", "أين {a} الفرسان ليلة الهجوم؟"],
    "زمن_أو_مكان": ["في صباح {a} خرج الركب من البلدة.", "سنة {a} وصل الخبر إلى أهل الشام.", "عند {a} اجتمع الناس حول القائد.", "يوم {a} تبدّل ميزان المعركة."],
    "تعريف_بالموضوع": ["{a}: اليوم الذي تبدّل فيه حال الناس.", "قصة {a}: رحلة طويلة انتهت بنصر.", "{a} وفتحه: خبر تتناقله الكتب.", "حصار {a}: أيام صعبة قبل الفرج."],
    "مشهد_سردي": ["خرج {a} من البلدة ومعه أصحابه.", "سار {a} ليلًا حتى بلغ أطراف المعسكر.", "وقف {a} أمام الصفوف ونادى بالثبات.", "عاد {a} بالخبر فاجتمع الناس حوله."],
    "خبرية": ["الجيش الذي {a} كان أقل عددًا من خصمه.", "القائد الذي {a} لم يكن يعرفه كثير من الناس.", "الرسالة التي {a} غيّرت مجرى الأحداث.", "الحصن الذي {a} صمد أيامًا طويلة."],
}
FILL = ["عبر", "النخلة", "الوادي", "الراية", "الحصن", "القافلة", "السفينة", "الجسر", "البئر", "المنبر", "الخيمة", "الربوة"]


def vary(opening: str, form: str, seed: int, step: int) -> str:
    opts = OPEN_VARIANTS[form]
    tpl = opts[(seed + step) % len(opts)]
    a = " ".join(FILL[(seed * 5 + step * 3 + k * 7) % len(FILL)] for k in range(2))
    return tpl.replace("{a}", a)


def desc_with(opening: str, order: str, tag: str = "") -> str:
    parts = {"ف": "الفصول:\n0:00 البداية\n1:10 الوسط\n2:20 النهاية",
             "م": "المصادر:\n• تاريخ الطبري ج3\n• البداية والنهاية ج9",
             "د": "درجة الروايات: أصل الخبر ثابت."}
    body = [opening, uniq_words(tag or "عامة")]
    for k in order.split("-"):
        if k in parts:
            body.append(parts[k])
    return "\n\n".join(body)


class Classification(unittest.TestCase):
    def test_title_samples(self):
        for form, t in TITLE_SAMPLES.items():
            self.assertEqual(g.classify_title(t), form, t)

    def test_opening_samples(self):
        for form, o in OPEN_SAMPLES.items():
            self.assertEqual(g.classify_opening(o), form, o)

    def test_question_without_mark_is_question(self):
        # عقد الطابور يمنع «؟» في العناوين الثلاثة، فالسؤال يُعرف بأداته
        self.assertEqual(g.classify_title("هل ينجو الأسير من سيف القائد"), "سؤال")
        self.assertEqual(g.classify_title("كيف فُتحت المدينة من تحت الماء"), "سؤال")
        self.assertEqual(g.classify_title("كتابٌ في كنانته لم يقرأه على أحد"), "خبرية")

    def test_quote_question_is_quote(self):
        self.assertEqual(g.classify_title("«هل أنزل الله على نبيّكم سيفاً من السماء؟» سؤال جَرَجة"), "اقتباس_أولاً")

    def test_colon_inside_sentence_not_name(self):
        self.assertEqual(g.classify_title("رفض الصلح وقال: لا هدنة إلا بالريّ… فانتهى أسيراً | ملاذكرد"), "اسم_أولاً")


class Rules(unittest.TestCase):
    def test_recent_repeat_rejected_with_reason_and_suggestions(self):
        cat = [{"video_id": "a", "channel": "history", "title": TITLE_SAMPLES["سؤال"], "description": "", "upload_date": "2026-01-01"},
               {"video_id": "b", "channel": "history", "title": TITLE_SAMPLES["خبرية"], "description": "", "upload_date": "2026-01-02"}]
        r = g.check_title("لماذا عاد الجيش من تبوك؟", "history", cat)
        self.assertFalse(r["ok"])
        self.assertTrue(any(x.startswith("T1") for x in r["reasons"]))
        self.assertNotIn("سؤال", r["suggested_forms"])
        self.assertTrue(r["suggested_forms"])

    def test_near_duplicate_rejected(self):
        cat = [{"video_id": "a", "channel": "history", "title": "ذات السلاسل: دعا هرمز إلى المبارزة وفرسانه ينتظرون الغدر",
                "description": "", "upload_date": "2026-01-01"}]
        r = g.check_title("ذات السلاسل: دعا هرمز إلى المبارزة وفرسانه ينتظرون الغدر به", "history", cat)
        self.assertTrue(any(x.startswith("T3") for x in r["reasons"]))
        self.assertGreaterEqual(r["similarity"], g.TITLE_SIM)

    def test_share_cap(self):
        cat = [{"video_id": str(i), "channel": "history", "title": "خبرية رقم %d عن معركة مختلفة تمامًا %s" % (i, "أبتثجحخدذرزسشصضطظعغفقكلمنهوي"[i] * 3),
                "description": "", "upload_date": "2026-01-%02d" % (i + 1)} for i in range(6)]
        for i, f in enumerate(cat):
            f["title"] = TITLE_SAMPLES["خبرية"] + " " + ["الأول", "الثاني", "الثالث", "الرابع", "الخامس", "السادس"][i] + " " + "قصة" * 0
        # آخر 3 ليست كلها خبرية؟ اجعل آخر ثلاثة بصيغ أخرى حتى يكون الرفض بسبب النسبة وحدها
        cat[3]["title"] = TITLE_SAMPLES["سؤال"] + " الأول"
        cat[4]["title"] = TITLE_SAMPLES["اسم_أولاً"] + " الثاني"
        cat[5]["title"] = TITLE_SAMPLES["زمن_أو_مكان_أولاً"] + " الثالث"
        r = g.check_title("المسلمون يفتحون حصنًا بعد حصار طويل في الشام", "history", cat)
        self.assertEqual(r["form"], "خبرية")
        self.assertTrue(any(x.startswith("T2") for x in r["reasons"]), r)

    def test_edit_excludes_itself(self):
        cat = [dict(f) for f in CAT]
        me = next(f for f in cat if f["video_id"] == "W1UtJ-W3YqI")
        r = g.check_title(me["title"], "history", cat, "W1UtJ-W3YqI")
        self.assertNotEqual(r["closest_id"], "W1UtJ-W3YqI")

    def test_description_long_phrase(self):
        base = desc_with(OPEN_SAMPLES["خبرية"], "ف-م")
        cat = [{"video_id": "a", "channel": "history", "title": "x", "description": base + "\n\nعبارة طويلة جدًا مكتوبة هنا لاختبار كشف النقل الحرفي بين وصفين مختلفين تمامًا",
                "upload_date": "2026-01-01"}]
        cand = desc_with(OPEN_SAMPLES["سؤال"], "م-ف") + "\n\nعبارة طويلة جدًا مكتوبة هنا لاختبار كشف النقل الحرفي بين وصفين مختلفين تمامًا"
        r = g.check_description(cand, "history", cat)
        self.assertTrue(any(x.startswith("D5") for x in r["reasons"]), r)

    def test_sources_and_links_exempt(self):
        shared = "• تاريخ الطبري ج3 ص346\n📖 رابط التطبيق https://play.google.com/store/apps/details?id=com.mushafak.app"
        a = desc_with(OPEN_SAMPLES["خبرية"], "ف", "ألف") + "\n" + shared
        b = desc_with(OPEN_SAMPLES["سؤال"], "م", "باءمختلف") + "\n" + shared
        cat = [{"video_id": "a", "channel": "history", "title": "x", "description": a, "upload_date": "2026-01-01"}]
        r = g.check_description(b, "history", cat)
        self.assertFalse(any(x.startswith("D5") for x in r["reasons"]), r)

    def test_no_bypass_switch(self):
        src = (HERE / "title_variety_guard.py").read_text(encoding="utf-8")
        for bad in ("--force", "--skip", "BYPASS", "GUARD_OFF"):
            self.assertNotIn(bad, src)


class AlwaysFeasible(unittest.TestCase):
    """المصنع يستطيع دائمًا إيجاد صيغة مقبولة: نجرب كل الصيغ على السجل الحقيقي وعلى سلاسل افتراضية."""

    def _title_options(self, cat, channel):
        ok = []
        for form, t in TITLE_SAMPLES.items():
            # عنوان فريد لا يشبه السابق حتى يكون الحكم على الصيغة وحدها
            r = g.check_title(t, channel, cat)
            if r["ok"]:
                ok.append(form)
        return ok

    def test_real_catalog_has_options(self):
        for ch in ("history", "hikayat"):
            opts = self._title_options(CAT, ch)
            self.assertGreaterEqual(len(opts), 1, (ch, opts))

    def test_five_future_films_and_long_random_series(self):
        import random
        for ch in ("history", "hikayat"):
            for seed in range(40):
                rnd = random.Random(seed)
                cat = [dict(f) for f in CAT]
                for step in range(12):
                    t_ok = [f for f in TITLE_SAMPLES if g.check_title(uniq_title(TITLE_SAMPLES[f], seed, step), ch, cat)["ok"]]
                    self.assertTrue(t_ok, (ch, seed, step, "لا صيغة عنوان متاحة"))
                    structures = ["ف-م-د", "م-ف", "د-ف-م", "ف-د", "م-د-ف", "ف-م"]
                    d_ok = []
                    for form, o in OPEN_SAMPLES.items():
                        for st in structures:
                            d = desc_with(vary(o, form, seed, step), st, "%s%s%s%s%s" % (step, seed, form, st, ch))
                            if g.check_description(d, ch, cat)["ok"]:
                                d_ok.append((form, st, d))
                                break
                    self.assertTrue(d_ok, (ch, seed, step, "لا صيغة وصف متاحة"))
                    tf = rnd.choice(t_ok)
                    df = rnd.choice(d_ok)
                    cat.append({"video_id": "future-%d-%d" % (seed, step), "channel": ch,
                                "title": uniq_title(TITLE_SAMPLES[tf], seed, step), "description": df[2],
                                "upload_date": "2027-%02d-%02d" % (1 + step // 28, 1 + step % 28)})

    def test_worst_case_bound(self):
        # مع ست صيغ: آخر 3 تحجب 3 على الأكثر، والنسبة 40٪ تحجب صيغتين على الأكثر، فقد تتقاطعان ويبقى خيار.
        # نتحقق بالاستقصاء أن أي تاريخ من الصيغ يترك صيغة عنوان واحدة على الأقل مقبولة من جهة T1 وT2.
        forms = list(g.TITLE_FORMS)
        for n in range(0, 8):
            for hist in itertools.product(forms, repeat=n):
                allowed = [f for f in forms if f not in hist[-3:] and (n + 1 < g.SHARE_MIN_FILMS or (hist.count(f) + 1) / (n + 1) <= g.SHARE_CAP + 1e-9)]
                self.assertTrue(allowed, hist)


if __name__ == "__main__":
    unittest.main()
