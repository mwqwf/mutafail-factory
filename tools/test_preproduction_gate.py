# -*- coding: utf-8 -*-
"""بوابة ما قبل الإنتاج والإقرار (أمر المالك 2026-12-03): لا إنتاج بلا سيناريو مجتاز ولا بلا إقرار مختبَر."""
import inspect
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import envpaths  # noqa: E402
import factory_ack  # noqa: E402
import preproduction_gate as pg  # noqa: E402
import work_start  # noqa: E402


def project(line="فَلَمّا تُوُفِّيَ رَسُولُ اللهِ ﷺ، ارتَدَّتْ غَطَفانُ"):
    d = Path(tempfile.mkdtemp())
    (d / "script.md").write_text("d_001|N|%s\n" % line, encoding="utf-8")
    (d / "publish.json").write_text(json.dumps({"film": {"title": "عنوان", "description": "المصادر: الطبري"}},
                                               ensure_ascii=False), encoding="utf-8")
    return d


ALL_OK = [("lexical_guard", True, ""), ("text_gate", True, "")]


class Gate(unittest.TestCase):
    def test_real_run_rejects_owner_phrase_and_writes_failed_receipt(self):
        d = project("فَلَمّا مَاتَ رَسُولُ اللهِ ﷺ، ارتَدَّتْ غَطَفانُ")
        self.assertEqual(pg.run(d), 1)
        rec = json.loads((d / pg.RECEIPT).read_text(encoding="utf-8"))
        self.assertFalse(rec["passed"])
        self.assertFalse(rec["checks"]["lexical_guard"])
        with self.assertRaises(ValueError):
            pg.require(d)

    def test_no_script_fails(self):
        d = Path(tempfile.mkdtemp())
        self.assertFalse(pg.checks(d)[0][1])

    def test_missing_receipt_fails(self):
        with self.assertRaises(ValueError):
            pg.require(project())

    def test_passed_receipt_then_script_change_fails(self):
        d = project()
        with mock.patch.object(pg, "checks", return_value=ALL_OK):
            self.assertEqual(pg.run(d), 0)
        pg.require(d)
        (d / "script.md").write_text("d_001|N|نص آخر\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            pg.require(d)

    def test_receipt_from_other_tools_fails(self):
        d = project()
        with mock.patch.object(pg, "checks", return_value=ALL_OK):
            pg.run(d)
        rec = json.loads((d / pg.RECEIPT).read_text(encoding="utf-8"))
        rec["tools"]["lexical_guard.py"] = "0" * 64
        (d / pg.RECEIPT).write_text(json.dumps(rec), encoding="utf-8")
        with self.assertRaises(ValueError):
            pg.require(d)

    def test_sources_inside_narration_rejected(self):
        ok, _ = pg._sources_not_in_film(project("رَواهُ البُخارِيُّ فِي صَحِيحِه"))
        self.assertFalse(ok)

    def test_wiring(self):
        self.assertIn("require_production(project)", inspect.getsource(work_start.check))
        src = inspect.getsource(work_start.require_production)
        self.assertIn("factory_ack.require", src)
        self.assertIn("preproduction_gate.require", src)
        self.assertIn("work_start.require_production(project)", inspect.getsource(envpaths.logo))


class Ack(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        refs = self.root / ".agents/skills/mutafail-factory/references"
        refs.mkdir(parents=True)
        (self.root / ".agents/skills/mutafail-factory/SKILL.md").write_text(
            "هذه مهارة المصنع الموحدة للقناتين وفيها قواعد المالك كلها\n", encoding="utf-8")
        (refs / "a.md").write_text("لا تصنع بأدواتك الخاصة فكل حارس موجود في المصنع\n", encoding="utf-8")
        (self.root / "ops/guards").mkdir(parents=True)
        shutil.copy(factory_ack.QUIZ, self.root / "ops/guards/ack_quiz.json")
        self.proj = Path(tempfile.mkdtemp())

    def answers(self, worker):
        return {q["id"]: q["a"][0] for q in factory_ack.questions(worker, self.root)}

    def test_correct_answers_record_and_require_passes(self):
        factory_ack.record(self.proj, "بوت", self.answers("بوت"), self.root)
        with mock.patch.dict(os.environ, {"MUTAFAIL_WORKER": "بوت"}):
            factory_ack.require(self.proj, self.root)

    def test_wrong_answers_rejected(self):
        with self.assertRaises(ValueError):
            factory_ack.record(self.proj, "بوت", {}, self.root)

    def test_requirements_change_invalidates_ack(self):
        factory_ack.record(self.proj, "بوت", self.answers("بوت"), self.root)
        (self.root / ".agents/skills/mutafail-factory/SKILL.md").write_text(
            "قاعدة جديدة من المالك تضاف إلى المهارة الموحدة اليوم\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            factory_ack.require(self.proj, self.root)

    def test_other_worker_ack_does_not_count(self):
        factory_ack.record(self.proj, "بوت", self.answers("بوت"), self.root)
        with mock.patch.dict(os.environ, {"MUTAFAIL_WORKER": "بوت آخر"}):
            with self.assertRaises(ValueError):
                factory_ack.require(self.proj, self.root)

    def test_repo_quiz_has_fingerprint_questions(self):
        qs = factory_ack.questions("x")
        self.assertEqual(sum(q["id"].startswith("fp") for q in qs), 3)



class ReelsForRegisteredFilm(unittest.TestCase):
    """أمر المالك 2026-12-15: تخطي حارسَي الفيلم الطويل للريلزات المرتبطة بفيلم مسجل فقط."""
    REG = {"films": [{"slug": "yt-REGFILM0001", "video_id": "REGFILM0001", "channel": "hikayat"}]}

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.reg = self.tmp / "film_registry.json"
        self.reg.write_text(json.dumps(self.REG), encoding="utf-8")
        import film_distinct_guard as fdg
        self.patch = mock.patch.object(fdg, "REGISTRY", self.reg)
        self.patch.start()
        self.addCleanup(self.patch.stop)
        self.lr = mock.patch.object(fdg, "load_registry", lambda path=self.reg: json.loads(Path(path).read_text(encoding="utf-8"))["films"])
        self.lr.start()
        self.addCleanup(self.lr.stop)
        self.ir = mock.patch.object(fdg, "is_registered",
                                    lambda proj, registry=self.reg: any(f.get("slug") == fdg.load_plan(proj).get("slug") for f in fdg.load_registry(registry)))
        self.ir.start()
        self.addCleanup(self.ir.stop)

    def reel(self, slug, vid, reels_only=True):
        d = project()
        (d / "film_plan.json").write_text(json.dumps({"slug": slug}), encoding="utf-8")
        pub = {"reels_only": reels_only, "reels": [{"id": "r1"}], "film_video_id": vid, "related_video_id": vid,
               "description": "المصادر: النسائي"}
        (d / "publish.json").write_text(json.dumps(pub, ensure_ascii=False), encoding="utf-8")
        return d

    def _guards(self, d):
        calls = []

        def fake_run(args):
            calls.append(Path(str(args[0])).name)
            return (False, "ran") if Path(str(args[0])).name in ("film_distinct_guard.py", "fingerprint_guard.py") else (True, "")
        with mock.patch.object(pg, "_run", side_effect=fake_run):
            res = {n: ok for n, ok, _ in pg.checks(d)}
        return res, calls

    def test_reel_for_registered_film_passes_long_film_guards(self):
        d = self.reel("yt-REGFILM0001", "REGFILM0001")
        self.assertEqual(pg._registered_film_for_reels(d.resolve()), "yt-REGFILM0001")
        res, calls = self._guards(d)
        self.assertTrue(res["film_distinct_guard"])
        self.assertTrue(res["fingerprint_guard"])
        self.assertNotIn("film_distinct_guard.py", calls)
        self.assertNotIn("fingerprint_guard.py", calls)
        self.assertIn("lexical_guard.py", calls)
        self.assertIn("queue_contract_guard.py", calls)

    def test_reel_for_unregistered_film_still_checked(self):
        d = self.reel("yt-NOTREGIST01", "NOTREGIST01")
        self.assertIsNone(pg._registered_film_for_reels(d.resolve()))
        res, calls = self._guards(d)
        self.assertFalse(res["film_distinct_guard"])
        self.assertFalse(res["fingerprint_guard"])
        self.assertIn("film_distinct_guard.py", calls)

    def test_reel_linked_id_mismatch_still_checked(self):
        d = self.reel("yt-REGFILM0001", "OTHERFILM01")
        self.assertIsNone(pg._registered_film_for_reels(d.resolve()))
        self.assertFalse(self._guards(d)[0]["fingerprint_guard"])

    def test_reel_without_film_plan_still_checked(self):
        d = self.reel("yt-REGFILM0001", "REGFILM0001")
        (d / "film_plan.json").unlink()
        self.assertIsNone(pg._registered_film_for_reels(d.resolve()))
        self.assertFalse(self._guards(d)[0]["film_distinct_guard"])

    def test_long_film_still_checked_by_both(self):
        d = self.reel("yt-REGFILM0001", "REGFILM0001", reels_only=False)
        res, calls = self._guards(d)
        self.assertFalse(res["film_distinct_guard"])
        self.assertFalse(res["fingerprint_guard"])
        self.assertIn("film_distinct_guard.py", calls)
        self.assertIn("fingerprint_guard.py", calls)

    def test_plain_film_project_still_checked(self):
        res, calls = self._guards(project())
        self.assertIn("film_distinct_guard.py", calls)
        self.assertIn("fingerprint_guard.py", calls)

if __name__ == "__main__":
    unittest.main()
