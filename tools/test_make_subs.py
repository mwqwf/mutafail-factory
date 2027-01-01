# -*- coding: utf-8 -*-
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json
import tempfile
from pathlib import Path

import make_subs as s


class MakeSubsTests(unittest.TestCase):
    def test_vtt_and_srt_from_blocks(self):
        d = Path(tempfile.mkdtemp())
        blocks = [
            {"id": "d_001", "text": "سُيُوفٌ فِي اللَّيْلِ."},
            {"id": "d_002", "text": "فَمَنْ صَاحِبُ الرَّايَةِ؟"},
            {"id": "r_001", "text": "اشترك.", "reel_only": True},
        ]
        (d / "blocks.json").write_text(json.dumps(blocks, ensure_ascii=False), encoding="utf-8")
        vtt, srt = s.generate(str(d))
        vt, st = Path(vtt).read_text(encoding="utf-8"), Path(srt).read_text(encoding="utf-8")
        self.assertTrue(vt.startswith("WEBVTT"))
        self.assertIn("Language: ar", vt)
        self.assertIn("سُيُوفٌ فِي اللَّيْلِ.", vt)
        self.assertIn("فَمَنْ صَاحِبُ الرَّايَةِ؟", vt)
        self.assertNotIn("اشترك.", vt)
        self.assertIn("00:00:00,000 -->", st)
        self.assertIn("سُيُوفٌ فِي اللَّيْلِ.", st)
        # ترتيب الإشارات
        self.assertLess(vt.index("سُيُوفٌ"), vt.index("الرَّايَةِ"))

    def test_film_times_win_over_durations(self):
        d = Path(tempfile.mkdtemp())
        (d / "blocks.json").write_text(json.dumps([{"id": "d_001", "text": "أَ."}, {"id": "d_002", "text": "بَ."}], ensure_ascii=False), encoding="utf-8")
        (d / "film_bt.json").write_text(json.dumps({"d_001": [0, 2.0], "d_002": [5.5, 7.25]}), encoding="utf-8")
        _, srt = s.generate(str(d))
        self.assertIn("00:00:05,500 --> 00:00:07,250", Path(srt).read_text(encoding="utf-8"))

    def test_empty_project_fails(self):
        d = Path(tempfile.mkdtemp())
        with self.assertRaises(ValueError):
            s.generate(str(d))


if __name__ == "__main__":
    unittest.main()
