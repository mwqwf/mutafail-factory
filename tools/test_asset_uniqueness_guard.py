"""اختبارات حارس عدم تكرار الصور والأوصاف والصوت على بيانات حقيقية.

تشغيل: python -m pytest tools/test_asset_uniqueness_guard.py   أو   python tools/test_asset_uniqueness_guard.py
الفحوص الثقيلة على ملفات الفيديو تحتاج نسخ الأفلام المحفوظة (متغير MUTAFAIL_TEST_MEDIA = مجلد فيه <id>.mp4)، وتُتخطى إن غابت.
"""
import json, os, sys, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import asset_index as AI  # noqa: E402
import asset_uniqueness_guard as G  # noqa: E402

MEDIA = Path(os.environ.get("MUTAFAIL_TEST_MEDIA", "/workspace/uniqueness-guard/dl"))


class PromptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bp = AI.INDEX / "boilerplate.json"
        cls.m = G.PromptModel(json.loads(bp.read_text(encoding="utf-8")) if bp.exists() else [])
        cls.rows = {(r["film"], r["id"]): r["text"] for r in AI.load_prompts()}

    def test_repeated_narrator_pose_across_films_rejected(self):
        a = self.rows.get(("ns76edypTgg", "N11")); b = self.rows.get(("6TtZIMi_WUY", "N06"))
        if not a or not b:
            self.skipTest("لا أوصاف")
        self.assertTrue(G.prompt_repeat(self.m, a, b)[0])

    def test_same_image_reference_detected(self):
        self.assertEqual(G.image_ref("same image as N001.jpg"), "N001")
        self.assertIsNone(G.image_ref("a wide shot of the valley"))

    def test_identical_prompt_rejected_and_different_passes(self):
        a = "Wide shot of a caravan of camels crossing a desert at sunrise, men walking beside the camels."
        b = "Close shot of a blacksmith hammering a sword blade on an anvil inside a dim workshop, sparks flying."
        self.assertTrue(G.prompt_repeat(self.m, a, a)[0])
        self.assertFalse(G.prompt_repeat(self.m, a, b)[0])


class IndexTests(unittest.TestCase):
    def test_index_keeps_deleted_films(self):
        F = AI.films()
        for vid in ("YWBxwkhWW08", "CqOUp8e53xw", "mRK2epbkkQE", "JwE4y6omnfE", "6TtZIMi_WUY", "l4trFSrZBUo"):
            self.assertIn(vid, F)
            self.assertTrue(F[vid]["deleted_from_channel"])
            self.assertTrue((AI.INDEX / "frames" / (vid + ".webp")).exists())
            self.assertTrue((AI.INDEX / "audio" / (vid + ".npz")).exists())

    def test_no_bypass_switch(self):
        src = (HERE / "asset_uniqueness_guard.py").read_text(encoding="utf-8")
        for bad in ("--skip", "--bypass", "--force", "SKIP_UNIQUENESS"):
            self.assertNotIn(bad, src)


@unittest.skipUnless((MEDIA / "_OK7JEf9r4s.mp4").exists(), "نسخ الأفلام غير موجودة")
class MediaTests(unittest.TestCase):
    def test_alarcos_repeated_image_rejected(self):
        res = G.run(None, "final", str(MEDIA / "_OK7JEf9r4s.mp4"), "_OK7JEf9r4s", log=False)
        self.assertTrue(any("مكررة داخل الفلم" in r for r in res.rejects))

    def test_badr_ain_jalut_audio_rejected(self):
        res = G.run(None, "final", str(MEDIA / "ns76edypTgg.mp4"), "ns76edypTgg", log=False)
        self.assertTrue(any("6TtZIMi_WUY" in r and "صوت" in r for r in res.rejects))

    def test_clean_film_passes(self):
        res = G.run(None, "final", str(MEDIA / "ZSI2NvQp8yc.mp4"), "ZSI2NvQp8yc", log=False)
        self.assertEqual(res.rejects, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
