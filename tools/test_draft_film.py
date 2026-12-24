# -*- coding: utf-8 -*-
"""اختبار مسودة الفيلم: خطة القطع مطابقة للمونتاج، والمسودة بطول الفيلم، وتكشف رجوع المشهد."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

import draft_film as D


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


class PiecesTest(unittest.TestCase):
    SHOTS = [{"id": "A", "file": "X"}, {"id": "B", "file": "X"}]

    def test_body_length_is_shot_length(self):
        out = D.pieces(self.SHOTS, {"A": (0, 9.0), "B": (9.0, 11.0)}, {"A": 6.0, "B": 6.0}, 0.48)
        self.assertAlmostEqual(sum(p[3] for p in out["A"]), 9.0, places=3)
        self.assertAlmostEqual(sum(p[3] for p in out["B"]), 2.0, places=3)

    def test_starts_after_handle(self):
        out = D.pieces(self.SHOTS, {"A": (0, 3.0), "B": (3.0, 5.0)}, {"A": 6.0, "B": 6.0}, 0.48)
        self.assertAlmostEqual(out["A"][0][2], 0.48, places=3)


class DraftTest(unittest.TestCase):
    def test_build_keeps_total_time_with_tail_and_still(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t); (p / "clips").mkdir(); (p / "images").mkdir()
            ff("-f", "lavfi", "-i", "testsrc2=s=320x180:r=24", "-t", "2", "-pix_fmt", "yuv420p", str(p / "clips/A.mp4"))
            ff("-f", "lavfi", "-i", "testsrc=s=320x180", "-frames:v", "1", str(p / "images/Y.jpg"))
            (p / "shots.json").write_text(json.dumps([{"id": "A", "file": "X", "kind": "live"}, {"id": "B", "file": "Y", "kind": "kb3d"}]))
            (p / "av_timeline.json").write_text(json.dumps({"shots": [{"id": "A", "start": 0, "end": 5.3}, {"id": "B", "start": 5.3, "end": 8.0}]}))
            D.build(p, p / "d.mp4")
            self.assertAlmostEqual(D._dur(p / "d.mp4"), 8.0, delta=0.25)

    def test_link_margin_is_restored(self):
        import asset_uniqueness_guard as g
        before, seen = g.CONT_INL, []
        keep = g.check_media
        g.check_media = lambda *a, **k: seen.append(g.CONT_INL)
        try:
            self.assertEqual(D.repeats(Path("x"), []), [])
        finally:
            g.check_media = keep
        self.assertEqual(seen, [D.LINK_MIN])
        self.assertEqual(g.CONT_INL, before)


if __name__ == "__main__":
    unittest.main()
