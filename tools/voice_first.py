# -*- coding: utf-8 -*-
"""الكلام أولاً — أمر المالك 2026-12-29: «المؤثرات ضرورية جدا… لكن يجب ان لاتشوش على الصوت». لكل فيلم وكل ريل.

المؤثرات تبقى كثيرة ومسموعة، لكنها تُفسح للكلام في تردداته هو، لحظة نطقه وحدها، ثم تعود كاملة في الوقفة:
  clear(voice, others, sr)   يخفض كل نطاق ترددي من المؤثرات حين يقترب من كلام النطاق نفسه (BANDS)، ولا يمسّ الوقفات
  gate(voice, others, sr)    يقيس الملف الفعلي: نسبة زمن الكلام الذي تقترب فيه المؤثرات من الحروف (الموانع نصوصاً، وفارغة = سليم)
  absent(voice, others, hits, sr)  الحدّ المقابل: يرفض المؤثر الذي لا يُسمع، والريل الذي خلا من المؤثرات
  smear(path)                وضوح مفاصل الكلام؛ يكشف الصوت المُمَطّط أو المبلول (صدى)
سبب الأداة: الدكّ القديم كان يقيس الجهارة كلها، فيمرّ مؤثّر ضعيف في مجموعه قويّ في 1–4 كيلوهرتز حيث تُميَّز الحروف. بابليون قبلها: 12٪ من الكلام دون 12 dB.

أمر المالك 2027-01-01 («لماذا المؤثرات غابت تماما؟»): الهوامش الأولى (19–21 dB في كل النطاقات، وصبر 0.22 ث بعد كل كلمة) أنزلت مؤثرات
ريلي 31 ديسمبر إلى 21–23 dB دون الكلام فاختفت، والحارس لا يرفض إلا المزعج. الآن: الغليظ حرّ، والحروف محميّة بـ16 dB، والوقفة القصيرة
تُفتح للمؤثر، وللسماع حدّ أدنى. القياس على الريلين نفسيهما: المؤثرات من ‎−21 و‎−23 إلى نحو ‎−13 و‎−15 dB، ووضوح الكلام (STOI) 0.99.

    python3 tools/voice_first.py gate VOICE.wav OTHERS.wav
    python3 tools/voice_first.py smear AUDIO_DIR [RAW_DIR]
"""
from __future__ import annotations

import glob
import os
import sys

import numpy as np

NFFT, HOP = 2048, 512
# (من، إلى) هرتز ← كم يجب أن يعلو الكلام على كل ما سواه (dB). الغليظ أخفّ قيداً: يُحسّ ولا يغطي حرفاً
BANDS = [(0, 120, -4), (120, 300, 5), (300, 700, 14), (700, 1400, 16), (1400, 2500, 16), (2500, 4000, 16), (4000, 6500, 16), (6500, 24000, 13)]
AHEAD, HOLD, RELEASE = 0.06, 0.10, 0.15     # ث: يُفسح قبل الكلمة، ويصبر بين كلمتين، ثم يعود بتدرّج
ACTIVE = -32.0                              # dB دون جهارة الكلام المعتادة: ما فوقها كلام
FLOOR = -30.0                               # أقصى خفض
PAUSE_MIN, PAUSE_AIM, PAUSE_LIFT = 0.3, -12.0, 8.0   # وقفة أطول من 0.3 ث: ترتفع فيها المؤثرات حتى 12 دون الكلام، بـ8 dB على الأكثر
KEY_BANDS = ((300, 1000), (1000, 4000), (4000, 8000))
NEAR, SHARE_MAX, MED_MIN = 9.0, 0.05, 15.0    # لا يزيد الكلام الذي يقترب منه مؤثّر دون 9 dB على 5٪، ووسيط الهامش 15 dB على الأقل
HIT_MIN, ALL_MIN, GAP_MAX = -17.0, -18.0, 8.0 # ذروة كل ضربة (100 مث) ومجموع المؤثرات دون الكلام على الأكثر، وأطول مدة بلا ضربة مسموعة


def _stft(x: np.ndarray):
    n = 2 + (len(x) + NFFT) // HOP
    p = np.zeros(NFFT + n * HOP, np.float32)
    p[NFFT:NFFT + len(x)] = x
    fr = np.lib.stride_tricks.sliding_window_view(p, NFFT)[::HOP][:n]
    return np.fft.rfft(fr * WIN, axis=1).astype(np.complex64)


WIN = np.sqrt(np.hanning(NFFT + 1)[:-1]).astype(np.float32)


