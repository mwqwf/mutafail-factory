# -*- coding: utf-8 -*-
import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import locks  # noqa: E402

L = {"tts_model": "gemini-3.8-flash-tts", "narrator_voice": "Charon", "exceptions": []}


class LocksTest(unittest.TestCase):
    def test_repo_file_is_official(self):
        d = locks.load()
        self.assertEqual(d["tts_model"], "gemini-3.8-flash-tts")
        self.assertEqual(d["narrator_voice"], "Charon")

    def test_model_official_passes_and_other_fails(self):
        self.assertEqual(locks.check_model("gemini-3.8-flash-tts", "x", L), [])
        self.assertTrue(locks.check_model("gemini-3.1-flash-tts-preview", "x", L))  # حالة الكهف

    def test_exception_needs_slug_decision_and_date(self):
        ex = dict(L, exceptions=[{"key": "tts_model", "value": "gemini-3.1-flash-tts-preview", "slug": "a",
                                  "owner_decision": "أمر", "expires": "2027-01-01"}])
        t = date(2026, 12, 20)
        self.assertEqual(locks.check_model("gemini-3.1-flash-tts-preview", "a", ex, t), [])
        self.assertTrue(locks.check_model("gemini-3.1-flash-tts-preview", "b", ex, t))
        self.assertTrue(locks.check_model("gemini-3.1-flash-tts-preview", "a", ex, date(2027, 2, 1)))
        ex["exceptions"][0]["owner_decision"] = ""
        self.assertTrue(locks.check_model("gemini-3.1-flash-tts-preview", "a", ex, t))

    def test_narrator_voice_locked_roles_free(self):
        blocks = [{"id": "b1", "text": "x"}, {"id": "b2", "role": "N", "voice": "Charon"},
                  {"id": "q1", "role": "Q", "voice": "Fenrir"}]
        self.assertEqual(locks.check_blocks(blocks, "s", L), [])
        blocks.append({"id": "b3", "role": "N", "voice": "Orus"})
        self.assertTrue(locks.check_blocks(blocks, "s", L))

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "blocks.json").write_text(json.dumps([{"id": "b1", "voice": "Puck"}]), encoding="utf-8")
            self.assertEqual(locks.main(["audio", d, "--slug", "s", "--model", "gemini-3.8-flash-tts"]), 1)
            (Path(d) / "blocks.json").write_text(json.dumps([{"id": "b1"}]), encoding="utf-8")
            self.assertEqual(locks.main(["audio", d, "--slug", "s", "--model", "gemini-3.8-flash-tts"]), 0)
            self.assertEqual(locks.main(["model", "--slug", "s", "--model", "gemini-2.5-flash-preview-tts"]), 1)


if __name__ == "__main__":
    unittest.main()
