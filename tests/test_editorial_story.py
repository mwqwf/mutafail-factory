"""Independent red/green editorial storyboard regressions; no network or publishing."""
import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from editorial_story import check_story


def good_story():
    roles = ("init", "information", "escalation", "turn", "information", "consequence",
             "escalation", "turn", "consequence", "information", "escalation", "climax",
             "resolution", "end_screen")
    beats = ("تصل الرسالة الأولى", "تنكشف عقبة الطريق", "يضيق وقت الوصول", "يغيّر البطل طريقه",
             "يلاحظ أثر الرسالة", "تتغير خطة الخصم", "يتزايد خطر التأخير", "يصل شاهد جديد",
             "تظهر نتيجة القرار", "يتبين سبب الاختفاء", "يقرب الموعد الحاسم", "ينكشف سر الرسالة",
             "تظهر النتيجة النهائية", "يتجدد معنى القرار")
    segments = [
        {"id": f"scene-{i}", "start_ms": i * 30000, "end_ms": (i + 1) * 30000,
         "role": role, "beat": beats[i], "visual": "تظهر نتيجة جديدة من سرد المشهد",
         "shot": ("wide", "close", "medium", "detail")[i % 4], "visual_key": f"image-{i}",
         "motion": ("action", "place", "reaction", "result", "stillness")[i % 5],
         "evidence": f"plan-segment-{i}"}
        for i, role in enumerate(roles)
    ]
    return {
        "protagonist": "حامل الرسالة", "opponent": "حارس الطريق", "stakes": "ضياع فرصة العودة",
        "central_conflict": "محاولة توصيل الرسالة رغم إغلاق الطريق",
        "main_question": "هل تصل الرسالة قبل إغلاق الطريق؟", "climax_ms": 345000,
        "segments": segments,
        "opening": [
            {"ms": ms, "scene_id": f"scene-{ms // 30000}", "evidence": f"opening-{ms}"}
            for ms in (5000, 10000, 15000, 30000, 45000, 55000, 60000)
        ],
        "conflict_ms": 10000, "orientation_ms": 30000, "first_development_ms": 45000,
        "promises": [
            {"surface": surface, "text": promised, "hint_ms": 10000, "start_ms": 30000,
             "partial_ms": 45000, "fulfill_ms": 345000, "evidence": f"promise-{surface}"}
            for surface, promised in (("title", "الوصول إلى الرسالة"), ("thumbnail", "الحارس يغلق الطريق"))
        ],
        "curiosity": [
            {"ms": i * 60000 + 1000, "scene_id": f"scene-{i * 2}",
             "question": question, "answer_ms": i * 60000 + (35000 if i == 0 else 22000), "evidence": f"question-{i}"}
            for i, question in enumerate(("هل تصل الرسالة؟", "كيف عرف الحارس؟", "من وجد العلامة؟",
                                          "أين توقف الشاهد؟", "ماذا أخفى المرسل؟", "متى تبلغ الرسالة؟",
                                          "ما نتيجة التأخر؟"))
        ],
        "cta": []
    }


def add_cta(story, start):
    """Insert a genuine brief CTA segment and its matching reviewed interval."""
    stop = start + 1500
    i = next(i for i, row in enumerate(story["segments"]) if row["start_ms"] < start < stop < row["end_ms"])
    prior = story["segments"][i]
    pending = dict(prior, end_ms=start)
    cta = dict(prior, id="cta-now", start_ms=start, end_ms=stop, role="cta", beat="طلب اشتراك قصير",
               visual_key="cta-now", evidence="cta-from-narration")
    rest = dict(prior, id="after-cta", start_ms=stop, beat="صلة جديدة لما بعد المشهد",
                visual_key="after-cta", evidence="resumed-story")
    story["segments"][i:i + 1] = [pending, cta, rest]
    story["cta"] = [{"start_ms": start, "end_ms": stop, "text": "اشترك إن أعجبك", "evidence": "cta-from-narration"}]


