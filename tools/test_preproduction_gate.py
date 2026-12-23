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

    def test_map_label_outside_safe_zone_blocks_early(self):
        with tempfile.TemporaryDirectory() as d:
            shot = lambda y: [{"id": "S1", "map": {"focus": [960, 540], "zoom": [1.05], "labels": [{"text": "البصرة", "x": 960, "y": y}]}}]
            for y, ok in ((500, True), (1010, False)):
                (Path(d) / "shots.json").write_text(json.dumps(shot(y)), encoding="utf-8")
                self.assertEqual(pg._map_labels(Path(d))[0], ok)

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


if __name__ == "__main__":
    unittest.main()
