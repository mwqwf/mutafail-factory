# -*- coding: utf-8 -*-
"""الحراس المقدَّمة وبروفة الرفع (أمر المالك 2026-12-22)."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_uniqueness_guard as uniq  # noqa: E402
import export_audit  # noqa: E402
import fill_plan  # noqa: E402
import film_checks  # noqa: E402
import fp_cards  # noqa: E402
import late_guards_guard as late  # noqa: E402
import production_review  # noqa: E402

ROOT = Path(late.ROOT)


def w(p, d):
    Path(p).write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


class Tmp(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.p = Path(self.t.name)

    def tearDown(self):
        self.t.cleanup()


class LateGuards(Tmp):
    def test_unclassified_or_bare_late_guard_is_a_gap(self):
        reg = {"guards": [{"name": "a"}, {"name": "b", "phase": "late", "needs": "x"}, {"name": "c", "phase": "early"}]}
        out = late.registry_problems(reg)
        self.assertEqual(len(out), 2)
        self.assertIn("a بلا مرحلة", out[0])
        self.assertIn("earliest", out[1])

    def test_missing_empty_copied_and_stale_plans_rejected(self):
        self.assertTrue(late.check(self.p))
        late.main(["template", str(self.p)])
        self.assertGreater(len(late.check(self.p)), len(late.late()))
        plans = {g["name"]: "خطة مكتوبة لاجتياز هذا الحارس بعينه: " + g["name"] for g in late.late()}
        good = {"worker": "الوكيل", "revision": late.revision(), "plans": plans}
        w(self.p / late.NAME, good)
        self.assertEqual(late.check(self.p), [])
        w(self.p / late.NAME, {**good, "revision": "0"})
        self.assertEqual(len(late.check(self.p)), 1)
        w(self.p / late.NAME, {**good, "plans": {k: "خطة واحدة منسوخة لكل الحراس بلا قراءة" for k in plans}})
        self.assertEqual(len(late.check(self.p)), len(plans) - 1)

    def test_preproduction_gate_calls_them(self):
        src = (ROOT / "tools/preproduction_gate.py").read_text(encoding="utf-8")
        self.assertIn('"late_guards_guard.py", "check"', src)
        self.assertIn('"fp_cards"', src)


class SceneReturns(unittest.TestCase):
    S = staticmethod(lambda *f: [{"id": "S%d" % i, "file": x} for i, x in enumerate(f)])

    def test_run_of_same_scene_is_allowed_and_return_is_not(self):
        self.assertEqual(uniq.scene_returns(self.S("I01", "I01", "I02")), [])
        self.assertEqual(uniq.scene_returns(self.S("I01", "I02.jpg", "I01.jpg")), [("I01", "S0", "S2")])


class Fill(unittest.TestCase):
    def test_no_reused_footage_and_full_cover(self):
        shots = [{"id": "A", "file": "X"}, {"id": "B", "file": "X"}]
        out = fill_plan.plan(shots, {"A": 10.0, "B": 3.0}, {"A": 6.0, "B": 6.0})
        for k, need in (("A", 10.0), ("B", 3.0)):
            self.assertAlmostEqual(sum(p[3] for p in out[k]), need, places=3)
        extra = [p for p in out["A"] if p[1] == "B"]
        self.assertTrue(extra and extra[0][2] >= 3.0)

    def test_tail_when_nothing_left(self):
        out = fill_plan.plan([{"id": "A", "file": "X"}], {"A": 10.0}, {"A": 6.0})
        self.assertGreater(fill_plan.tail_seconds(out["A"]), 3.0)


class Cards(Tmp):
    def test_unplaced_card_blocks(self):
        w(self.p / "fingerprint.json", {"source_cards": [{"asset": "cards/src_1.png", "voice": "رواه البخاري"}],
                                        "comparisons": [{"asset": "cards/cmp_C01.png"}]})
        w(self.p / "blocks.json", [{"id": "b1", "text": "هَذَا رَوَاهُ الْبُخَارِيُّ"}])
        w(self.p / "shots.json", [{"id": "S1", "file": "I01", "blocks": ["b1"]}])
        self.assertEqual(len(fp_cards.missing(self.p)), 1)
        w(self.p / "shots.json", [{"id": "S1", "file": "C01", "blocks": ["b1"]}])
        self.assertEqual(fp_cards.missing(self.p), [])


class Audit(Tmp):
    def test_motion_log_satisfies_the_real_guard(self):
        w(self.p / "shots.json", [{"id": "S1"}, {"id": "S2"}])
        w(self.p / "motion_classes.json", {"shots": [
            {"id": "S1", "class": "body", "engine": "grok", "generation_id": "g1"},
            {"id": "S2", "class": "camera_ambient", "engine": "madar", "review": "بالعين"}]})
        m, errs = export_audit.motion(self.p, {"S1": (0, 2.0), "S2": (2.0, 2.0)}, 100)
        self.assertEqual(errs, [])
        production_review.check_motion(100, m, False, {"status": "passed", "ref": "t"})
        with self.assertRaises(ValueError):
            production_review.check_motion(101, m, False, {"status": "passed", "ref": "t"})

    def test_every_refusal_is_collected(self):
        def boom():
            raise SystemExit("ممنوع")
        self.assertEqual(export_audit._call(boom), ["ممنوع"])
        self.assertEqual(export_audit._call(lambda: 1 / 0), ["ZeroDivisionError: division by zero"])
        self.assertEqual(export_audit.report([("أ", boom), ("ب", lambda: [])]), 1)

    def test_pack_carries_what_guards_open(self):
        for d in ("work-start", "cards", "images", "clips"):
            (self.p / d).mkdir()
            (self.p / d / "x.json").write_text("{}")
        for f in ("film.mp4", "publish.json", "fal_ledger.json", "الفصول.txt", "thumb-a.jpg"):
            (self.p / f).write_text("{}")
        o = self.p / "pub"
        export_audit.pack(self.p, o)
        have = {str(x.relative_to(o)) for x in o.rglob("*") if x.is_file()}
        self.assertEqual(have, {"work-start/x.json", "cards/x.json", "images/x.json", "film.mp4", "publish.json", "الفصول.txt", "thumb-a.jpg"})


class Logo(unittest.TestCase):
    def test_logo_inside_tv_safe_area(self):
        x, y, d = film_checks.LOGO
        self.assertGreaterEqual(x, 0)
        self.assertLessEqual(x + d, 1920)
        self.assertLessEqual(y + d, 1080)


class Workflow(unittest.TestCase):
    def test_rehearsal_before_animation_and_before_sealing(self):
        wf = (ROOT / ".github/workflows/weekly-film.yml").read_text(encoding="utf-8")
        self.assertLess(wf.index("export_audit.py before proj"), wf.index("- name: ③ التحريك"))
        self.assertLess(wf.index("export_audit.py after pub"), wf.index("bash tools/seal.sh pub sealed"))


if __name__ == "__main__":
    unittest.main()