class EditorialStoryTests(unittest.TestCase):
    duration = 420000

    def errors(self, story, duration=None, *, export=False):
        return check_story(story, self.duration if duration is None else duration, export=export)

    def test_corresponding_success_for_both_stages_with_delayed_final_outcome(self):
        for export in (False, True):
            with self.subTest(export=export):
                self.assertEqual([], self.errors(good_story(), export=export))

    def test_buzakha_and_roman_actual_promise_start_too_late(self):
        for start in (388000, 410000):  # 06:28 and 06:50
            with self.subTest(start=start):
                story = good_story()
                story["promises"][0].update(start_ms=start, partial_ms=start, fulfill_ms=415000)
                self.assertIn("story.promises[0].late_or_unfulfilled", self.errors(story, export=True))

    def test_late_result_is_not_the_same_as_late_early_fulfillment(self):
        story = good_story()
        story["promises"][0]["fulfill_ms"] = 381000
        self.assertEqual([], self.errors(story, export=True))
        story["promises"][0]["partial_ms"] = 61000
        self.assertTrue(self.errors(story, export=True))

    def test_seven_opening_checkpoints_each_required(self):
        for index in range(7):
            story = good_story()
            del story["opening"][index]
            with self.subTest(index=index):
                self.assertTrue(self.errors(story, export=True))

    def test_onset_limits_and_wrong_scene_reference(self):
        for name, v in (("conflict_ms", 10001), ("orientation_ms", 30001),
                        ("first_development_ms", 60001)):
            story = good_story()
            story[name] = v
            with self.subTest(field=name):
                self.assertTrue(self.errors(story))
        story = good_story()
        story["opening"][0]["scene_id"] = "scene-7"
        self.assertTrue(self.errors(story))

    def test_cta_cannot_preempt_payoff_and_climax(self):
        for when in (344000, 397000, 443000):  # 05:44, 06:37 and 07:23
            with self.subTest(when=when):
                story = good_story()
                # Stretch the last two scenes to nine minutes, preserving evidence
                # windows while moving the payoff after all cited CTA samples.
                tail = copy.deepcopy(story["segments"][-1])
                for start in range(420000, 540000, 30000):
                    ret = dict(tail, id=f"scene-{start//30000}", start_ms=start, end_ms=start+30000,
                               visual_key=f"image-{start}", beat=f"تطور لاحق برقم {start}")
                    story["segments"].append(ret)
                for start in (421000, 481000):
                    story["curiosity"].append(dict(
                        ms=start, scene_id=f"scene-{start//30000}", question=f"ما نتيجة القرار {start}؟",
                        answer_ms=start + 24000, evidence=f"question-{start}"))
                story["climax_ms"] = 480000
                story["segments"][11]["role"] = "escalation"
                for i in (13, 14, 15, 17):
                    story["segments"][i].update(role="consequence")
                story["segments"][16]["role"] = "climax"
                for p in story["promises"]:
                    p["fulfill_ms"] = 480000
                self.assertEqual([], self.errors(story, 540000, export=True))
                add_cta(story, when)
                errors = self.errors(story, 540000, export=True)
                self.assertIn("story.cta[0].before_climax_or_promise", errors)
                self.assertNotIn("story.cta.scene_time_mismatch", errors)

    def test_cta_after_payoff_and_climax(self):
        story = good_story()
        add_cta(story, 385000)
        self.assertEqual([], self.errors(story, export=True))

    def test_repeated_identical_scene_or_algorithmic_zoom_fails_but_stillness_can_pass(self):
        story = good_story()
        self.assertTrue(any(s["motion"] == "stillness" for s in story["segments"]))
        self.assertEqual([], self.errors(story))
        story["segments"][2]["motion"] = "zoom-only"
        self.assertTrue(self.errors(story))
        story = good_story()
        for key in ("visual_key", "beat", "visual", "shot", "motion"):
            story["segments"][2][key] = story["segments"][1][key]
        self.assertTrue(self.errors(story))

    def test_gap_at_end_and_missing_minute_are_rejected(self):
        story = good_story()
        story["segments"][-1]["end_ms"] -= 1000
        self.assertTrue(self.errors(story))
        story = good_story()
        del story["curiosity"][2]
        self.assertTrue(self.errors(story))


if __name__ == "__main__":
    unittest.main()
