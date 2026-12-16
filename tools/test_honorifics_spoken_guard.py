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


if __name__ == "__main__":
    unittest.main()
