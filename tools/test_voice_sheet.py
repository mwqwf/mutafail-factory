# -*- coding: utf-8 -*-
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import voice_sheet as v  # noqa: E402


class VoiceSheet(unittest.TestCase):
    def proj(self, styles):
        p = Path(tempfile.mkdtemp()) / "film"
        p.mkdir()
        w = lambda n, o: (p / n).write_text(json.dumps(o, ensure_ascii=False), encoding="utf-8")
        w("blocks.json", [{"id": "d_001", "text": "أولى."}, {"id": "d_002", "text": "ثانية."}, {"id": "d_003", "text": "ثالثة."}])
        w("sections.json", [{"id": "d_001", "title": "الباب"}, {"id": "d_003", "title": "السلم"}])
        w("casting.json", {"narrator": {"style": "a", "styles": {"a": "هادئ", "b": "معلق"}}, "block_styles": styles})
        return p

    def test_every_block_once_in_order_with_its_direction(self):
        t = v.sheet(self.proj({"d_003": "b"}))
        self.assertIn("أولى.\n\nثانية.", t)
        self.assertLess(t.index("هادئ"), t.index("معلق"))
        self.assertEqual([t.count(x) for x in ("أولى.", "ثانية.", "ثالثة.", "ch01.wav", "ch02.wav")], [1] * 5)

    def test_mixed_styles_in_one_chapter_refused(self):
        with self.assertRaises(ValueError):
            v.sheet(self.proj({"d_002": "b"}))


if __name__ == "__main__":
    unittest.main()
