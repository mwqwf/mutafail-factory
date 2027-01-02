# -*- coding: utf-8 -*-
import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

import facebook_kit as fk

ROOT = Path(__file__).resolve().parents[1]


class FacebookKit(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.p, self.src, self.kit = (Path(t.name) / n for n in ("proj", "src", "kit"))
        for d in (self.p, self.src, self.kit):
            d.mkdir()
        self.write({"b01": "aldhib"})
        (self.p / "publish.json").write_text(json.dumps({"slug": "x", "reels": [{"id": "b01", "file": "b01.mp4", "title": "ذئب تكلّم!", "description": "نص المنشور"}]}), encoding="utf-8")
        (self.src / "b01.mp4").write_bytes(b"v")
        rules = dict(hits=[-7], all=-13, gap=4, caption_words=3, sha256=[hashlib.sha256(b"v").hexdigest()])
        (self.src.parent / "b01.timeline.json").write_text(json.dumps({"rules": rules}), encoding="utf-8")

    def write(self, names):
        (self.p / "facebook.json").write_text(json.dumps({"title": "ريلز", "names": names}), encoding="utf-8")

    def test_named_files_with_texts(self):
        fk.build(self.p, self.src, self.kit)
        self.assertEqual(fk.problems(self.kit), [])
        self.assertTrue((self.kit / "fb_9x16_01_aldhib.mp4").exists())
        self.assertIn("نص المنشور", (self.kit / "texts.md").read_text(encoding="utf-8"))

    def test_reel_built_outside_factory_stops(self):
        (self.src / "b01.mp4").write_bytes(b"other")
        with self.assertRaises(SystemExit):
            fk.build(self.p, self.src, self.kit)

    def test_numeric_name_and_missing_texts_rejected(self):
        (self.kit / "01.mp4").write_bytes(b"v")
        (self.kit / "labels.json").write_text(json.dumps({"01.mp4": "ذئب"}), encoding="utf-8")
        self.assertEqual(len(fk.problems(self.kit)), 2)

    def test_reel_without_name_stops(self):
        self.write({})
        with self.assertRaises(SystemExit):
            fk.labels(self.p)

    def test_chat_hook_blocks_facebook_video_only(self):
        def run(ref):
            r = subprocess.run(["node", str(ROOT / ".claude/hooks/guard-chat-facebook.cjs")], capture_output=True, text=True,
                               input=json.dumps({"tool_name": "mcp__hearthbot__post_message", "tool_input": {"text": "x", "attached_outputs": [{"kind": "file", "ref": ref}]}}))
            return "deny" in r.stdout
        self.assertTrue(run("/mnt/project-files/reels-facebook/01.mp4"))
        self.assertTrue(run("/mnt/project-files/x/fb_4x5.mp4"))
        self.assertFalse(run("/mnt/project-files/reels/r01-preview.mp4"))
        self.assertFalse(run("/mnt/project-files/reels-facebook/نص.md"))


if __name__ == "__main__":
    unittest.main()
