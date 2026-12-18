# -*- coding: utf-8 -*-
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
os.environ["HONORIFICS_LOG"] = str(Path(tempfile.gettempdir()) / "honorifics_spoken_test_log.jsonl")
import honorifics_spoken_guard as g  # noqa: E402


def words(text):
    return [{"w": w, "s": i * 0.5, "e": i * 0.5 + 0.4} for i, w in enumerate(text.split())]


class SpokenTest(unittest.TestCase):
    def run_case(self, script_lines, heard):
        blocks = [{"id": "b_%03d" % i, "role": r, "text": t, "line": i + 1} for i, (r, t) in enumerate(script_lines)]
        mens = []
        items = [{"file": "blocks", "line": b["line"], "id": b["id"], "role": b["role"],
                  "text": g.strip_honorifics(b["text"]), "spoken": True} for b in blocks]
        import honorifics_guard as hg
        for v in hg.check_items(items):
            b = [x for x in blocks if x["line"] == v["line"]][0]
            v = dict(v); v["block"] = b["id"]; v["required"] = v["required"].split(" أو ")[0]
            mens.append(v)
        return g.check_stream(blocks, mens, words(heard))

    def test_spoken_forms_pass(self):
        bad, unsure = self.run_case(
            [("S", "قال رسول الله ﷺ ثم سار خالد بن الوليد رضي الله عنه، وعاد صلاح الدين رحمه الله.")],
            "قال رسول الله صلى الله عليه وسلم ثم سار خالد بن الوليد رضي الله عنه وعاد صلاح الدين رحمه الله")
        self.assertEqual(bad, [])

    def test_written_but_not_spoken_rejected(self):
        bad, unsure = self.run_case(
            [("S", "قال رسول الله صلى الله عليه وسلم ثم سار خالد رضي الله عنه.")],
            "قال رسول الله ثم سار خالد")
        self.assertEqual(sorted(v["kind"] for v in bad), ["companion", "prophet"])
        self.assertEqual(bad[0]["block"], "b_000")

    def test_asr_variants_tolerated(self):
        bad, _ = self.run_case(
            [("S", "قال النبي ﷺ وسار عمر رضي الله عنه وقال قطز رحمه الله.")],
            "قال النبي صلا الله عليه وسلم وسار عمر رضى الله عنهو وقال قطز رحمت الله")
        self.assertEqual(bad, [])

    def test_tarahhum_missing(self):
        bad, _ = self.run_case([("S", "انتصر صلاح الدين رحمه الله في حطين.")], "انتصر صلاح الدين في حطين")
        self.assertEqual(len(bad), 1)
        self.assertEqual(bad[0]["required"], "رحمه الله")

    def test_no_audio_with_mentions_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "blocks.json").write_text(json.dumps([{"id": "b_001", "role": "S",
                "text": "قال رسول الله صلى الله عليه وسلم."}], ensure_ascii=False), encoding="utf-8")
            with self.assertRaises(ValueError) as cm:
                g.require_spoken(root)
            self.assertIn("لا يوجد صوت", str(cm.exception))

    def test_missing_asr_library_rejected_clearly(self):
        orig = g.ensure_asr
        def boom():
            raise g.AsrUnavailable("openai-whisper غير مثبّتة. التثبيت: " + g.ASR_INSTALL)
        g.ensure_asr = boom
        try:
            with tempfile.TemporaryDirectory() as d:
                root = Path(d)
                (root / "blocks.json").write_text(json.dumps([{"id": "b_001", "role": "S",
                    "text": "قال رسول الله صلى الله عليه وسلم."}], ensure_ascii=False), encoding="utf-8")
                (root / "audio").mkdir()
                (root / "audio" / "b_001.wav").write_bytes(b"RIFF")
                with self.assertRaises(ValueError) as cm:
                    g.require_spoken(root)
                self.assertIn("pip install", str(cm.exception))
        finally:
            g.ensure_asr = orig

    def test_unsure_blocks(self):
        # الاسم لا يظهر في التفريغ إطلاقًا ولا سياق يحدده: غير محسوم، ويجب أن يمنع
        orig_run, orig_asr = g.run, g.ensure_asr
        g.ensure_asr = lambda: None
        g.run = lambda root, transcript=None: ([], [{"block": "b_001", "line": 1, "name": "خالد", "kind": "companion",
                                                     "required": "رضي الله عنه", "sentence": "سار خالد.",
                                                     "problem": "لم يُعثر على الاسم في التفريغ"}], 1)
        try:
            with tempfile.TemporaryDirectory() as d:
                root = Path(d)
                (root / "blocks.json").write_text(json.dumps([{"id": "b_001", "role": "S",
                    "text": "سار خالد رضي الله عنه."}], ensure_ascii=False), encoding="utf-8")
                (root / "audio").mkdir()
                (root / "audio" / "b_001.wav").write_bytes(b"RIFF")
                with self.assertRaises(ValueError) as cm:
                    g.require_spoken(root)
                self.assertIn("غير محسوم", str(cm.exception))
                self.assertIn("استمع إلى الكتلة", str(cm.exception))
        finally:
            g.run, g.ensure_asr = orig_run, orig_asr


