# -*- coding: utf-8 -*-
"""سجل الحراس (أمر المالك 2026-12-03): كل حارس مسجَّل ومستدعًى من المسار، وwork_start يبصم الحراس كلها."""
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guard_registry  # noqa: E402
import work_start  # noqa: E402

ROOT = Path(guard_registry.ROOT)


class RepoRegistry(unittest.TestCase):
    def test_repo_has_no_gaps(self):
        self.assertEqual(guard_registry.problems(), [])

    def test_mandatory_guards_registered(self):
        names = {g["name"] for g in guard_registry.load()["guards"]}
        for n in ("lexical_guard", "visual_guard", "av_sync_guard", "thumbnail_guard",
                  "title_thumb_match_guard", "check_film_resolution", "work_start", "production_review"):
            self.assertIn(n, names)

    def test_work_start_fingerprints_every_active_guard(self):
        for m in guard_registry.active_modules():
            self.assertIn(m, work_start.GUARDS)
        self.assertIn("tools/data/lexical_rules.json", work_start.DATA)

    def test_sealed_publish_runs_registry_and_lexical_guard(self):
        wf = (ROOT / ".github/workflows/sealed-publish.yml").read_text(encoding="utf-8")
        self.assertIn("\n          python tools/guard_registry.py check\n          python tools/lexical_guard.py proj\n", wf)
        self.assertLess(wf.index("tools/lexical_guard.py proj"), wf.index("python tools/publish_youtube.py proj"))


class Gaps(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        (self.root / "tools").mkdir()
        (self.root / "ops/guards").mkdir(parents=True)
        (self.root / "tools/production_review.py").write_text("import a_guard\na_guard.check(root)\n", encoding="utf-8")
        (self.root / "tools/a_guard.py").write_text("", encoding="utf-8")
        self.reg = {"guards": [{"name": "a_guard", "stage": "s", "phase": "early", "callers": [["tools/production_review.py", "a_guard.check(root)"]]},
                               {"name": "production_review", "stage": "s", "phase": "early", "callers": [["tools/production_review.py", "import"]]}],
                    "pending": [{"name": "b_guard", "branch": "x", "note": "n"}]}
        self.write()

    def tearDown(self):
        shutil.rmtree(self.root)

    def write(self):
        (self.root / "ops/guards/registry.json").write_text(json.dumps(self.reg), encoding="utf-8")

    def test_clean(self):
        self.assertEqual(guard_registry.problems(self.root), [])

    def test_unregistered_guard_file_fails(self):
        (self.root / "tools/local_guard.py").write_text("", encoding="utf-8")
        self.assertTrue(any("غير مسجَّل" in e for e in guard_registry.problems(self.root)))

    def test_guard_not_called_fails(self):
        (self.root / "tools/production_review.py").write_text("# a_guard.check(root)\n", encoding="utf-8")
        self.assertTrue(any("غير مستدعى" in e for e in guard_registry.problems(self.root)))

    def test_pending_guard_landing_without_wiring_fails(self):
        (self.root / "tools/b_guard.py").write_text("", encoding="utf-8")
        self.assertTrue(any("المعلَّق" in e for e in guard_registry.problems(self.root)))

    def test_skill_naming_unknown_guard_fails(self):
        skill = self.root / ".agents/skills/mutafail-factory"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("شغّل tools/ghost_guard.py و tools/a_guard.py و tools/b_guard.py", encoding="utf-8")
        errs = guard_registry.problems(self.root)
        self.assertEqual(len(errs), 1)
        self.assertIn("ghost_guard", errs[0])


if __name__ == "__main__":
    unittest.main()
