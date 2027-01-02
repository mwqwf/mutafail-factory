# -*- coding: utf-8 -*-
"""يقطّع ملفي الصوت كتلاً بلا نموذج تعرّف: يوزّع أشباه الجمل على مقاطع الكلام بين السكتات ببرمجة ديناميكية على أطوالها المتوقعة.

    python3 ops/research/mujassam1/cut_voice.py <مجلد الصوت> <مجلد العمل>
يطبع لكل شبه جملة طولها المقيس إلى المتوقع: النسبة الشاذة علامة لفظ زائد أو ساقط. ويكتب phrases.json بأزمنتها.
"""
import json
import re
import subprocess as sp
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SR = 24000
voice, work = map(Path, sys.argv[1:3])
(work / "audio").mkdir(parents=True, exist_ok=True)


def units(t):
    """وزن النطق: الحركة مقطع، والمد نصف زيادة، والشدة والسكون ربع."""
    v = len(re.findall("[\u064b-\u0650]", t))
    long = len(re.findall("\u064e[اى]|\u0650ي(?![\u064b-\u0650])|\u064fو(?![\u064b-\u0650])|آ", t))
    return v + .55 * long + .35 * len(re.findall("[\u0651\u0652]", t)) + .3


blocks = {b["id"]: b for b in json.loads((HERE / "blocks.json").read_text(encoding="utf-8"))}
allp, bad = {}, 0
for r in json.loads((HERE / "reels.json").read_text(encoding="utf-8")):
    raw = sp.run(["ffmpeg", "-v", "error", "-i", str(voice / (r["id"] + ".wav")), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32)
    n = SR // 100
    for _ in (0, 1):                                        # السكتات الطويلة تُقصّر من وسطها إلى 0.42 ث، والكلام لا يُمس
        e = np.sqrt(np.mean(a[:len(a) // n * n].reshape(-1, n) ** 2, axis=1)); q = np.append(e < 0.011, False); keep = np.ones(len(a), bool); i = 0
        while i < len(q):
            j = i
            while j < len(q) and q[j]:
                j += 1
            if j - i > 42 and i:
                keep[(i + 21) * n:(j - 21) * n] = False
            i = max(j, i + 1)
        a = a[keep]
    e = np.sqrt(np.mean(a[:len(a) // n * n].reshape(-1, n) ** 2, axis=1))
    q = e < 0.011
    segs, i = [], 0
    while i < len(q):                                       # مقاطع كلام تفصلها سكتة 0.24 ث فأكثر
        if q[i]:
            i += 1; continue
        j = i; k = 0
        while j < len(q) and k < 24:
            k = k + 1 if q[j] else 0
            j += 1
        if j - k - i > 6:
            segs.append((i / 100, (j - k) / 100))
        i = j
    ph = [(b, p.strip()) for b in r["blocks"] for p in re.split(r"(?<=[،!؟:])", blocks[b]["text"]) if p.strip()]
    U = [units(p) for _, p in ph]
    P, S = len(ph), len(segs)
    speech = sum(y - x for x, y in segs)
    rate = speech / sum(U)
    INF = 1e9
    C = np.full((P + 1, S + 1), INF); C[0, 0] = 0; B = {}
    for p in range(P):
        for s in range(S):
            if C[p, s] >= INF:
                continue
            for m in range(1, 5):                           # شبه جملة في مقاطع عدة
                if s + m > S:
                    break
                d = sum(y - x for x, y in segs[s:s + m]); c = np.log(d / (U[p] * rate)) ** 2 * U[p] + .25 * (m - 1)
                if C[p, s] + c < C[p + 1, s + m]:
                    C[p + 1, s + m] = C[p, s] + c; B[p + 1, s + m] = (p, s)
            for g in range(2, 4):                           # أشباه جمل متصلة في مقطع واحد
                if p + g > P:
                    break
                u = sum(U[p:p + g]); d = segs[s][1] - segs[s][0]; c = np.log(d / (u * rate)) ** 2 * u + 1.2 * (g - 1)
                if ph[p][0] != ph[p + g - 1][0]:
                    c += 6
                if C[p, s] + c < C[p + g, s + 1]:
                    C[p + g, s + 1] = C[p, s] + c; B[p + g, s + 1] = (p, s)
    p, s = P, S; path = []
    while p:
        p0, s0 = B[p, s]; path.append((p0, p, s0, s)); p, s = p0, s0
    times = [None] * P
    for p0, p1, s0, s1 in reversed(path):
        t0, t1 = segs[s0][0], segs[s1 - 1][1]; tot = sum(U[p0:p1]); x = t0
        d = sum(y - z for z, y in segs[s0:s1])
        print(f"{ph[p0][0]:6s} {t0:6.2f}-{t1:6.2f} ×{d / (tot * rate):.2f} م{s1 - s0} {' '.join(w for _, w in ph[p0:p1])}")
        for k in range(p0, p1):
            y = x + (t1 - t0) * U[k] / tot; times[k] = (x, y); x = y
    cuts = [0.0]
    for b, c in zip(r["blocks"], r["blocks"][1:]):
        end = max(times[k][1] for k in range(P) if ph[k][0] == b); st = min(times[k][0] for k in range(P) if ph[k][0] == c)
        if st - end < .15:
            print("⛔ لا سكتة بين", b, c); bad = 1
        cuts.append(max((st + end) / 2, st - .30))
    cuts.append(len(a) / SR)
    for b, s, t in zip(r["blocks"], cuts, cuts[1:]):
        allp[b] = dict(start=round(s, 3), dur=round(t - s, 3), phrases=[[w, round(times[k][0] - s, 2), round(times[k][1] - s, 2)] for k, (bb, w) in enumerate(ph) if bb == b])
        sp.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", str(work / "audio" / (b + ".wav"))], input=a[int(s * SR):int(t * SR)].tobytes(), check=True)
(work / "phrases.json").write_text(json.dumps(allp, ensure_ascii=False, indent=1), encoding="utf-8")
def letters(t):
    return re.sub(r"[^\u0621-\u064a]", "", t)


L = json.loads((HERE / "blocks.json").read_text(encoding="utf-8"))
for b in L:                                                # بداية كل سطر كتابة من زمن شبه جملته المقيس
    ph = allp[b["id"]]["phrases"]; t0, t1 = ph[0][1], ph[-1][2]; pos, at = 0, []
    ends = np.cumsum([len(letters(w)) for w, *_ in ph])
    for c in b["caption"]:
        k = min(int(np.searchsorted(ends, pos, side="right")), len(ph) - 1); s0 = ends[k] - len(letters(ph[k][0]))
        at.append(round(((ph[k][1] + (ph[k][2] - ph[k][1]) * (pos - s0) / max(1, ends[k] - s0)) - t0) / (t1 - t0), 4)); pos += len(letters(c))
    b["cap_at"] = at
(HERE / "blocks.json").write_text(json.dumps(L, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
shots = {}
for b, x in allp.items():
    k = blocks[b]["imgs"][0]; shots[k] = round(shots.get(k, 0) + x["dur"], 3)
(HERE / "seconds.json").write_text(json.dumps(shots), encoding="utf-8")
print(shots, sum(shots.values()))
sys.exit(bad)
