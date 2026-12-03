# -*- coding: utf-8 -*-
import os
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageChops

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mkthumb
import thumbnail_guard as tg


def make_bg(path, size=(1280, 720)):
    im = Image.new("RGB", size, (210, 190, 140))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, size[0], size[1] // 2], fill=(110, 185, 230))
    d.ellipse([size[0] // 2, 80, size[0] - 40, size[1] - 20], fill=(40, 25, 18))
    noise = Image.effect_noise(size, 48).convert("RGB")
    im = Image.blend(im, noise, 0.18)
    im.save(path, quality=95)
    return path


def mean(path):
    with Image.open(path) as im:
        g = ImageOps.grayscale(im)
        hist = g.histogram()
        total = sum(hist) or 1
        return sum(i * c for i, c in enumerate(hist)) / total


class MkthumbTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.bg = make_bg(self.root / "bg.jpg")

    def tearDown(self):
        self.tmp.cleanup()

    def test_output_is_4k_ready_1080p(self):
        out = self.root / "out.jpg"
        mkthumb.compose(self.bg, out, ["جاء مقيدا"])
        with Image.open(out) as im:
            self.assertEqual(im.size, (1920, 1080))

    def test_does_not_darken_background(self):
        out = self.root / "out.jpg"
        mkthumb.compose(self.bg, out, ["جاء مقيدا"])
        # بعد التكبير إلى 1920 بلا تعتيم: لا يجوز أن يهبط السطوع كثيراً
        # (النص الأصفر قد يرفع السطوع قليلاً)
        bg_up = self.root / "up.jpg"
        with Image.open(self.bg) as im:
            im = im.resize((1920, 1080), Image.Resampling.LANCZOS)
            im.save(bg_up, quality=95)
        self.assertGreaterEqual(mean(out) + 8, mean(bg_up))

    def test_too_many_words_rejected(self):
        with self.assertRaises(ValueError):
            mkthumb.compose(self.bg, self.root / "x.jpg", ["هذا نص طويل يزيد عن أربع"])

    def test_badge_argument_rejected(self):
        with self.assertRaises(SystemExit):
            mkthumb.main(["mkthumb.py", str(self.bg), str(self.root / "x.jpg"), "جاء", "مقيدا", "شارة"])

    def test_composed_passes_guard_metrics(self):
        out = self.root / "out.jpg"
        mkthumb.compose(self.bg, out, ["جاء مقيدا"])
        err = tg.check_image(out, ["جاء مقيدا"])
        self.assertIsNone(err, err)


if __name__ == "__main__":
    unittest.main()
