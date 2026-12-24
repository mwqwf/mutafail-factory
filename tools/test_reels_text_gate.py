# -*- coding: utf-8 -*-
"""بوابة نص الريلز توقف ما فات في الدفعة الثالثة (2026-12-24)."""
import json
import tempfile
import unittest
from pathlib import Path

import reels_text_gate as g


def voice(root, slug, text):
    p = Path(root) / "v.json"
    p.write_text(json.dumps({"slug": slug, "variants": {"a": [{"id": "x_1a", "voice": "Charon", "text": text}]}}, ensure_ascii=False), encoding="utf-8")
    return p


class ReelsTextGate(unittest.TestCase):
    def test_voice_without_honorific_is_stopped(self):
        with tempfile.TemporaryDirectory() as t:
            for text in ("وَعَرَضَ عَلَيْهِ صَلَاحُ الدِّينِ أَمْوَالًا كَثِيرَةً.", "وَنَصَبَ أَبُو عُبَيْدَةَ ضِلَعًا."):
                self.assertTrue(g.check_voice(voice(t, "new-one", text), Path(t)), text)
            self.assertEqual(g.check_voice(voice(t, "new-one", "وَعَرَضَ عَلَيْهِ صَلَاحُ الدِّينِ رَحِمَهُ اللهُ أَمْوَالًا كَثِيرَةً."), Path(t)), [])

    def test_named_muhammads_and_shared_names_are_checked(self):
        guard = g.honorifics_guard.Guard()
        for text in ("محمد الفاتح يحاصر المدينة", "جاء محمد بن مسلمة", "اسمه سفينة، وكان خادما", "طلب القائد مسلمة من يدخلها"):
            self.assertTrue(guard.check_text(text, spoken=True), text)
        for text in ("محمد الفاتح رحمه الله يحاصر المدينة", "تاهت سفينة في البحر", "امرأة مسلمة"):
            self.assertEqual(guard.check_text(text, spoken=True), [], text)

    def test_voice_must_match_checked_blocks(self):
        with tempfile.TemporaryDirectory() as t:
            text = json.loads((g.ROOT / "ops/research/ajaib3/blocks.json").read_text(encoding="utf-8"))[0]["text"]
            self.assertEqual(g.check_voice(voice(t, "ajaib3-fix9", text)), [])
            self.assertTrue(g.check_voice(voice(t, "ajaib3-fix9", "نَصٌّ آخَرُ لَمْ يُفْحَصْ.")))

    def test_repeated_reel_is_stopped(self):
        pub = json.loads((g.ROOT / "ops/research/ajaib3/publish.json").read_text(encoding="utf-8"))
        self.assertEqual(g.check_reels(pub, []), [])
        pub["reels"].append(dict(pub["reels"][0], id="c09"))
        self.assertTrue(g.check_reels(pub, []))


if __name__ == "__main__":
    unittest.main()
