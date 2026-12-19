# -*- coding: utf-8 -*-
"""عمّورية 2026-12-19: بداية الكلام الفوريّة تُصلَح لا تُعاد، وضجيج الترويسة يُصفَّر، والعيب المتكرّر يُحفظ بعد سقف الإعادة."""
import json
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np

TOOL = Path(__file__).resolve().parent / 'audio_checks.py'
RATE = 24000
TEXT = 'ب' * 40


def write(path, a):
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(a.astype(np.int16).tobytes())


def read(path):
    with wave.open(str(path)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(int)


def speech(sec=6.0, start_loud=True):
    t = np.arange(int(sec * RATE)) / RATE
    a = 12000 * np.sin(2 * np.pi * 180 * t)
    if not start_loud:
        a[:240] = 0
    return a


class StartFix(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.p = Path(self.tmp.name); (self.p / 'audio').mkdir()

    def blocks(self, ids):
        (self.p / 'blocks.json').write_text(json.dumps([{'id': i, 'text': TEXT} for i in ids]), encoding='utf-8')

    def run_checks(self, env=None):
        import os
        e = dict(os.environ, **(env or {}))
        r = subprocess.run([sys.executable, str(TOOL), str(self.p)], capture_output=True, text=True, env=e)
        return r, json.loads((self.p / 'audio_checks.json').read_text(encoding='utf-8'))

    def test_immediate_speech_is_padded_not_deleted(self):
        self.blocks(['s']); write(self.p / 'audio' / 's.wav', speech())
        r, bad = self.run_checks()
        self.assertEqual(bad, {}, r.stdout)
        a = read(self.p / 'audio' / 's.wav')
        self.assertEqual(np.abs(a[:1440]).max(), 0)          # 60 م.ث صمت
        self.assertEqual(len(a), int(6.0 * RATE) + 1440)

    def test_header_noise_then_silence_is_zeroed(self):
        a = speech(start_loud=False); a[:240] = 9000; a[240:2400] = 0
        self.blocks(['n']); write(self.p / 'audio' / 'n.wav', a)
        r, bad = self.run_checks()
        self.assertEqual(bad, {}, r.stdout)
        b = read(self.p / 'audio' / 'n.wav')
        self.assertEqual(len(b), len(a)); self.assertEqual(np.abs(b[:240]).max(), 0)

    def test_repeated_defect_is_held_after_cap(self):
        self.blocks(['x'])
        for i in range(3):                                   # ثلاث إعاداتٍ مسموحة
            write(self.p / 'audio' / 'x.wav', speech(sec=20.0, start_loud=False))   # إيقاع 0.5 ⇒ معيب
            r, bad = self.run_checks()
            self.assertIn('x', bad); self.assertFalse((self.p / 'audio' / 'x.wav').exists())
        write(self.p / 'audio' / 'x.wav', speech(sec=20.0, start_loud=False))
        r, bad = self.run_checks()
        self.assertEqual(bad, {}); self.assertEqual(r.returncode, 0)
        self.assertTrue((self.p / 'audio' / 'x.wav').exists())
        held = json.loads((self.p / 'audio_checks_held.json').read_text(encoding='utf-8'))
        self.assertIn('x', held)


if __name__ == '__main__':
    unittest.main()
