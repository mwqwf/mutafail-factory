# -*- coding: utf-8 -*-
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import voice_chapters as V  # noqa: E402


class VoiceChapters(unittest.TestCase):
    def test_silences_need_length(self):
        db = np.array([-20.] * 20 + [-60.] * 30 + [-20.] * 20 + [-60.] * 4 + [-20.] * 10)
        self.assertEqual(V.silences(db), [(0.2, 0.5)])

    def test_boundary_goes_to_near_long_pause_not_inner_ellipsis(self):
        sil = [(1.0, 1.6), (3.0, 3.8), (5.0, 5.2), (7.0, 7.7)]
        self.assertEqual(V.choose([3.3, 7.4], sil), [(3.0, 3.8), (7.0, 7.7)])

    def test_too_few_silences_is_an_error(self):
        with self.assertRaises(ValueError):
            V.choose([1.0, 2.0], [(1.0, 1.2)])

    def test_spans_keep_pause_minus_montage_gap(self):
        (s0, e0), (s1, e1) = V.spans([(2.0, 3.0)], 0.1, 5.0, 5.1)
        self.assertAlmostEqual(s1 - e0, V.MONT_GAP)      # الفاصل الذي يضيفه المونتاج يعيد السكتة كما كانت
        self.assertAlmostEqual(s1, 2.96)
        self.assertEqual(e1, 5.1)

    def test_short_pause_never_overlaps(self):
        (_, e0), (s1, _) = V.spans([(2.0, 2.06)], 0, 4, 4)
        self.assertLessEqual(e0, s1)

    def test_tempo_slows_only_fast_chapters_within_limit(self):
        self.assertEqual(V.tempo_for(80, 60, 5, 86), 1.0)          # أبطأ من المطلوب فلا يُمسّ
        self.assertEqual(V.tempo_for(200, 60, 5, 86), 0.90)        # الحدّ الأقصى للإبطاء
        t = V.tempo_for(90, 58, 5, 86)
        self.assertAlmostEqual(90 * 60 / (58 / t + 5 * V.MONT_GAP), 86, delta=0.2)

    def test_moved_block_keeps_its_recording(self):
        now = [{"id": "a", "text": "ثالثة"}, {"id": "b", "text": "أولى"}, {"id": "c", "text": "ثانية"}]
        got = V.sheet_order(now, {"a": "c", "b": "a", "c": "b"})
        self.assertEqual([(x["text"], x["out"]) for x in got], [("أولى", "b"), ("ثانية", "c"), ("ثالثة", "a")])
        with self.assertRaises(ValueError):
            V.sheet_order(now, {"a": "b"})


if __name__ == "__main__":
    unittest.main()
