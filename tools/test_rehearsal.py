# -*- coding: utf-8 -*-
"""التجربة لا تتسرّب إلى الرفع، والمقطع القديم باسمه نفسه لا يدخل الفيلم."""
import json
import tempfile
import unittest
from pathlib import Path

import export_audit
import rehearsal


def w(p, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.p = Path(self.t.name)
        for i in ("S1", "S2"):
            (self.p / "clips").mkdir(exist_ok=True)
            (self.p / "clips" / (i + ".mp4")).write_bytes(i.encode())
        (self.p / "clips/S1_reuse.mp4").write_bytes(b"old")
        w(self.p / "shots.json", [{"id": i, "kind": "live", "file": "I1"} for i in ("S1", "S2", "S3")])
        w(self.p / "motion_classes.json", {"shots": [
            {"id": "S1", "clip_sha256": export_audit.sha(self.p / "clips/S1.mp4")}, {"id": "S2", "clip_sha256": "0" * 64}, {"id": "S3"}]})

    def tearDown(self):
        self.t.cleanup()

    def test_old_clip_removed_accepted_kept(self):
        self.assertEqual(export_audit.stale_clips(self.p), (["S2"], ["S3"]))
        self.assertEqual(export_audit.clips(self.p), 3)
        self.assertEqual([x.name for x in (self.p / "clips").iterdir()], ["S1.mp4"])

    def test_fill_makes_missing_fingerprint_cards(self):
        w(self.p / "shots.json", [])
        w(self.p / "motion_classes.json", {"shots": []})
        w(self.p / "shotlist.json", [])
        w(self.p / "fingerprint.json", {"source_cards": [{"asset": "cards/c1.png"}, {"asset": ""}]})
        self.assertEqual(rehearsal.fill(self.p), 0)
        self.assertTrue((self.p / "cards/c1.png").is_file())
        self.assertEqual(json.loads((self.p / rehearsal.MARK).read_text())["cards"], ["cards/c1.png"])

    def test_fill_makes_missing_map_layers(self):
        w(self.p / "shots.json", [{"id": "S1", "kind": "map", "file": "M1.jpg", "map": {"layers": [{"file": "map/a.png", "tail": [100, 900]}]}}])
        w(self.p / "motion_classes.json", {"shots": [{"id": "S1"}]})
        w(self.p / "shotlist.json", [])
        self.assertEqual(len(export_audit.missing_files(self.p)), 2)
        self.assertEqual(rehearsal.fill(self.p), 0)
        self.assertEqual(export_audit.missing_files(self.p), [])

    def test_moved_map_label_keeps_rehearsal_other_change_does_not(self):
        def shots(x, word="a"):
            return [{"id": "S1", "map": {"labels": [{"text": "t", "x": x, "word": word}]}}]
        w(self.p / "blocks.json", [])
        w(self.p / "shots.json", shots(1))
        rec = self.p / "ok.json"
        w(rec, {"content": rehearsal.content_key(self.p)})
        self.assertEqual(rehearsal.matches(self.p, rec), 0)
        w(self.p / "shots.json", shots(9))
        self.assertEqual(rehearsal.matches(self.p, rec), 1)
        w(self.p / "rehearsed_shots.json", shots(1))
        self.assertEqual(rehearsal.matches(self.p, rec), 0)
        w(self.p / "shots.json", shots(9, "b"))
        self.assertEqual(rehearsal.matches(self.p, rec), 1)

    def test_reviews_need_rehearsal_mark(self):
        self.assertEqual(rehearsal.reviews(self.p, self.p / "x.json"), 1)
        self.assertFalse((self.p / "film.review.json").exists())

    def test_publish_refuses_rehearsal_first(self):
        src = (Path(__file__).parent / "publish_youtube.py").read_text(encoding="utf-8")
        body = src[src.index("def main():"):]
        self.assertLess(body.index("REHEARSAL.json"), body.index("publish.json"))

    def test_reviewed_receipt_only_for_placeholder_pixels(self):
        w(self.p / "blocks.json", [])
        note = "البقع الملوّنة المؤقتة، وقيس على المقاطع الحقيقية فاجتاز بلا ملاحظة"
        r = {"run": 1, "content": rehearsal.content_key(self.p), "findings": {"shot_image_gate": note}}
        gone = self.p / "none.json"
        w(self.p / "rehearsal_review.json", r)
        self.assertEqual(rehearsal.matches(self.p, gone), 0)
        w(self.p / "rehearsal_review.json", dict(r, findings={"shot_image_gate": note, "الحقوق": note}))
        self.assertEqual(rehearsal.matches(self.p, gone), 1)
        w(self.p / "rehearsal_review.json", dict(r, content="x"))
        self.assertEqual(rehearsal.matches(self.p, gone), 1)

    def test_workflow_never_uploads_rehearsal_payload(self):
        y = (Path(__file__).parents[1] / ".github/workflows/weekly-film.yml").read_text(encoding="utf-8")
        s = y[y.index("- name: ⑥ حمولة"):y.index("- name: ⑥ب")]
        self.assertLess(s.index("ولا تُرفع"), s.index("gh release upload"))


if __name__ == "__main__":
    unittest.main()