def _istft(X: np.ndarray, n: int) -> np.ndarray:
    fr = np.fft.irfft(X, NFFT, axis=1).astype(np.float32) * WIN
    out = np.zeros(NFFT + len(X) * HOP, np.float32)
    for q in range(NFFT // HOP):                     # جمع التداخل على دفعات غير متراكبة
        part = fr[q::NFFT // HOP]
        out[q * HOP:q * HOP + part.size] += part.reshape(-1)
    return out[NFFT:NFFT + n] / (NFFT / HOP / 2)


def _hold(e: np.ndarray, sr: int, back: float, fwd: float) -> np.ndarray:
    """أعلى قيمة من fwd ث قبل الإطار إلى back ث بعده (ينظر أمامه فيُفسح قبل الكلمة)."""
    from scipy.ndimage import maximum_filter1d
    a, b = max(1, int(back * sr / HOP)), max(1, int(fwd * sr / HOP))
    return maximum_filter1d(e, a + b + 1, axis=0, origin=(b - a) // 2 if abs(b - a) // 2 <= (a + b) // 2 else 0, mode="nearest")


def _bins(sr: int):
    f = np.fft.rfftfreq(NFFT, 1 / sr)
    return f, [(np.flatnonzero((f >= a) & (f < b)), m) for a, b, m in BANDS]


def _level(total: np.ndarray) -> float:
    """جهارة الكلام المعتادة من إطاراته العالية."""
    db = 10 * np.log10(total + 1e-12)
    top = np.percentile(db, 90)
    return float(np.mean(db[db > top - 12])) if len(db) else -120.0


def clear(voice: np.ndarray, others: np.ndarray, sr: int = 48000) -> np.ndarray:
    """others بعد أن تُفسح للكلام نطاقاً نطاقاً. الطول نفسه، والوقفات كما كانت."""
    n = len(others)
    v = np.zeros(n, np.float32)
    v[:min(n, len(voice))] = voice[:n]
    if not n or float(np.abs(v).max()) < 1e-4:
        return others.astype(np.float32).copy()
    out = np.zeros(n, np.float32)
    step, pad = 60 * sr, NFFT * 24                   # قطعة قطعة: فيلم كامل لا يسع الذاكرة
    lev = _level((np.lib.stride_tricks.sliding_window_view(v, NFFT)[::HOP * 8] ** 2).mean(1)) if n > NFFT else -30.0
    for s in range(0, n, step):
        a, b = max(0, s - pad), min(n, s + step + pad)
        y = _clear(v[a:b], others[a:b].astype(np.float32), sr, lev)
        e = min(n, s + step)
        out[s:e] = y[s - a:e - a]
    return _open(v, out, sr, lev)


def _open(v, o, sr, lev):
    """الوقفة موضع المؤثّر المناسب: يعلو فيها ما خفت، بتدرّج يبدأ بعد آخر حرف وينتهي قبل أول حرف."""
    w = sr // 20
    n = len(v) // w
    db = lambda x: 10 * np.log10((x[:n * w].reshape(-1, w) ** 2).mean(1) + 1e-12)
    q, lo, g, i = db(v) < lev + ACTIVE, db(o), np.zeros(n), 0
    while i < n:
        j = i
        while j < n and q[j]:
            j += 1
        if (j - i) * w / sr >= PAUSE_MIN:
            up = min(PAUSE_LIFT, lev + PAUSE_AIM - float(lo[i:j].max()))
            if up > 0:
                x = np.arange(j - i) + 0.5
                g[i:j] = up * np.clip(np.minimum(x, (j - i) - x) / 2, 0, 1)
        i = max(j, i + 1)
    if not g.any():
        return o
    return (o * 10 ** (np.interp(np.arange(len(o)), (np.arange(n) + 0.5) * w, g) / 20)).astype(np.float32)


def _clear(v, o, sr, lev):
    from scipy.ndimage import gaussian_filter1d, minimum_filter1d
    V, O = _stft(v), _stft(o)
    f, bins = _bins(sr)
    pv, po = np.abs(V) ** 2, np.abs(O) ** 2
    norm = (WIN ** 2).sum() * NFFT / 2
    tot = _hold(pv.sum(1) / norm, sr, AHEAD, HOLD)
    # 1 تحت الكلام، و0 في الوقفة، وبينهما تدرّج
    act = np.clip((10 * np.log10(tot + 1e-12) - (lev + ACTIVE)) / 8, 0, 1)
    cen, gains = [], []
    for ix, m in bins:
        if not len(ix):
            continue
        ev = gaussian_filter1d(_hold(pv[:, ix].sum(1), sr, 0.05, 0.05), 6, mode="nearest")
        eo = _hold(po[:, ix].sum(1), sr, 0.03, 0.03)
        g = 10 * np.log10((ev + 1e-9) / (eo + 1e-9)) - m
        g = np.clip(g, FLOOR, 0) * act
        k = max(1, int(AHEAD * sr / HOP))
        g = minimum_filter1d(g, 2 * k + 1, mode="nearest")
        g = np.minimum(g, gaussian_filter1d(g, RELEASE * sr / HOP / 3, mode="nearest"))
        gains.append(gaussian_filter1d(g, 2.5, mode="nearest"))
        cen.append(np.sqrt(max(f[ix[0]], 30) * f[ix[-1]]))
    G = np.array(gains).T                            # إطار × نطاق، يُستكمل بين مراكز النطاقات فلا درجات مسموعة
    lx, lc = np.log(np.maximum(f, 20)), np.log(cen)
    j = np.clip(np.searchsorted(lc, lx) - 1, 0, len(lc) - 2)
    w = np.clip((lx - lc[j]) / (lc[j + 1] - lc[j]), 0, 1).astype(np.float32)
    dB = G[:, j] * (1 - w) + G[:, j + 1] * w
    return _istft(O * (10 ** (dB / 20)).astype(np.float32), len(o))


def measure(voice: np.ndarray, others: np.ndarray, sr: int = 48000) -> dict:
    """هامش الكلام فوق كل ما سواه أثناء الكلام، لكل نطاق (نوافذ 200 مث)، ومستوى المؤثرات في الوقفات."""
    import scipy.signal as g
    n = min(len(voice), len(others))
    v, o, w = voice[:n], others[:n], int(0.2 * sr)
    lv = lambda x: 10 * np.log10((x[:n // w * w].reshape(-1, w).astype(np.float64) ** 2).mean(1) + 1e-12)
    L = lv(v)
    top = np.percentile(L, 90)
    on, off = L > top - 14, L < top - 35
    out = {}
    for a, b in KEY_BANDS:
        s = g.butter(4, [a, min(b, sr * 0.49)], "band", fs=sr, output="sos")
        d = (lv(g.sosfilt(s, v)) - lv(g.sosfilt(s, o)))[on]
        out["%d-%d" % (a, b)] = dict(median=round(float(np.median(d)), 1), worst10=round(float(np.percentile(d, 10)), 1),
                                     near=round(float((d < NEAR).mean()), 4), at=[round(float(t), 1) for t in (np.flatnonzero(on)[d < NEAR] * 0.2)[:12]])
    out["pauses"] = round(float(np.median(lv(o)[off]) - top), 1) if off.any() else None
    return out


def gate(voice: np.ndarray, others: np.ndarray, sr: int = 48000) -> list[str]:
    m, errs = measure(voice, others, sr), []
    for k, x in m.items():
        if k == "pauses":
            continue
        if x["near"] > SHARE_MAX:
            errs.append("المؤثّرات تقترب من الكلام في نطاق %s هرتز: %.1f٪ من زمن الكلام دون %.0f dB (الحدّ %.0f٪)، منها عند %s ث"
                        % (k, x["near"] * 100, NEAR, SHARE_MAX * 100, x["at"][:6]))
        if x["median"] < MED_MIN:
            errs.append("هامش الكلام في نطاق %s هرتز وسيطه %.1f dB دون %.0f" % (k, x["median"], MED_MIN))
    return errs


def _rms(x):
    return 20 * np.log10(float(np.sqrt(np.mean(np.square(x, dtype=np.float64)))) + 1e-9) if len(x) else -180.0


def hit_levels(voice, others, hits, sr=48000):
    """ذروة كل ضربة في المزج الفعلي (أعلى 100 مث فيها) منسوبةً إلى الكلام. hits: [(بداية، نهاية، اسم)]."""
    ref, w = _rms(voice[np.abs(voice) > 0.01]), sr // 10
    out = []
    for t, e, _ in hits:
        x = others[int(t * sr):int(e * sr)]
        out.append(max((_rms(x[i:i + w]) for i in range(0, max(1, len(x) - w + 1), w // 2)), default=-180.0) - ref)
    return out


def absent(voice: np.ndarray, others: np.ndarray, hits: list, sr: int = 48000) -> list[str]:
    """الحدّ الأدنى للسماع، على المزج بعد الإفساح لا على الورقة: المؤثر المكتوب الذي لا يُسمع كالمؤثر الغائب."""
    if not hits:
        return ["لا ضربة مؤثر واحدة في المزج: المؤثرات إلزامية في كل عمل، بأي أداة صُنعت صوره"]
    lv, total = hit_levels(voice, others, hits, sr), len(voice) / sr
    errs = ["«%s» عند %.1f ث لا يُسمع: ذروته %.0f dB دون الكلام، والحدّ %.0f" % (n, t, -x, -HIT_MIN) for (t, _, n), x in zip(hits, lv) if x < HIT_MIN]
    all_ = _rms(others) - _rms(voice[np.abs(voice) > 0.01])
    if all_ < ALL_MIN:
        errs.append("المؤثرات كلها %.0f dB دون الكلام، والحدّ %.0f: لن تُسمع على الهاتف" % (-all_, -ALL_MIN))
    ts = [0.0] + sorted(t for (t, _, _), x in zip(hits, lv) if x >= HIT_MIN) + [total]
    errs += ["من %.1f إلى %.1f ث بلا ضربة مسموعة: أضف مؤثرًا لفعل يُرى أو يُقال هناك" % (a, b) for a, b in zip(ts, ts[1:]) if b - a > GAP_MAX]
    return errs


def smear(x: np.ndarray, sr: int) -> float:
    """نصيب التموّج السريع (20–120 هرتز، نبض الحنجرة وحافة الحرف) إلى تموّج المقاطع (4–16) في غلاف الكلام.
    المدّ والصدى يمحوان السريع: قيس على الفصل نفسه 0.77 في التسجيل الأصلي، و0.36 بعد الإبطاء بأداة المدّ، و0.75 بعد atempo=1.05."""
    import scipy.signal as g
    e = np.abs(g.hilbert(g.sosfilt(g.butter(4, [300, 3800], "band", fs=sr, output="sos"), x)))
    k = sr // 400
    e = g.resample_poly(e, 1, k)
    f, p = g.welch(e, sr / k, nperseg=min(len(e), 800))
    return float(p[(f > 20) & (f < 120)].sum() / (p[(f >= 4) & (f <= 16)].sum() + 1e-15))


SMEAR_KEEP = 0.80       # صوت الفيلم يحفظ 80٪ على الأقل من حدّة التسجيل الأصلي


def _read(p):
    import soundfile as sf
    x, sr = sf.read(p, dtype="float32")
    return (x if x.ndim == 1 else x.mean(1)), sr


def mix_files(voice: str, others: str | None, out: str, sr: int = 48000) -> str:
    """يمزج ملف الكلام وملف المؤثرات لأدوات الريلز، والكلام أولاً. المخرج أحاديّ بلا تسوية جهارة."""
    import subprocess as sp
    rd = lambda p: np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                                        capture_output=True, check=True).stdout, np.float32)
    v = rd(voice)
    o = np.zeros(len(v), np.float32)
    if others:
        x = rd(others)[:len(v)]
        o[:len(x)] = x
        o = clear(v, o, sr)
        for e in gate(v, o, sr):
            raise SystemExit("⛔ " + e)
    y = v + o
    y = y * min(1.0, 0.98 / (float(np.abs(y).max()) + 1e-9))
    sp.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", out], input=y.astype(np.float32).tobytes(), check=True)
    return out


def _dir(d: str) -> float:
    fs = [f for f in sorted(glob.glob(os.path.join(d, "*.wav")))]
    if not fs:
        raise SystemExit("⛔ لا ملفات صوت في " + d)
    xs = [_read(f) for f in fs]
    return smear(np.concatenate([x for x, _ in xs]), xs[0][1])


def main(a: list[str]) -> int:
    if len(a) >= 3 and a[0] == "gate":
        (v, s), (o, s2) = _read(a[1]), _read(a[2])
        if s != s2:
            raise SystemExit("⛔ معدّلا العيّنات مختلفان")
        print(measure(v, o, s))
        e = gate(v, o, s)
        for x in e:
            print("✗", x)
        print("⛔ المؤثّرات تشوّش على الكلام" if e else "✅ الكلام واضح فوق كل المؤثّرات")
        return 1 if e else 0
    if len(a) >= 2 and a[0] == "smear":
        m = _dir(a[1])
        print("حدّة المفاصل %.3f" % m)
        if len(a) > 2:
            r = _dir(a[2])
            print("والأصل %.3f، فالمحفوظ %.0f٪" % (r, 100 * m / r))
            if m < SMEAR_KEEP * r:
                print("⛔ الصوت مُمَطّط أو مبلول: يُسمع صدى")
                return 1
        return 0
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
