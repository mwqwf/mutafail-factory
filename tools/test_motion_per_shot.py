# -*- coding: utf-8 -*-
"""قاعدة التحريك المفيد وحده (أمر المالك 2026-12-29): لا نسبة مدفوعة، ولكل مدفوع سببه."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import production_review as gate  # noqa: E402

TRIAL = {"status": "passed", "ref": "ops/research/khaybar/madar_trial.md"}


def shots(*spec):
    out, f = [], 0
    for kind, n, extra in spec:
        d = {"kind": kind, "start_frame": f, "end_frame": f + n}
        if kind == "paid":
            d["generation_id"], d["why"] = "g%d" % f, "يثب على فرسه"
        d.update(extra)
        out.append(d); f += n
    return out


class PerShot(unittest.TestCase):
    def test_no_paid_floor(self):
        gate.check_motion(100, shots(("paid", 5, {}), ("free", 95, {"class": "camera_ambient", "review": "سليم"})), trial=TRIAL)
        gate.check_motion(100, shots(("free", 100, {"class": "body", "review": "سليم"})))

    def test_free_must_be_classed(self):
        with self.assertRaises(ValueError):
            gate.check_motion(100, shots(("paid", 50, {}), ("free", 50, {})))

    def test_every_frame_still_moves(self):
        with self.assertRaises(ValueError):
            gate.check_motion(101, shots(("paid", 50, {}), ("free", 50, {"class": "map"})))

    def test_paid_needs_reason(self):
        m = shots(("paid", 30, {"why": " "}), ("free", 70, {"class": "map"}))
        with self.assertRaises(ValueError):
            gate.check_motion(100, m)

    def test_madar_after_trial(self):
        m = shots(("paid", 30, {}), ("free", 50, {"class": "camera_ambient", "review": "عين: سليم"}),
                  ("free", 20, {"class": "map"}))
        gate.check_motion(100, m, trial=TRIAL)

    def test_no_trial_refused(self):
        m = shots(("paid", 30, {}), ("free", 70, {"class": "camera_ambient", "review": "سليم"}))
        with self.assertRaises(ValueError):
            gate.check_motion(100, m)

    def test_body_free_with_eye_review_only(self):
        m = shots(("paid", 30, {}), ("free", 70, {"class": "body", "review": "سليم"}))
        gate.check_motion(100, m, trial=TRIAL)
        m[1].pop("review")
        with self.assertRaises(ValueError):
            gate.check_motion(100, m, trial=TRIAL)

    def test_review_required(self):
        m = shots(("paid", 30, {}), ("free", 70, {"class": "light_life"}))
        with self.assertRaises(ValueError):
            gate.check_motion(100, m, trial=TRIAL)

    def test_cards_maps_free_without_trial(self):
        gate.check_motion(100, shots(("paid", 80, {}), ("free", 20, {"class": "card"})))

    def test_unknown_class(self):
        with self.assertRaises(ValueError):
            gate.check_motion(100, shots(("paid", 80, {}), ("free", 20, {"class": "x"})), trial=TRIAL)


if __name__ == "__main__":
    unittest.main()
