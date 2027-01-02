import json
import tempfile
import unittest
from pathlib import Path

import voice_parts as v


class VoiceParts(unittest.TestCase):
    def test_restores_unchanged_blocks_only(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            def proj(root, texts):
                d = Path(root) / "p_ta"
                d.mkdir()
                (d / "blocks.json").write_text(json.dumps([{"id": k, "text": t} for k, t in texts.items()]))
                return d
            old = proj(a, {"x": "1", "y": "2", "z": "3"})
            (old / "audio").mkdir()
            for k, size in (("x", 9000), ("y", 9000), ("z", 10)):      # z مبتور
                (old / "audio" / f"{k}.wav").write_bytes(b"\1" * size)
            tar = Path(a) / "t.tar"
            self.assertEqual(v.save(tar, [old, Path(a) / "p_none"]), 2)
            new = proj(b, {"x": "1", "y": "تغيّر", "z": "3"})
            self.assertEqual(v.restore(tar, [new]), 1)
            self.assertEqual([w.name for w in (new / "audio").iterdir()], ["x.wav"])


if __name__ == "__main__":
    unittest.main()
