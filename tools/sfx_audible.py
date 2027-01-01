# -*- coding: utf-8 -*-
"""كل مؤثر يُسمع ولا يغطي الكلام — درس بابليون (2027-01-01).

الإفساح للكلام (voice_first.clear) يحمي الراوي وحده؛ فإن جاء المؤثر خافتًا من ورقته اختفى تحته (92 من 117 في بابليون).
lift يرفع كل ضربة بمقدار ما ينقصها حتى AIM دون الكلام بعد الإفساح، بسقف MAX_UP، ثم يُفسح للكلام من جديد. والحَكَم حارسا
voice_first: gate (لا يغطي) وhits_missing (يُسمع). ما بلغ السقف ولم يُسمع يُسمّى ليُبدَّل صوته أو موضعه.
"""
from __future__ import annotations

import numpy as np

import voice_first as vf

AIM, MAX_UP, ROUNDS = -14.0, 27.0, 6
BED_UP = 6.0                                       # الجوّ تحت الكلام: يُسمع في الوقفات ولا يغطي


def windows(sfx: list, total: float, tail: float = 2.5) -> list:
    """[(بداية، نهاية، اسم)] من av_timeline: نافذة كل مؤثر حتى التالي أو tail ثانية."""
    s = sorted(sfx, key=lambda c: c["t"])
    return [(c["t"], min(total, c["t"] + tail, s[i + 1]["t"] if i + 1 < len(s) and s[i + 1]["t"] - c["t"] > 0.4 else total), c["id"])
            for i, c in enumerate(s)]


def _curve(n: int, hits: list, up: np.ndarray, sr: int) -> np.ndarray:
    g, r = np.zeros(n, np.float32), int(0.06 * sr)
    for (a, b, _), u in zip(hits, up):
        i, j = max(0, int(a * sr) - r), min(n, int(b * sr) + r)
        if u > 0 and j - i > 2 * r:
            w = np.full(j - i, u, np.float32)
            w[:r], w[-r:] = np.linspace(0, u, r), np.linspace(u, 0, r)
            g[i:j] = np.maximum(g[i:j], w)
    return g


def lift(voice: np.ndarray, stem: np.ndarray, bed: np.ndarray, hits: list, sr: int = 48000):
    """(المؤثرات والجوّ بعد الرفع والإفساح، مقدار رفع كل ضربة). stem: الضربات وحدها، bed: الجوّ."""
    n = min(len(voice), len(stem), len(bed))
    voice, stem, bed = voice[:n], stem[:n], bed[:n] * 10 ** (BED_UP / 20)
    up, best = np.zeros(len(hits)), None
    for _ in range(ROUNDS):
        x = stem * 10 ** (_curve(n, hits, up, sr) / 20) + bed
        best = vf.clear(voice, x, sr)[:n]
        need = AIM - np.array(vf.hit_levels(voice, best, hits, sr))
        new = np.clip(up + np.where(need > 0.5, need, 0), 0, MAX_UP)
        if np.allclose(new, up, atol=0.3):
            break
        up = new
    return best, up


def hits_missing(voice: np.ndarray, others: np.ndarray, hits: list, sr: int = 48000) -> list[str]:
    lv = vf.hit_levels(voice, others, hits, sr)
    return ["«%s» عند %.1f ث لا يُسمع: %.0f dB دون الكلام" % (n, t, -x) for (t, _, n), x in zip(hits, lv) if x < vf.HIT_MIN]
