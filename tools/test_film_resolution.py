# -*- coding: utf-8 -*-
from pathlib import Path
import unittest
import production_review as pr


class FilmResolutionTest(unittest.TestCase):
    def test_film_4k_passes(self):
        pr.check_film_resolution("film", 3840, 2160)

    def test_film_1080_fails(self):
        with self.assertRaises(ValueError) as ctx:
            pr.check_film_resolution("film", 1920, 1080)
        self.assertIn("3840", str(ctx.exception))

    def test_film_wrong_height_fails(self):
        with self.assertRaises(ValueError):
            pr.check_film_resolution("film", 3840, 1080)

    def test_reel_exempt(self):
        pr.check_film_resolution("reel", 1080, 1920)
        pr.check_film_resolution("reel", 1920, 1080)

    def test_check_export_probe_includes_size(self):
        src = Path(__file__).with_name("production_review.py").read_text(encoding="utf-8")
        self.assertIn("width,height", src)
        self.assertIn("check_film_resolution", src)


if __name__ == "__main__":
    unittest.main()
