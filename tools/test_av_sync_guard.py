# -*- coding: utf-8 -*-
import copy
import json
import tempfile
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import av_sync_guard as ag


def words(start, n, dur=0.3, gap=0.02):
    out, t = [], start
    for i in range(n):
        out.append({"w": "ك%d" % i, "start": round(t, 2), "end": round(t + dur, 2)})
        t += dur + gap
    return out


def timeline():
    w1 = words(0.0, 8)
    w2 = words(4.0, 8)
    return {
        "blocks": [
            {"id": "d_001", "start": 0.0, "end": w1[-1]["end"], "words": w1},
            {"id": "d_002", "start": 4.0, "end": w2[-1]["end"], "words": w2},
        ],
        "shots": [
            {"id": "s01", "start": 0.0, "end": 3.8, "kind": "clip", "clip_dur": 3.8, "blocks": ["d_001"]},
            {"id": "s02", "start": 3.8, "end": 6.6, "kind": "clip", "clip_dur": 2.8, "blocks": ["d_002"]},
        ],
        "sfx": [{"id": "c01", "t": 1.0, "action_t": 1.1, "anchor_block": "d_001"}],
    }


def review():
    return {"reviewer": "x", "date": "2026-12-02", "speaker_actions": "n/a",
            "sentences": {
                "d_001": {"frame_t": 1.0, "sees": "فارس يلوّح", "matches": True, "visible_at": 0.2, "spoken_at": 0.0},
                "d_002": {"frame_t": 4.5, "sees": "خيل", "matches": True, "visible_at": 4.0, "spoken_at": 4.0}},
            "sfx": {"c01": {"frame_t": 1.1, "sees": "سيف يُسَلّ", "matches": True, "visible_action_t": 1.1, "cue_t": 1.0}}}


