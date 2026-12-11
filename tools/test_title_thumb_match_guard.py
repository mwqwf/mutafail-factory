# -*- coding: utf-8 -*-
"""اختبارات حارس توافق العنوان والمصغّرة."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import title_thumb_match_guard as g


def write(root, name, data):
    path = Path(root) / name
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def thumbs(*ids):
    return {
        "thumbs": [
            {"id": i, "file": f"{i}.jpg", "text": [f"نص {i}"]}
            for i in ids
        ]
    }


def pair(i, title, reason="يكمل المشهد ولا يكرر النص", text=None):
    return {
        "id": i,
        "thumb_file": f"{i}.jpg",
        "thumb_text": text if text is not None else f"نص {i}",
        "title": title,
        "complement_reason": reason,
    }


def valid_pairs():
    return [
        pair("A", "عنوان أول مستقل عن النص"),
        pair("B", "عنوان ثانٍ يسأل عن العلة"),
        pair("C", "عنوان ثالث يكمل المشهد"),
    ]


class TitleThumbMatchGuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_reel_skips_without_titles(self):
        write(self.root, "thumbs.json", thumbs("A", "B"))
        g.check_project(self.root, kind="reel")

    def test_missing_titles_file_fails(self):
        write(self.root, "thumbs.json", thumbs("A", "B"))
        with self.assertRaises(ValueError) as ctx:
            g.check_project(self.root)
        self.assertIn("titles.json", str(ctx.exception))

    def test_missing_thumbs_file_fails(self):
        write(self.root, "titles.json", {"pairs": valid_pairs()})
        with self.assertRaises(ValueError) as ctx:
            g.check_project(self.root)
        self.assertIn("thumbs.json", str(ctx.exception))

    def test_count_mismatch_fails(self):
        write(self.root, "thumbs.json", thumbs("A", "B", "C"))
        write(self.root, "titles.json", {"pairs": valid_pairs()[:2]})
        with self.assertRaises(ValueError) as ctx:
            g.check_project(self.root)
        self.assertRegex(str(ctx.exception), r"عدد|لا يساوي")

    def test_duplicate_titles_fail(self):
        write(self.root, "thumbs.json", thumbs("A", "B", "C"))
        rows = valid_pairs()
        rows[2]["title"] = rows[0]["title"]
        write(self.root, "titles.json", {"pairs": rows})
        with self.assertRaises(ValueError) as ctx:
            g.check_project(self.root)
        self.assertRegex(str(ctx.exception), r"تطابق|مكرر")

    def test_duplicate_titles_after_normalization_fail(self):
        write(self.root, "thumbs.json", thumbs("A", "B", "C"))
        rows = valid_pairs()
        rows[1]["title"] = "  " + rows[0]["title"] + "  "
        write(self.root, "titles.json", {"pairs": rows})
        with self.assertRaises(ValueError) as ctx:
            g.check_project(self.root)
        self.assertRegex(str(ctx.exception), r"تطابق|مكرر")

    def test_missing_complement_reason_fails(self):
        write(self.root, "thumbs.json", thumbs("A", "B", "C"))
        rows = valid_pairs()
        rows[1]["complement_reason"] = "  "
        write(self.root, "titles.json", {"pairs": rows})
        with self.assertRaises(ValueError) as ctx:
            g.check_project(self.root)
        self.assertRegex(str(ctx.exception), r"تكامل|مبرر")

    def test_missing_thumb_text_fails(self):
        write(self.root, "thumbs.json", thumbs("A", "B", "C"))
        rows = valid_pairs()
        rows[0]["thumb_text"] = ""
        write(self.root, "titles.json", {"pairs": rows})
        with self.assertRaises(ValueError) as ctx:
            g.check_project(self.root)
        self.assertRegex(str(ctx.exception), r"نص المصغ")

    def test_title_over_50_fails(self):
        write(self.root, "thumbs.json", thumbs("A", "B", "C"))
        rows = valid_pairs()
        rows[2]["title"] = "س" * 51
        write(self.root, "titles.json", {"pairs": rows})
        with self.assertRaises(ValueError) as ctx:
            g.check_project(self.root)
        self.assertRegex(str(ctx.exception), r"50")

    def test_uncovered_thumb_fails(self):
        write(self.root, "thumbs.json", thumbs("A", "B", "C"))
        rows = valid_pairs()
        rows[2]["id"] = "A"
        rows[2]["thumb_file"] = "A.jpg"
        write(self.root, "titles.json", {"pairs": rows})
        with self.assertRaises(ValueError) as ctx:
            g.check_project(self.root)
        self.assertRegex(str(ctx.exception), r"زوج|مصغ")

    def test_valid_pairs_pass(self):
        write(self.root, "thumbs.json", thumbs("A", "B", "C"))
        write(self.root, "titles.json", {"pairs": valid_pairs()})
        g.check_project(self.root)
        g.check_project(self.root, kind="film")

    # مجلّدا أبي محجن وأبي جندل على حاسوب الوكيل لا في المستودع؛ يُفحصان حيث وُجدا، ومنطق الحارس مغطّى بالاختبارات أعلاه
    REAL = [Path("/workspace/abu-mihjan-thumbs-2026-12-03"), Path("/workspace/abu-jandal-thumbs-2026-12-03")]

    @unittest.skipUnless(all(p.is_dir() for p in REAL), "مجلّدا المصغّرات الحقيقيّان خارج المستودع وغير موجودين هنا")
    def test_real_mihjan_and_jandal_folders_pass(self):
        for root in self.REAL:
            g.check_project(root)

    def test_production_review_calls_guard_on_film_export(self):
        src = Path(__file__).resolve().parent.joinpath("production_review.py").read_text(encoding="utf-8")
        self.assertIn("title_thumb_match_guard", src)
        self.assertIn("check_export", src)
        # يُستدعى عند تصدير الفيلم الطويل لا الريل
        self.assertRegex(src, r'format.*=.*["\']film["\'].*\n(?:.*\n){0,8}.*title_thumb_match_guard')


if __name__ == "__main__":
    unittest.main()
