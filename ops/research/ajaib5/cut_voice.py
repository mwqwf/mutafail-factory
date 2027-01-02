# -*- coding: utf-8 -*-
"""يقطّع ملفات الصوت الثلاثة كتلاً عند منتصف السكتات، بلا أي معالجة للصوت.

    python3 ops/research/ajaib5/cut_voice.py <مجلد الصوت> <مجلد كلمات السماع eNN.words.json> <مجلد العمل>
الكلمات من نموذج التعرف: [بداية، نهاية، كلمة، ثقة]. تُحاذى بنص الكتل، ثم يُختار لكل حدّ السكتة الأقرب إليه.
"""
import difflib
import json
import re
import subprocess as sp
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SR = 24000
voice, heard, work = map(Path, sys.argv[1:4])
(work / "audio").mkdir(parents=True, exist_ok=True)


def plain(t):
    t = re.sub(r"[^\u0621-\u064a]", "", t)
    return re.sub("[أإآٱ]", "ا", t).replace("ة", "ه").replace("ى", "ي")


blocks = {b["id"]: b for b in json.loads((HERE / "blocks.json").read_text(encoding="utf-8"))}
bad = 0
for r in json.loads((HERE / "reels.json").read_text(encoding="utf-8")):
    raw = sp.run(["ffmpeg", "-v", "error", "-i", str(voice / (r["id"] + ".wav")), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32)
    n = SR // 100
    quiet = np.sqrt(np.mean(a[:len(a) // n * n].reshape(-1, n) ** 2, axis=1)) < 0.008
    gaps, i = [], 0
    while i < len(quiet):
        j = i
        while j < len(quiet) and quiet[j]:
            j += 1
        if j - i >= 25:
            gaps.append((i / 100, j / 100))
        i = max(j, i + 1)
    # محاذاة بالحروف: كلمتان قد تُكتبان واحدة في السماع
    H, T = "", []
    for s, e, w, _ in json.loads((heard / (r["id"] + ".words.json")).read_text(encoding="utf-8")):
        p = plain(w)
        T += [s + (e - s) * k / max(1, len(p)) for k in range(len(p))]
        H += p
    S, first = "", []
    for b in r["blocks"]:
        first.append(len(S)); S += plain(blocks[b]["text"])
    at = {}
    for x in difflib.SequenceMatcher(None, S, H, autojunk=False).get_matching_blocks():
        at.update({x.a + k: T[x.b + k] for k in range(x.size)})
    cuts = [0.0]
    for f in first[1:]:
        k = next(k for k in range(f, len(S)) if k in at)
        t = at[k] - (k - f) * 0.07
        g = min(gaps, key=lambda g: 0 if g[0] - .15 <= t <= g[1] + .25 else min(abs(g[0] - t), abs(g[1] - t)))
        if not g[0] - .5 <= t <= g[1] + .5 or (g[0] + g[1]) / 2 <= cuts[-1]:
            print("⛔ لا سكتة عند بداية", r["blocks"][len(cuts)], round(t, 2), g); bad = 1
        cuts.append((g[0] + g[1]) / 2)
    cuts.append(len(a) / SR)
    for b, s, e in zip(r["blocks"], cuts, cuts[1:]):
        rate = len(plain(blocks[b]["text"])) / (e - s)
        print(f"{b} {s:6.2f}-{e:6.2f} {e - s:5.2f}ث {rate:4.1f} حرف/ث")
        sp.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", str(work / "audio" / (b + ".wav"))],
               input=a[int(s * SR):int(e * SR)].tobytes(), check=True)
sys.exit(bad)
