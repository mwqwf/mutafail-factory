# -*- coding: utf-8 -*-
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
os.environ["HONORIFICS_LOG"] = str(Path(tempfile.gettempdir()) / "honorifics_quoted_test_log.jsonl")
import honorifics_guard as hg  # noqa: E402
import honorifics_spoken_guard as sg  # noqa: E402


def items(lines):
    return [{"file": "script.md", "line": i + 1, "id": b, "role": r, "text": t, "spoken": True}
            for i, (b, r, t) in enumerate(lines)]


class QuotedSpeechTest(unittest.TestCase):
    def text_violations(self, lines):
        return hg.check_items(items(lines))

    def spoken(self, lines, heard):
        blocks = [{"id": b, "role": r, "text": t, "line": i + 1} for i, (b, r, t) in enumerate(lines)]
        mens = sg.mentions(blocks)
        words = [{"w": w, "s": i * 0.5, "e": i * 0.5 + 0.4} for i, w in enumerate(heard.split())]
        bad, unsure = sg.check_stream(blocks, mens, words)
        return mens, bad

    def test_vocative_inside_quotes_passes(self):
        lines = [("b_1", "S", "فصاح الرجل: «يا رسول الله، انظر إلينا».")]
        self.assertEqual(self.text_violations(lines), [])
        self.assertTrue(any("اقتباس" in v["exempt_reason"] for v in hg.LAST_EXEMPT))
        lines = [("b_1", "S", "روى المؤرخ قول القائل \"يا رسول الله\" ثم مضى.")]
        self.assertEqual([v["name"] for v in self.text_violations(lines)], [])

    def test_quote_block_and_next_block_after_speech(self):
        lines = [("b_056", "S", "فَلَمَّا رَآهُ النَّبِيُّ صلى الله عليه وسلم سَأَلَهُ: مَا خَلَّفَكَ؟ فَقَالَ:"),
                 ("b_057", "E", "يَا رَسُولَ اللَّهِ، الْجُمُعَةُ… أُجَمِّعُ ثُمَّ أَرُوحْ.")]
        self.assertEqual(self.text_violations(lines), [])
        mens, bad = self.spoken(lines, "فلما راه النبي صلى الله عليه وسلم ساله ما خلفك فقال يا رسول الله الجمعه اجمع ثم اروح")
        self.assertEqual([v["block"] for v in bad], [])
        self.assertEqual([v["block"] for v in sg.EXEMPT], ["b_057"])
        # الكتلة التالية لفعل قول، ولو كان دورها سردًا
        lines = [("b_1", "S", "ثم قال خالد رضي الله عنه:"), ("b_2", "S", "يا رسول الله، مرني بما شئت.")]
        self.assertEqual(self.text_violations(lines), [])

    def test_character_block_role_exempts_and_narrator_does_not(self):
        """دور «Q:<شخصية>» معرّف في القواعد؛ كانت القائمة لا تصل إلى الفاحص فيُرفض كلام الشخصية."""
        text = "أَنَا، يَا رَسُولَ اللَّهِ!"
        self.assertEqual(self.text_violations([("b_1", "Q:host", text)]), [])
        self.assertEqual(len(self.text_violations([("b_1", "N", text)])), 1)

    def test_narration_outside_quotes_rejected(self):
        lines = [("b_045", "S", "زَيْدٌ… مِنْ أَحَبِّ النَّاسِ إِلَى رَسُولِ اللَّهِ، وَالصَّحَابِيُّ الَّذِي سَمَّاهُ الْقُرْآنُ بِاسْمِهْ.")]
        self.assertEqual(len(self.text_violations(lines)), 1)
        mens, bad = self.spoken(lines, "زيد من احب الناس الى رسول الله والصحابي الذي سماه القران باسمه")
        self.assertEqual([v["block"] for v in bad], ["b_045"])
        lines = [("b_1", "S", "قال الراوي إن الناس أحبوا رسول الله.")]
        self.assertEqual(len(self.text_violations(lines)), 1)

    def test_unclosed_quote_does_not_exempt(self):
        lines = [("b_1", "S", "بدأ الحديث « ثم ذكر الناس رسول الله في المجلس وسار الجيش بعدها طويلا.")]
        self.assertEqual(len(self.text_violations(lines)), 1)
        self.assertEqual(hg.LAST_EXEMPT, [])
        lines = [("b_1", "S", 'بدأ الحديث " ثم ذكر الناس رسول الله في المجلس.')]
        self.assertEqual(len(self.text_violations(lines)), 1)

    def test_no_bypass_switch(self):
        src = Path(hg.__file__).read_text(encoding="utf-8")
        self.assertNotIn("SKIP_QUOTED", src)


if __name__ == "__main__":
    unittest.main()