class ScriptStageTest(unittest.TestCase):
    """الفحص المبكر على نص السيناريو (أمر المالك 2026-12-18): ما لا يُكتب لا يُنطق."""

    def blocks(self, texts):
        return [{"id": "b_%03d" % i, "role": "S", "text": t, "line": i + 1} for i, t in enumerate(texts)]

    def test_script_missing_formula_rejected(self):
        bad = g.script_violations(self.blocks(["قال ابن كثير إن أكثر ما ذكره القصاص متلقى من الإسرائيليات."]))
        self.assertEqual(len(bad), 1)
        self.assertEqual(bad[0]["block"], "b_000")
        self.assertEqual(bad[0]["name"], "ابن كثير")
        self.assertEqual(bad[0]["required"], "رحمه الله")

    def test_script_written_formula_passes(self):
        bad = g.script_violations(self.blocks(["قال ابن كثير رحمه الله إن أكثر ما ذكره القصاص متلقى من الإسرائيليات."]))
        self.assertEqual(bad, [])

    def test_script_symbol_not_enough_for_prophet(self):
        # الرمز ﷺ في نص منطوق لا يُنطق؛ الفحص المبكر يرفضه كما يرفضه حارس النطق عند المونتاج
        bad = g.script_violations(self.blocks(["قال رسول الله ﷺ كذا وكذا."]))
        self.assertEqual(len(bad), 1)
        self.assertEqual(bad[0]["kind"], "prophet")

    def test_script_dual_radi_tolerated_like_spoken(self):
        # «رضي الله عنهما» بعد ابن عباس يقبلها فاحص النطق، فيقبلها الفحص المبكر بالقدر نفسه
        bad = g.script_violations(self.blocks(["نُقل عن ابن عباس رضي الله عنهما أنه قال كذا."]))
        self.assertEqual(bad, [])

    def test_script_companion_collective(self):
        bad = g.script_violations(self.blocks(["إمام التفسير من الصحابة، فقد نُقل عنه التردد نفسه."]))
        self.assertEqual(len(bad), 1)
        self.assertEqual(bad[0]["required"], "رضي الله عنهم")

    def test_require_script_raises_and_passes(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "blocks.json").write_text(json.dumps(
                [{"id": "b_001", "role": "S", "text": "الرقيم عند الطبري كتاب لا مكان."}],
                ensure_ascii=False), encoding="utf-8")
            with self.assertRaises(ValueError) as cm:
                g.require_script(root)
            self.assertIn("قبل أي توليد", str(cm.exception))
            (root / "blocks.json").write_text(json.dumps(
                [{"id": "b_001", "role": "S", "text": "الرقيم عند الطبري رحمه الله كتاب لا مكان."}],
                ensure_ascii=False), encoding="utf-8")
            g.require_script(root)  # لا يرفع


if __name__ == "__main__":
    unittest.main()
