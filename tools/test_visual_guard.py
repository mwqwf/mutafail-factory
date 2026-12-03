# -*- coding: utf-8 -*-
import copy
import hashlib
import json
import tempfile
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import visual_guard as vg


def good_shot(sha="a" * 64, kind="clip"):
    return {"kind": kind, "asset": "clips/x.mp4", "asset_sha256": sha, "attempts": 1,
            "frames": {"start": {"t": 0.05, "seen": True}, "mid": {"t": 1.5, "seen": True}, "end": {"t": 2.9, "seen": True}},
            "checks": {c: "pass" for c in vg.CHECKS}, "defects": [], "verdict": "pass"}


def project(tmp, shots_review, reels=None):
    root = Path(tmp)
    (root / "shotlist.json").write_text(json.dumps([{"id": "s01"}, {"id": "s02"}]), encoding="utf-8")
    if reels is not None:
        (root / "reels.json").write_text(json.dumps(reels), encoding="utf-8")
    (root / "visual_review.json").write_text(json.dumps(
        {"reviewer": "x", "date": "2026-12-02", "shots": shots_review}), encoding="utf-8")
    return root


class VisualGuardTest(unittest.TestCase):
    def run_case(self, mutate=None, reels=None, extra=None):
        shots = {"s01": good_shot(), "s02": good_shot(kind="still")}
        shots.update(extra or {})
        if mutate:
            mutate(shots)
        with tempfile.TemporaryDirectory() as tmp:
            return vg.check(project(tmp, shots, reels))

    def test_positive(self):
        self.assertEqual(self.run_case(), [])

    def test_positive_with_reels(self):
        self.assertEqual(self.run_case(reels=[{"id": "r1", "blocks": []}], extra={"reel:r1": good_shot()}), [])

    def test_missing_shot(self):
        self.assertTrue(any("بلا فحص" in e for e in self.run_case(lambda s: s.pop("s02"))))

    def test_missing_reel(self):
        self.assertTrue(any("reel:r1" in e for e in self.run_case(reels=[{"id": "r1", "blocks": []}])))

    def test_defect_recorded(self):
        def m(s):
            s["s01"]["defects"] = ["مقيّدان مطروحان"]
            s["s01"]["checks"]["bound_or_prone"] = "fail"
            s["s01"]["verdict"] = "fail"
        errs = self.run_case(m)
        self.assertTrue(any("bound_or_prone" in e for e in errs) and any("عيوب" in e for e in errs))

    def test_frame_not_seen(self):
        def m(s):
            s["s01"]["frames"]["mid"]["seen"] = False
        self.assertTrue(any("mid" in e for e in self.run_case(m)))

    def test_missing_frame(self):
        def m(s):
            del s["s01"]["frames"]["end"]
        self.assertTrue(any("end" in e for e in self.run_case(m)))

    def test_missing_check(self):
        def m(s):
            del s["s01"]["checks"]["bare_feet_struggle"]
        self.assertTrue(any("bare_feet_struggle" in e for e in self.run_case(m)))

    def test_new_keys_required(self):
        self.assertIn("foe_not_glorified", vg.CHECKS)
        self.assertIn("no_false_sahabi_white", vg.CHECKS)

    def test_missing_foe_not_glorified(self):
        def m(s):
            del s["s01"]["checks"]["foe_not_glorified"]
        self.assertTrue(any("foe_not_glorified" in e for e in self.run_case(m)))

    def test_missing_no_false_sahabi_white(self):
        def m(s):
            del s["s01"]["checks"]["no_false_sahabi_white"]
        self.assertTrue(any("no_false_sahabi_white" in e for e in self.run_case(m)))

    def test_too_many_attempts(self):
        def m(s):
            s["s01"]["attempts"] = 3
        self.assertTrue(any("محاولات" in e for e in self.run_case(m)))

    def test_bad_sha(self):
        def m(s):
            s["s01"]["asset_sha256"] = "zz"
        self.assertTrue(any("بصمة" in e for e in self.run_case(m)))

    def test_sha_mismatch_after_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "clips").mkdir()
            (root / "clips/x.mp4").write_bytes(b"new bytes")
            shots = {"s01": good_shot(sha=hashlib.sha256(b"old bytes").hexdigest()), "s02": good_shot(kind="still")}
            shots["s02"]["asset"] = "nofile.jpg"
            project(tmp, shots)
            self.assertTrue(any("لا تطابق" in e for e in vg.check(root)))
            shots["s01"]["asset_sha256"] = hashlib.sha256(b"new bytes").hexdigest()
            project(tmp, shots)
            self.assertEqual(vg.check(root), [])

    def test_no_review_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "shotlist.json").write_text("[]", encoding="utf-8")
            self.assertTrue(vg.check(tmp))


if __name__ == "__main__":
    unittest.main()
