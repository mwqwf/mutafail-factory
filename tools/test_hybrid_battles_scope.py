import unittest
from copy import deepcopy

import production_review as gate

class HybridScopeTest(unittest.TestCase):
    def setUp(self):
        self.slug = "short-arnat-cup-2026-12-04"
        self.rid, self.film, sha = gate.HYBRID_SCOPE[self.slug]
        self.file = self.rid + ".mp4"
        self.approval = {"channel": "history", "channel_id": gate.CHANNELS["history"],
                         "sha256": {"script.md": sha}}
        self.meta = {"slug": self.slug, "reels": [{"file": self.file, "privacy": "private",
                     "description": "https://youtu.be/" + self.film}]}
        self.report = {"format": "reel", "reel_id": self.rid, "motion_exception": gate.HYBRID_EXCEPTION}
        self.all_free = [{"start_frame": 0, "end_frame": 100, "kind": "free"}]

    def test_exact_scope(self):
        self.assertTrue(gate.hybrid_motion_allowed(self.meta, self.approval, self.report, self.file))
        gate.check_motion(100, self.all_free, allow_hybrid=True)

    def test_filename_title_context_script_and_privacy_are_not_transferable(self):
        for report in [dict(self.report, format="film"), dict(self.report, reel_id="other"),
                       dict(self.report, motion_exception="other")]:
            self.assertFalse(gate.hybrid_motion_allowed(self.meta, self.approval, report, self.file))
        self.assertFalse(gate.hybrid_motion_allowed(self.meta, self.approval, self.report, "film.mp4"))
        for meta in [dict(self.meta, slug="other"), dict(self.meta, publishAt="soon")]:
            self.assertFalse(gate.hybrid_motion_allowed(meta, self.approval, self.report, self.file))
        for mismatched in [{"privacy":"public"}, {"description":"https://youtu.be/mismatch"}]:
            meta = deepcopy(self.meta); meta["reels"][0].update(mismatched)
            self.assertFalse(gate.hybrid_motion_allowed(meta, self.approval, self.report, self.file))
        approval = dict(self.approval, sha256={"script.md": "different"})
        self.assertFalse(gate.hybrid_motion_allowed(self.meta, approval, self.report, self.file))

    def test_exact_narrator_revision_does_not_extend_to_the_other_reel(self):
        approval = dict(self.approval, sha256={"script.md": "32afd3a71515e5aa137719c4eafd215b9867a12430e287a6546199ab95f307c4"})
        self.assertTrue(gate.hybrid_motion_allowed(self.meta, approval, self.report, self.file))
        wrong = dict(self.meta, slug="short-khalid-hadir-2026-12-04")
        self.assertIsNone(gate.hybrid_scope(wrong, approval))
        public = deepcopy(self.meta)
        public["reels"][0]["privacy"] = "public"
        self.assertFalse(gate.hybrid_motion_allowed(public, approval, self.report, self.file))

    def test_motion_path_and_normal_threshold_still_checked(self):
        with self.assertRaises(ValueError):
            gate.check_motion(100, self.all_free)
        with self.assertRaises(ValueError):
            gate.check_motion(100, [dict(self.all_free[0], start_frame=1)], allow_hybrid=True)
        with self.assertRaises(ValueError):
            gate.check_motion(100, [dict(self.all_free[0], end_frame=99)], allow_hybrid=True)
        with self.assertRaises(ValueError):
            gate.check_motion(100, [dict(self.all_free[0], kind="paid")], allow_hybrid=True)
        gate.check_motion(100, [dict(self.all_free[0], end_frame=75, kind="paid", generation_id="signed"),
                               dict(self.all_free[0], start_frame=75)])
