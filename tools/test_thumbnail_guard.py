# -*- coding: utf-8 -*-
"""اختبارات حارس المصغّرات: يفشل للظلمة والضعف والدقة المنخفضة والنص الطويل، ويمرّ للوصفة الناجحة."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import thumbnail_guard as tg


def solid(path, size, color, blur=0):
    im = Image.new("RGB", size, color)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    im.save(path, quality=95)
    return path


def contrast_bars(path, size=(1920, 1080), blur=0):
    """صورة ساطعة عالية التباين وحادّة بما يكفي لوصفة الناجحات (بعد تركيب النص)."""
    im = Image.new("RGB", size, (210, 200, 160))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, size[0], size[1] // 2], fill=(120, 190, 230))
    d.ellipse([size[0] // 2, size[1] // 5, size[0] - 80, size[1] - 40], fill=(30, 20, 15))
    d.rectangle([80, size[1] // 2, 400, size[1] - 80], fill=(160, 70, 20))
    # حواف نص أصفر حادّ كالمصغّرة المركّبة
    d.rectangle([80, 70, 820, 280], fill=(0, 0, 0))
    d.rectangle([96, 86, 804, 264], fill=(255, 242, 0))
    d.rectangle([110, 150, 790, 175], fill=(0, 0, 0))
    step = 8
    for x in range(0, size[0], step):
        d.line([(x, size[1] // 2), (x + 40, size[1] - 1)], fill=(40, 30, 20), width=1)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    im.save(path, quality=95)
    return path


def review(path, items):
    payload = {
        "inspected_at": "2026-12-03T08:00:00+01:00",
        "inspector": "اختبار",
        "items": items,
    }
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    return path


def item(file, passed=True, **extra):
    row = {
        "id": Path(file).stem,
        "file": file,
        "passed": passed,
        "readable_at_160": True,
        "hook": "عنصر مشوق واضح في الاختبار",
        "prohibitions_ok": True,
        "no_logo": True,
        "shows_opponent_face": False,
        "notes": "فحص اختبار",
    }
    row.update(extra)
    return row


class ThumbnailGuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write_project(self, files, texts, items=None, title="عنوان قصير"):
        thumbs = []
        for i, (name, _) in enumerate(files):
            thumbs.append({"id": chr(65 + i), "file": name, "text": texts[i]})
        (self.root / "thumbs.json").write_text(
            json.dumps({"title": title, "thumbs": thumbs}, ensure_ascii=False),
            encoding="utf-8",
        )
        if items is None:
            items = [item(name) for name, _ in files]
        review(self.root / "thumbnail_review.json", items)

    def test_dark_image_fails(self):
        p = solid(self.root / "dark.jpg", (1920, 1080), (18, 16, 20))
        err = tg.check_image(p, ["نص قصير"])
        self.assertIsNotNone(err)
        self.assertIn("سطوع", err)

    def test_low_contrast_fails(self):
        p = solid(self.root / "flat.jpg", (1920, 1080), (160, 160, 160))
        err = tg.check_image(p, ["نص قصير"])
        self.assertIsNotNone(err)
        self.assertIn("تباين", err)

    def test_blurry_image_fails(self):
        p = contrast_bars(self.root / "blur.jpg", blur=12)
        err = tg.check_image(p, ["نص قصير"])
        self.assertIsNotNone(err)
        self.assertIn("حدّة", err)

    def test_low_resolution_fails(self):
        p = contrast_bars(self.root / "hd.jpg", size=(1280, 720))
        err = tg.check_image(p, ["نص قصير"])
        self.assertIsNotNone(err)
        self.assertIn("دقة", err)

    def test_too_many_words_fails(self):
        p = contrast_bars(self.root / "ok.jpg")
        err = tg.check_image(p, ["هذا نص طويل يزيد عن أربع كلمات"])
        self.assertIsNotNone(err)
        self.assertIn("كلمات", err)

    def test_winning_recipe_passes_image_metrics(self):
        p = contrast_bars(self.root / "win.jpg")
        self.assertIsNone(tg.check_image(p, ["جاء مقيدا"]))

    def test_word_count_punctuation(self):
        self.assertEqual(tg.word_count(["فانصرفوا… كذاب!"]), 2)
        self.assertEqual(tg.word_count(["هل جاءك", "جبريل؟"]), 3)
        self.assertEqual(tg.word_count(["من هذا الفارس"]), 3)
        self.assertEqual(tg.word_count(["هذا نص من خمس كلمات"]), 5)

    def test_project_missing_review_fails(self):
        contrast_bars(self.root / "a.jpg")
        contrast_bars(self.root / "b.jpg")
        (self.root / "thumbs.json").write_text(
            json.dumps({"thumbs": [
                {"id": "A", "file": "a.jpg", "text": ["سؤال"]},
                {"id": "B", "file": "b.jpg", "text": ["جواب"]},
            ]}, ensure_ascii=False),
            encoding="utf-8",
        )
        with self.assertRaises(ValueError) as ctx:
            tg.check_project(self.root)
        self.assertTrue("فحص بصري" in str(ctx.exception) or "البصري" in str(ctx.exception))

    def test_project_failed_visual_item_fails(self):
        contrast_bars(self.root / "a.jpg")
        contrast_bars(self.root / "b.jpg")
        self.write_project(
            [("a.jpg", None), ("b.jpg", None)],
            [["جاء مقيدا"], ["ردوه"]],
            items=[item("a.jpg"), item("b.jpg", passed=False, notes="وجه صحابي")],
        )
        with self.assertRaises(ValueError) as ctx:
            tg.check_project(self.root)
        self.assertIn("البصري", str(ctx.exception))

    def test_project_good_thumbs_pass(self):
        contrast_bars(self.root / "a.jpg")
        contrast_bars(self.root / "b.jpg")
        contrast_bars(self.root / "c.jpg")
        self.write_project(
            [("a.jpg", None), ("b.jpg", None), ("c.jpg", None)],
            [["جاء مقيدا"], ["ردوه"], ["كيف ترده"]],
        )
        tg.check_project(self.root)

    def test_long_title_fails(self):
        contrast_bars(self.root / "a.jpg")
        contrast_bars(self.root / "b.jpg")
        long_title = "قصة أبي جندل: عمر يدني سيفه منه فماذا فعل أمام أبيه؟"
        self.assertGreater(len(long_title), 50)
        self.write_project(
            [("a.jpg", None), ("b.jpg", None)],
            [["جاء مقيدا"], ["ردوه"]],
            title=long_title,
        )
        with self.assertRaises(ValueError) as ctx:
            tg.check_project(self.root)
        self.assertIn("50", str(ctx.exception))


    def test_opponent_face_without_dignity_check_fails(self):
        contrast_bars(self.root / "a.jpg")
        contrast_bars(self.root / "b.jpg")
        self.write_project(
            [("a.jpg", None), ("b.jpg", None)],
            [["جاء مقيدا"], ["ردوه"]],
            items=[
                item("a.jpg"),
                item("b.jpg", shows_opponent_face=True),
            ],
        )
        with self.assertRaises(ValueError) as ctx:
            tg.check_project(self.root)
        self.assertIn("مسلم وقور", str(ctx.exception))

    def test_opponent_face_looking_dignified_muslim_fails(self):
        contrast_bars(self.root / "a.jpg")
        contrast_bars(self.root / "b.jpg")
        self.write_project(
            [("a.jpg", None), ("b.jpg", None)],
            [["جاء مقيدا"], ["ردوه"]],
            items=[
                item("a.jpg"),
                item("b.jpg", shows_opponent_face=True, opponent_face_not_dignified_muslim=False),
            ],
        )
        with self.assertRaises(ValueError) as ctx:
            tg.check_project(self.root)
        self.assertIn("مسلم وقور", str(ctx.exception))

    def test_average_hash_similarity(self):
        a = contrast_bars(self.root / "a.jpg")
        b = contrast_bars(self.root / "b.jpg")  # التكوين نفسه
        with Image.open(a) as im:
            im.rotate(180).save(self.root / "flip.jpg", quality=95)
        self.assertEqual(tg.hash_distance(tg.average_hash(a), tg.average_hash(b)), 0)
        self.assertGreater(
            tg.hash_distance(tg.average_hash(a), tg.average_hash(self.root / "flip.jpg")),
            tg.AHASH_MAX_DISTANCE,
        )
        err = tg.check_against_previous(a, [b])
        self.assertIsNotNone(err)
        self.assertIn("بصمة إدراكية", err)
        self.assertIsNone(tg.check_against_previous(a, [self.root / "flip.jpg"]))

    def test_thumbnail_class_from_film_plan(self):
        contrast_bars(self.root / "a.jpg")
        contrast_bars(self.root / "b.jpg")
        self.write_project([("a.jpg", None), ("b.jpg", None)], [["جاء مقيدا"], ["ردوه"]])
        tg.check_project(self.root)  # بلا film_plan: لا فرض فئة هنا
        for cls in tg.THUMBNAIL_CLASSES:
            (self.root / "film_plan.json").write_text(
                json.dumps({"thumbnail_class": cls}, ensure_ascii=False), encoding="utf-8")
            tg.check_project(self.root)
        (self.root / "film_plan.json").write_text(
            json.dumps({"thumbnail_class": "وجه_بطل_قريب"}, ensure_ascii=False), encoding="utf-8")
        with self.assertRaises(ValueError) as ctx:
            tg.check_project(self.root)
        self.assertIn("غير معروفة", str(ctx.exception))
        (self.root / "film_plan.json").write_text(json.dumps({}, ensure_ascii=False), encoding="utf-8")
        with self.assertRaises(ValueError) as ctx:
            tg.check_project(self.root)
        self.assertIn("thumbnail_class", str(ctx.exception))

    def test_project_similar_to_previous_fails(self):
        contrast_bars(self.root / "a.jpg")
        contrast_bars(self.root / "b.jpg")
        contrast_bars(self.root / "prev.jpg")
        self.write_project([("a.jpg", None), ("b.jpg", None)], [["جاء مقيدا"], ["ردوه"]])
        meta = json.loads((self.root / "thumbs.json").read_text(encoding="utf-8"))
        meta["previous_thumbnails"] = ["prev.jpg"]
        (self.root / "thumbs.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
        with self.assertRaises(ValueError) as ctx:
            tg.check_project(self.root)
        self.assertIn("بصمة إدراكية", str(ctx.exception))

    def test_opponent_face_cleared_passes(self):
        contrast_bars(self.root / "a.jpg")
        contrast_bars(self.root / "b.jpg")
        self.write_project(
            [("a.jpg", None), ("b.jpg", None)],
            [["جاء مقيدا"], ["ردوه"]],
            items=[
                item("a.jpg"),
                item("b.jpg", shows_opponent_face=True, opponent_face_not_dignified_muslim=True),
            ],
        )
        tg.check_project(self.root)


if __name__ == "__main__":
    unittest.main()
