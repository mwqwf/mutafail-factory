# -*- coding: utf-8 -*-
"""اختبارات حارس تمايز الفيلم (أمر المالك 2026-12-14). لا شبكة ولا توليد."""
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

TODAY = dt.date(2026, 12, 20)
AFTER = dt.date(2027, 2, 1)

PLAN = {
    "channel": "history", "format": "تحقيق_روايات", "slug": "new-film",
    "topic": "اختلاف الرواة في عدد جيش الروم يوم اليرموك",
    "angle": "نضع الروايات المتعارضة جنبًا إلى جنب ونزن أسانيدها أمام المشاهد",
    "central_question": "كم كان عدد جيش الروم حقًا، ولماذا اختلف المؤرخون فيه هذا الاختلاف؟",
    "structure": ["رقمان متناقضان في كتابين", "من روى الرقم الأول", "من روى الرقم الثاني",
                  "ميزان الإسناد", "ما تقوله الجغرافيا والمؤونة", "الحكم المرجّح وحدوده"],
    "duration_min": 14, "title": "رقمان لا يجتمعان: كم كان جيش الروم في اليرموك؟",
    "thumbnail_concept": "كتابان مفتوحان متقابلان وبينهما ميزان",
    "description_opening": "في كتب التاريخ رقمان لجيش الروم يوم اليرموك. نزن الروايتين ونرى أيهما أقرب.",
}
OLD = {
    "slug": "old", "channel": "history", "format": "سرد_أحداث", "topic": "معركة القادسية",
    "titles": ["يوم الفيلة في القادسية"], "central_question": "كيف صمد المسلمون أمام الفيلة؟",
    "angle": "", "structure": [], "thumbnails": ["فيل ضخم أمام فرسان"], "duration_min": 20,
    "description_opening": "أربعة أيام من القتال على ضفاف العتيق.",
}


def plan(**kw):
    p = copy.deepcopy(PLAN)
    p.update(kw)
    return p


class FilmDistinct(unittest.TestCase):
    def blocked(self, rule, p, films, today=TODAY):
        with self.assertRaises(g.Blocked) as c:
            g.check(p, films, today)
        self.assertIn("[%s]" % rule, str(c.exception.code))

    def test_distinct_investigation_passes_against_real_registry(self):
        g.check(plan(), g.load_registry(), TODAY)

    def test_registry_seeded_from_all_films(self):
        films = g.load_registry()
        self.assertGreaterEqual(len(films), 19)
        self.assertTrue(all(f.get("format") in g.FORMATS for f in films))

    def test_missing_fields_blocked(self):
        self.blocked("D1", plan(angle=""), [OLD])
        self.blocked("D1", plan(structure=["أ", "ب"]), [OLD])

    def test_unknown_format_blocked(self):
        self.blocked("D2", plan(format="أي_شيء"), [OLD])

    def test_owner_decision_investigation_before_jan10(self):
        self.blocked("D2", plan(format="سيرة_شخصية"), [OLD])
        done = dict(OLD, slug="inv", format="تحقيق_روايات", at="2026-12-18T10:00:00+00:00")
        g.check(plan(format="سيرة_شخصية", duration_min=9), [OLD, done], TODAY)
        g.check(plan(format="سيرة_شخصية"), [OLD], AFTER)

    def test_same_format_as_last_film_blocked(self):
        self.blocked("D3", plan(format="سرد_أحداث"), [OLD], AFTER)

    def test_topic_repeat_blocked(self):
        self.blocked("D4", plan(topic="معركة القادسية"), [OLD])

    def test_angle_or_question_blocked(self):
        f = dict(OLD, central_question=PLAN["central_question"])
        self.blocked("D5", plan(), [f])

    def test_structure_blocked(self):
        f = dict(OLD, structure=PLAN["structure"][:4] + ["خاتمة أخرى"])
        self.blocked("D6", plan(), [f])

    def test_title_and_template_blocked(self):
        self.blocked("D7", plan(title="يوم الفيلة في القادسية"), [OLD])
        f = dict(OLD, titles=["فارس وحيد… قصة معركة الزلاقة"])
        self.blocked("D7", plan(title="جيش مذعور… قصة معركة حطين"), [f])

    def test_thumbnail_blocked(self):
        self.blocked("D8", plan(thumbnail_concept="فيل ضخم أمام فرسان"), [OLD])

    def test_description_opening_blocked(self):
        self.blocked("D9", plan(description_opening="أربعة أيام من القتال على ضفاف العتيق. وما بعدها."), [OLD])

    def test_duration_near_last_film_blocked(self):
        self.blocked("D10", plan(duration_min=21), [OLD])

    def test_soft_impression_blocked(self):
        f = dict(OLD, format="حوار_ومناظرة", duration_min=None,
                 titles=["رقمان في كتاب: جيش اليرموك"], thumbnails=["كتابان وبينهما سيف"],
                 description_opening="في كتب التاريخ رقمان لجيش الفرس يوم القادسية.")
        self.blocked("D11", plan(), [f], AFTER)

    def test_reused_slug_with_new_plan_blocked(self):
        f = {k: PLAN[k] for k in g.FIELDS}
        f["slug"] = "new-film"
        g.check(plan(), [f], TODAY)
        self.blocked("D12", plan(title="عنوان آخر"), [f])

    def test_no_bypass_env(self):
        for k in ("SKIP_POLICY", "GUARD_OFF", "PRIVATE_ALL_BYPASS", "FILM_DISTINCT_OFF"):
            os.environ[k] = "1"
        try:
            self.blocked("D2", plan(format="سيرة_شخصية"), [OLD])
        finally:
            for k in ("SKIP_POLICY", "GUARD_OFF", "PRIVATE_ALL_BYPASS", "FILM_DISTINCT_OFF"):
                os.environ.pop(k)

    def test_project_record_and_registered(self):
        with tempfile.TemporaryDirectory() as t:
            proj = Path(t) / "new-film"
            proj.mkdir()
            reg = Path(t) / "reg.json"
            with self.assertRaises(g.Blocked):
                g.check_project(proj, TODAY, reg)
            (proj / g.PLAN).write_text(json.dumps(PLAN, ensure_ascii=False), encoding="utf-8")
            g.check_project(proj, TODAY, reg)
            self.assertFalse(g.is_registered(proj, reg))
            g.record(proj, "VID", reg)
            self.assertTrue(g.is_registered(proj, reg))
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
