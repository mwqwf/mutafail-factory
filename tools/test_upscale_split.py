"""فصل التكبير عن التوليد (أمر المالك 2026-12-19): كوديكس يسلّم الأصل في raw/ والمصنع يكبّره."""
import json, sys, tempfile, unittest
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import codex_queue as cq
import upscale_esrgan as ue


class SplitUpscale(unittest.TestCase):
    def test_film_image_gets_raw_delivery(self):
        it = cq.split_upscale({"file": "images/I01.jpg", "prompt": "p", "size": [3344, 1882]})
        self.assertEqual(it["deliver"], "raw/I01.jpg")
        self.assertEqual(it["native"], [1672, 941])

    def test_thumb_untouched(self):
        it = cq.split_upscale({"file": "thumbs/a.png", "prompt": "p", "size": [1280, 720]})
        self.assertNotIn("deliver", it)

    def test_raw_counts_done_and_process_upscales(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            (base / "raw").mkdir()
            Image.new("RGB", (16, 9), (90, 60, 30)).save(base / "raw/I01.jpg", quality=95)
            it = {"file": "images/I01.jpg", "size": [32, 18], "deliver": "raw/I01.jpg", "native": [16, 9]}
            self.assertTrue(cq.done(base, it))
            (base / "image_review.json").write_text(json.dumps({"I01.jpg": {"hands": "pass"}}))
            got = ue.process(base, lambda im: im.resize((im.width * 2, im.height * 2)))
            self.assertEqual(got, ["I01.jpg"])
            self.assertFalse((base / "raw/I01.jpg").exists())
            self.assertEqual(Image.open(base / "images/I01.jpg").size, (32, 18))
            r = json.loads((base / "image_review.json").read_text())["I01.jpg"]
            self.assertEqual(r["upscale"], {"tool": "RealESRGAN_x2plus", "from": [16, 9]})
            self.assertEqual(r["hands"], "pass")
            self.assertTrue(cq.done(base, it))

    def test_wrong_scale_refused(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d); (base / "raw").mkdir()
            Image.new("RGB", (16, 9)).save(base / "raw/I02.jpg")
            with self.assertRaises(SystemExit):
                ue.process(base, lambda im: im.resize((30, 18)))


if __name__ == "__main__":
    unittest.main()
