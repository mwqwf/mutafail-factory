# -*- coding: utf-8 -*-
"""اختبارات الحارس اللفظي (أمر المالك 2026-12-03): أخطاء فيلم طُليحة تُرفض وصيغها الصحيحة تُقبل."""
import inspect
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lexical_guard  # noqa: E402
import production_review  # noqa: E402


def errs(text, category="screen", review=None):
    return lexical_guard.Guard(review=review).check_text(text, category, "t")


class OwnerCases(unittest.TestCase):
    """العبارات الثلاث التي نبّه إليها المالك بنصّها في السيناريو والعناوين."""

    def test_death_of_prophet_rejected(self):
        for t in ("فَلَمّا مَاتَ رَسُولُ اللهِ ﷺ، ارتَدَّتْ غَطَفانُ", "ومات النبي ﷺ", "بعد موت النبي ﷺ",
                  "رسول الله ﷺ مات", "هلك من الصحابة يومئذ كثير"):
            self.assertTrue(errs(t, "narration"), t)

    def test_death_correct_forms_pass(self):
        for t in ("فَلَمّا تُوُفِّيَ رَسُولُ اللهِ ﷺ، ارتَدَّتْ غَطَفانُ", "بعد وفاة النبي ﷺ",
                  "هلك مسيلمة الكذاب", "مات على الكفر", "واستُشهد عكاشة"):
            self.assertEqual(errs(t, "narration"), [], t)

    def test_claimant_called_prophet_rejected(self):
        for t in ("انتظر خالد بن الوليد ثلاثة أيام… فسقط «نبيّ» بسؤال",
                  "«أجاءك جبريل؟» أمام جيش خالد: سؤال أسقط «نبيًّا»",
                  "وَسَتَعرِفُ كَيفَ سَقَطَ «نَبِيٌّ» بِسُؤال",
                  "أَيّامٌ انْتَظَرَها خالِدٌ… وثَلاثَةُ أَسْئِلَةٍ أَنْهَتْ نُبُوَّة",
                  "قصة خالد بن الوليد مع «نبيّ» بُزاخة", "مسيلمة رسول بني حنيفة"):
            self.assertTrue(errs(t, "desc"), t)

    def test_qualified_claimant_passes(self):
        for t in ("انتظر خالد 3 أيام… فسقط مدّعي النبوة بسؤال", "سؤال واحد أسقط المتنبئ الكذاب",
                  "طُلَيحَةُ بنُ خُوَيلِدٍ ادَّعَى النُّبُوَّةَ ورَسُولُ اللهِ ﷺ حَيٌّ",
                  "وثلاثة أسئلة أسقطت نبوته المزعومة", "الدجال الذي زعم أنه نبي",
                  "قال النبي ﷺ", "نبي الله موسى عليه السلام", "ولا تصوّر الأنبياء"):
            self.assertEqual(errs(t, "desc"), [], t)

    def test_bare_prophet_without_salutation_rejected(self):
        self.assertTrue(errs("قال النبي: الحرب خدعة", "narration"))

    def test_caliph_as_pledger_rejected_even_with_review(self):
        review = {"direction": [{"text": "فبايعه عمر", "verb": "بايع", "subject": "طليحة", "object": "عمر",
                                 "source": "الطبري 3/261", "reviewer": "x"}]}
        for t in ("فَبايَعَهُ عُمَر. وسَأَلَه: ما بَقِيَ مِن كِهانَتِك؟", "فبايعه أبو بكر"):
            self.assertTrue(errs(t, "narration", review), t)
            self.assertTrue(errs(t, "desc"), t)

    def test_explicit_subject_with_review_passes(self):
        review = {"direction": [{"text": "فبايع طليحة عمر", "verb": "بايع", "subject": "طليحة", "object": "عمر",
                                 "source": "الطبري 3/261", "reviewer": "مراجع المصدر"}]}
        self.assertEqual(errs("فَبايَعَ طُلَيحَةُ عُمَرَ، وسأله عمر", "narration", review), [])


