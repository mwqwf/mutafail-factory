# -*- coding: utf-8 -*-
"""قاعدة الحركة لكل لقطة (اختيار المالك 2026-12-21) بدل أرضية 75٪ المدفوعة."""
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
            d["generation_id"] = "g%d" % f
        d.update(extra)
        out.append(d); f += n
    return out


class PerShot(unittest.TestCase):
    def test_legacy_keeps_75(self):
        with self.assertRaises(ValueError):
            gate.check_motion(100, shots(("paid", 50, {}), ("free", 50, {})))
        gate.check_motion(100, shots(("paid", 75, {}), ("free", 25, {})))

    def test_madar_after_trial(self):
        m = shots(("paid", 30, {}), ("free", 50, {"class": "camera_ambient", "review": "عين: سليم"}),
                  ("free", 20, {"class": "map"}))
        gate.check_motion(100, m, trial=TRIAL)

    def test_no_trial_refused(self):
        m = shots(("paid", 30, {}), ("free", 70, {"class": "camera_ambient", "review": "سليم"}))
        with self.assertRaises(ValueError):
            gate.check_motion(100, m)

    def test_body_never_free(self):
        m = shots(("paid", 30, {}), ("free", 70, {"class": "body", "review": "سليم"}))
        with self.assertRaises(ValueError):
            gate.check_motion(100, m, trial=TRIAL)

    def test_body_free_only_by_named_owner_order(self):
        m = shots(("paid", 30, {}), ("free", 70, {"class": "body", "review": "سليم"}))
        gate.check_motion(100, m, trial=TRIAL, body_order="أمر المالك")
        m[1].pop("review")
        with self.assertRaises(ValueError):
            gate.check_motion(100, m, trial=TRIAL, body_order="أمر المالك")
        self.assertIsNone(gate.body_free_order("khaybar"))
        self.assertIsNone(gate.body_free_order(None))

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
