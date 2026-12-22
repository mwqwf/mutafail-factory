# -*- coding: utf-8 -*-
"""إعادة أصل 4K من نسخة المراجعة، وفصول يوتيوب على أزمنة الفيلم نفسه (خيبر 2026-12-22)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import export_audit  # noqa: E402
import master4k  # noqa: E402


class Reviewed(unittest.TestCase):
    def files(self, d, patch):
        for n, v in (("film_review_notes.json", {"source_sha256": "a", "patch_sha256": "b", "face_review": "عوين"}),
                     ("master_source.json", {"source_sha256": "a", "patch_sha256": patch}),
                     ("facts.json", {"sha256": "x", "format": "film", "motion": {}, "free_motion_trial": None, "frames": 1})):
            (d / n).write_text(json.dumps(v), "utf-8")

    def test_binds_the_real_fingerprint(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            self.files(d, "b")
            self.assertEqual(export_audit.reviewed(d, d / "facts.json"), 0)
            r = json.loads((d / "film.review.json").read_text("utf-8"))
            self.assertEqual((r["sha256"], r["face_review"]), ("x", "عوين"))
            self.assertNotIn("source_sha256", r)

    def test_refuses_another_patch(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            self.files(d, "c")
            self.assertEqual(export_audit.reviewed(d, d / "facts.json"), 1)
            self.assertFalse((d / "film.review.json").exists())

    def test_wrong_review_copy_is_refused(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            (d / "film_patch.json").write_text(json.dumps({"film_sha256": "0", "patches": []}), "utf-8")
            (d / "r.mp4").write_bytes(b"x")
            with self.assertRaises(SystemExit):
                master4k.from_review(d / "r.mp4", d)


class Chapters(unittest.TestCase):
    def test_uses_the_films_own_times(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            (d / "blocks.json").write_text(json.dumps([{"id": "a"}, {"id": "b"}]), "utf-8")
            (d / "s.json").write_text(json.dumps([{"id": "a", "title": "أول"}, {"id": "b", "title": "ثان"}]), "utf-8")
            (d / "film_bt.json").write_text(json.dumps({"a": [0, 40], "b": [50.476, 60]}), "utf-8")
            subprocess.run([sys.executable, str(HERE / "chapters.py"), t, str(d / "s.json")], check=True, capture_output=True)
            self.assertIn("0:50 ثان", (d / "الفصول.txt").read_text("utf-8"))


if __name__ == "__main__":
    unittest.main()