class AvSyncTest(unittest.TestCase):
    def tl_errs(self, m=None):
        tl = timeline()
        if m:
            m(tl)
        return ag.check_timeline(tl)

    def rv_errs(self, m=None, tl=None):
        tl = tl or timeline()
        rv = review()
        if m:
            m(rv)
        return ag.check_review(tl, rv, ag.pivotal_blocks(tl, []))

    def test_positive(self):
        self.assertEqual(self.tl_errs(), [])
        self.assertEqual(self.rv_errs(), [])

    def test_picture_starts_late(self):
        def m(t):
            t["shots"][0]["start"] = 0.6
        self.assertTrue(any("تبدأ بعد" in e for e in self.tl_errs(m)))

    def test_picture_too_early(self):
        def m(t):
            t["blocks"][1]["start"] = 5.2
            t["blocks"][1]["words"] = words(5.2, 8)
            t["blocks"][1]["end"] = t["blocks"][1]["words"][-1]["end"]
            t["shots"][1]["end"] = 8.0
            t["shots"][1]["clip_dur"] = 4.2
        self.assertTrue(any("تسبق" in e for e in self.tl_errs(m)))

    def test_continuing_sentence_in_same_shot_not_lead_error(self):
        def m(t):
            t["blocks"][1]["start"] = 5.6
            t["blocks"][1]["words"] = words(5.6, 6)
            t["blocks"][1]["end"] = t["blocks"][1]["words"][-1]["end"]
            t["shots"] = [{"id": "s01", "start": 0.0, "end": 8.0, "kind": "clip", "clip_dur": 8.0, "blocks": ["d_001", "d_002"]}]
        self.assertFalse(any("تسبق" in e for e in self.tl_errs(m)))

    def test_duration_does_not_cover(self):
        def m(t):
            t["shots"][1]["end"] = 5.5
            t["shots"][1]["clip_dur"] = 1.7
        self.assertTrue(any("لا تغطي" in e for e in self.tl_errs(m)))

    def test_freeze(self):
        def m(t):
            t["shots"][1]["clip_dur"] = 2.0
        self.assertTrue(any("تجمّد" in e for e in self.tl_errs(m)))

    def test_freeze_covered_by_declared_kb3d_fill(self):
        def m(t):
            t["shots"][1]["clip_dur"] = 2.0
            t["shots"][1]["fill_kb3d_s"] = t["shots"][1]["end"] - t["shots"][1]["start"] - 2.0
        self.assertFalse(any("تجمّد" in e for e in self.tl_errs(m)))

    def test_kb3d_fill_cap(self):
        def m(t):
            t["shots"][1]["clip_dur"] = 0.5
            t["shots"][1]["fill_kb3d_s"] = 7.0
        self.assertTrue(any("سقف" in e for e in self.tl_errs(m)))

    def test_long_silent_hold(self):
        def m(t):
            t["shots"][1]["end"] = 9.0
            t["shots"][1]["clip_dur"] = 5.2
        self.assertTrue(any("بصمت" in e for e in self.tl_errs(m)))
        def ok(t):
            m(t)
            t["shots"][1]["hold_reason"] = "ختام"
        self.assertEqual(self.tl_errs(ok), [])

    def test_cut_mid_sentence(self):
        def m(t):
            t["shots"][0]["end"] = 1.25
            t["shots"][0]["clip_dur"] = 1.25
            t["shots"].insert(1, {"id": "s01b", "start": 1.25, "end": 3.8, "kind": "clip", "clip_dur": 2.55, "blocks": ["d_001"]})
        self.assertTrue(any("منتصف جملة" in e for e in self.tl_errs(m)))

    def test_cut_in_pause_ok(self):
        def m(t):
            w = t["blocks"][0]["words"]
            w[4]["start"] += 0.4
            for x in w[5:]:
                x["start"] += 0.4
                x["end"] += 0.4
            t["blocks"][0]["end"] = w[-1]["end"]
            cut = round((w[3]["end"] + w[4]["start"]) / 2, 2)
            t["shots"][0]["end"] = cut
            t["shots"][0]["clip_dur"] = cut
            t["shots"].insert(1, {"id": "s01b", "start": cut, "end": 3.8, "kind": "clip", "clip_dur": 3.8 - cut, "blocks": ["d_001"]})
        self.assertEqual(self.tl_errs(m), [])

    def test_gap_without_pause(self):
        def m(t):
            for k in ("start", "end"):
                t["blocks"][1][k] += 3
            t["blocks"][1]["words"] = words(7.0, 8)
            t["shots"][1]["start"] = 3.8
            t["shots"][1]["end"] = 10
            t["shots"][1]["clip_dur"] = 6.2
            t["shots"][1]["hold_reason"] = "x"
        self.assertTrue(any("فراغ" in e for e in self.tl_errs(m)))

    def test_sfx_off_action(self):
        def m(t):
            t["sfx"][0]["t"] = 2.0
        self.assertTrue(any("المؤثر يبعد" in e for e in self.tl_errs(m)))

    def test_review_missing_sentence(self):
        def m(r):
            del r["sentences"]["d_001"]
        self.assertTrue(any("بلا معاينة" in e for e in self.rv_errs(m)))

    def test_review_mismatch(self):
        def m(r):
            r["sentences"]["d_001"]["matches"] = False
        self.assertTrue(any("لا تطابق" in e for e in self.rv_errs(m)))

    def test_review_anchor_offset(self):
        def m(r):
            r["sentences"]["d_002"]["visible_at"] = 6.0
        self.assertTrue(any("يبعد عن نطقه" in e for e in self.rv_errs(m)))

    def test_review_sfx_missing(self):
        def m(r):
            r["sfx"] = {}
        self.assertTrue(any("مؤثر بلا معاينة" in e for e in self.rv_errs(m)))

    def test_review_speaker_actions_required(self):
        def m(r):
            del r["speaker_actions"]
        self.assertTrue(any("speaker_actions" in e for e in self.rv_errs(m)))

    def test_files_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(ag.check(tmp))
            (Path(tmp) / "av_timeline.json").write_text(json.dumps(timeline()), encoding="utf-8")
            self.assertTrue(any("av_sync_review" in e for e in ag.check(tmp)))
            (Path(tmp) / "av_sync_review.json").write_text(json.dumps(review()), encoding="utf-8")
            self.assertEqual(ag.check(tmp), [])


if __name__ == "__main__":
    unittest.main()