class DirectionLedger(unittest.TestCase):
    def test_unreviewed_direction_verb_rejected(self):
        e = errs("فارسان قتلهما طُليحة قبل أن تبدأ بُزاخة")
        self.assertTrue(e and "مراجعة اتجاه" in e[0][2])

    def test_incomplete_review_rejected(self):
        review = {"direction": [{"text": "قتلهما طليحة", "verb": "قتل", "subject": "طليحة", "object": "عكاشة وثابت"}]}
        self.assertIn("ناقصة", errs("فارسان قتلهما طُليحة", review=review)[0][2])

    def test_complete_review_passes(self):
        review = {"direction": [{"text": "قتلهما طليحة", "verb": "قتل", "subject": "طليحة وأخوه",
                                 "object": "عكاشة وثابت", "source": "ابن كثير 9/451", "reviewer": "م"}]}
        self.assertEqual(errs("فارسان قتلهما طُليحة قبل أن تبدأ بُزاخة", review=review), [])

    def test_caliph_pledging_to_subordinate_in_review_rejected(self):
        review = {"direction": [{"text": "بايع عمر طليحة", "verb": "بايع", "subject": "عمر", "object": "طليحة",
                                 "source": "؟", "reviewer": "م"}]}
        self.assertTrue(errs("بايع عمر طليحة", "narration", review))

    def test_caliph_pledging_to_predecessor_passes(self):
        review = {"direction": [{"text": "بايع عمر أبا بكر", "verb": "بايع", "subject": "عمر", "object": "أبو بكر",
                                 "source": "البخاري 3667", "reviewer": "م"}]}
        self.assertEqual(errs("وبايع عمرُ أبا بكرٍ في السقيفة", "narration", review), [])

    def test_object_right_after_verb_rejected(self):
        review = {"direction": [{"text": "فبايع عمر طليحة", "verb": "بايع", "subject": "طليحة", "object": "عمر",
                                 "source": "الطبري", "reviewer": "م"}]}
        self.assertTrue(errs("فبايع عمرَ طليحةُ", "narration", review))

    def test_owner_exception_needs_order_text(self):
        bad = {"exceptions": [{"text": "قال النبي", "reason": "اقتباس"}]}
        good = {"exceptions": [{"text": "قال النبي", "reason": "اقتباس", "owner_order": "نص أمر المالك وتاريخه"}]}
        self.assertTrue(errs("قال النبي: الحرب خدعة", "narration", bad))
        self.assertEqual(errs("قال النبي: الحرب خدعة", "narration", good), [])


class ProphetMentions(unittest.TestCase):
    QUOTE = "وَاللَّهِ لَقَدِ اسْتَقَامَ الْمَنْسِمُ، وَإِنَّ الرَّجُلَ لَنَبِيٌّ!"

    def test_real_prophet_quote_needs_review(self):
        self.assertTrue(errs(self.QUOTE, "narration"))
        ok = {"prophet_mentions": [{"text": "وإن الرجل لنبي", "refers_to": "النبي محمد ﷺ",
                                    "source": "سيرة ابن هشام", "reviewer": "م"}]}
        self.assertEqual(errs(self.QUOTE, "narration", ok), [])

    def test_claimant_cannot_be_whitelisted(self):
        bad = {"prophet_mentions": [{"text": "فسقط نبي", "refers_to": "طليحة", "source": "الطبري", "reviewer": "م"}]}
        self.assertTrue(errs("فسقط «نبيّ» بسؤال", "screen", bad))


class ProjectAndWiring(unittest.TestCase):
    def make(self, title, line, reel_title="مقطع"):
        d = Path(tempfile.mkdtemp())
        (d / "script.md").write_text("# محظورات: لا أنبياء\nd_001|N|%s\n" % line, encoding="utf-8")
        (d / "publish.json").write_text(json.dumps({"film": {"title": title, "description": "المصادر: الطبري"},
                                                    "reels": [{"title": reel_title}]}, ensure_ascii=False), encoding="utf-8")
        (d / "thumbs.json").write_text(json.dumps({"thumbs": [{"text": "هل جاءك جبريل؟"}]}, ensure_ascii=False), encoding="utf-8")
        return d

    def test_project_with_tulayha_errors_fails(self):
        d = self.make("انتظر خالد ثلاثة أيام… فسقط «نبيّ» بسؤال", "فَلَمّا مَاتَ رَسُولُ اللهِ ﷺ، ارتَدَّتْ غَطَفانُ")
        kinds = {e[1] for e in lexical_guard.check_project(d)}
        self.assertEqual(kinds, {"prophet", "death"})
        with self.assertRaises(ValueError):
            lexical_guard.require_clean(d)
        self.assertEqual(lexical_guard.main([str(d)]), 1)

    def test_clean_project_passes(self):
        d = self.make("انتظر خالد ثلاثة أيام… فسقط مدّعي النبوة بسؤال", "فَلَمّا تُوُفِّيَ رَسُولُ اللهِ ﷺ، ارتَدَّتْ غَطَفانُ")
        self.assertEqual(lexical_guard.check_project(d), [])
        lexical_guard.require_clean(d)

    def test_reel_subfolder_scanned(self):
        d = self.make("عنوان سليم", "سطر سليم")
        (d / "reels" / "r1").mkdir(parents=True)
        (d / "reels" / "r1" / "blocks.json").write_text(json.dumps([{"id": "d_001", "text": "ومات النبي ﷺ"}], ensure_ascii=False), encoding="utf-8")
        self.assertTrue(lexical_guard.check_project(d))

    def test_preflight_calls_guard(self):
        src = inspect.getsource(production_review.preflight)
        self.assertIn("lexical_guard.require_clean(root)", src)

    def test_no_channel_branch_in_guard(self):
        src = Path(lexical_guard.__file__).read_text(encoding="utf-8")
        for name in ("hikayat", "history", "UCda", "UC7o"):
            self.assertNotIn(name, src)


if __name__ == "__main__":
    unittest.main()
