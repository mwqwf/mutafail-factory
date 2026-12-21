# -*- coding: utf-8 -*-
"""مؤثّراتٌ صوتية طبيعية مركّبة من الضجيج — طلب المالك 2026-10-04: «أريده أقوى وأكثر إبهاراً».

حفيفُ الهواء (whoosh) حين تندفع كلمةٌ أو تنقلب الكاميرا، وارتطامٌ ثقيل (thud) حين تهبط الضربة المكتوبة أو يُختم التاريخ.
⛔ لا موسيقى ولا آلة ولا نغمة: كلّها ضجيجٌ مرشَّح (هواءٌ يندفع، وأرضٌ ترتطم ويتناثر غبارها) بلا أيّ ترددٍ ثابتٍ يُسمع نغماً —
فلا طبل ولا «بوم» لحنيّ. تُولَّد مرّةً لكلّ مونتاج في work/ وتُجدول في مسارٍ واحد (mont_hybrid: hits.wav).
"""
from __future__ import annotations

import math
import os
import wave

import numpy as np

SR = 48000


def _svf_bandpass(x, fc, q=0.9):
    """مرشّح حالةٍ متغيّرة بتردّد قطعٍ يتغيّر عيّنةً عيّنة (fc مصفوفة)."""
    low = band = 0.0
    out = np.empty_like(x)
    for i in range(len(x)):
        f = 2 * math.sin(math.pi * min(fc[i], SR / 6) / SR)
        high = x[i] - low - q * band
        band += f * high
        low += f * band
        out[i] = band
    return out


def _lowpass(x, fc):
    a = math.exp(-2 * math.pi * fc / SR)
    y = np.empty_like(x)
    s = 0.0
    for i in range(len(x)):
        s = (1 - a) * x[i] + a * s
        y[i] = s
    return y


def _norm(x, peak_db):
    m = float(np.abs(x).max()) or 1.0
    return x / m * (10 ** (peak_db / 20))


def whoosh(dur=0.55, f0=350.0, f1=2600.0, seed=0):
    """هواءٌ يندفع: ضجيجٌ بمرشّحٍ يصعد تردّده ثم يهبط (اقترابٌ ثم ابتعاد)، وغلافٌ يتصاعد ثم يخمد سريعاً."""
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.arange(n) / n
    peak = 0.62
    shape = np.where(t < peak, (t / peak) ** 2.2, 1 - np.clip((t - peak) / (1 - peak), 0, 1) ** 0.7)
    fc = f0 * (f1 / f0) ** np.clip(shape, 0, 1)
    x = _svf_bandpass(rng.normal(0, 1, n), fc, 0.7)
    body = _lowpass(rng.normal(0, 1, n), 220.0) * 2.5            # جسمٌ منخفض خفيف
    env = np.where(t < peak, (t / peak) ** 2.5, np.exp(-np.clip((t - peak) / (1 - peak), 0, 1) * 4.5))
    y = (x + 0.35 * body) * env
    fade = min(n, int(0.01 * SR))
    y[-fade:] *= np.linspace(1, 0, fade)
    return _norm(y, -4.0)


def thud(dur=0.9, seed=1):
    """ارتطامٌ ثقيل بالأرض: دفعةُ ضجيجٍ منخفضٍ تخمد سريعاً، ونقرةُ ارتطامٍ قصيرة، وتناثرُ غبارٍ خافت — بلا نغمة."""
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.arange(n) / SR
    low = _lowpass(_lowpass(rng.normal(0, 1, n), 140.0), 140.0) * np.exp(-t / 0.11) * 9.0
    click = rng.normal(0, 1, n) * np.exp(-t / 0.006)
    click = click - _lowpass(click, 900.0)                       # نقرةٌ عالية التردّد (ما فوق 900 هرتز)
    debris = _svf_bandpass(rng.normal(0, 1, n), np.full(n, 2200.0), 1.2) * np.exp(-t / 0.28) * 0.35
    y = low + 0.6 * click + debris
    att = int(0.002 * SR)
    y[:att] *= np.linspace(0, 1, att)
    return _norm(y, -2.0)


def _fft_band(x, lo, hi):
    """مرشّح حزمة سريع في مجال التردّد (للمقاطع الطويلة بدل الحلقة عيّنةً عيّنة)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def rumble(dur=12.0, lo=22.0, hi=95.0, seed=2):
    """هديرٌ عميقٌ متّصل تحت المشهد (دراسة 2026-12-19): ضجيجٌ منخفض بحزمةٍ عريضة وتموّجٍ بطيءٍ غير دوريّ — بلا نغمة ولا نبض.
    الحزمة أعرض من أن تُسمع نغمةً (tonal_gate)، والتموّج من ضجيجٍ مرشَّح لا من موجةٍ جيبية فلا إيقاع."""
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    body = _fft_band(rng.normal(0, 1, n), lo, hi)
    grit = _fft_band(rng.normal(0, 1, n), 120.0, 420.0) * 0.18     # حبيباتُ أرضٍ تهتزّ
    mod = _fft_band(rng.normal(0, 1, n), 0.05, 0.6)
    mod = 0.65 + 0.35 * mod / (np.abs(mod).max() or 1.0)
    y = (body + grit) * mod
    fade = int(1.5 * SR)
    y[:fade] *= np.linspace(0, 1, fade); y[-fade:] *= np.linspace(1, 0, fade)
    return _norm(y, -3.0)


def boom(dur=4.5, lo=24.0, hi=120.0, seed=5):
    """ضربةٌ سينمائية مهيبة (أمر المالك 2026-12-21): ارتطامٌ عميق تحت 120 هرتز بذيلٍ طويل يتلاشى كهزّة أرض،
    وطبقةُ تشقّقٍ خافتة في أوّله. ضجيجٌ مرشَّح بحزمةٍ عريضة لا موجةٌ جيبية، فلا نغمة ولا طبل (tonal_gate)."""
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.arange(n) / SR
    body = _fft_band(rng.normal(0, 1, n), lo, hi) * np.exp(-t / (dur * 0.28))
    air = _fft_band(rng.normal(0, 1, n), 140.0, 900.0) * np.exp(-t / 0.35) * 0.30
    crack = rng.normal(0, 1, n) * np.exp(-t / 0.012)
    crack = crack - _lowpass(crack, 1200.0)
    y = body * 3.0 + air + 0.35 * crack
    att = int(0.004 * SR)
    y[:att] *= np.linspace(0, 1, att)
    fade = int(0.8 * SR)
    y[-fade:] *= np.linspace(1, 0, fade)
    return _norm(y, -1.5)


LIBRARY = {  # ملفّات المكتبة المولَّدة: الاسم ⇒ (الدالّة، الوسائط). تنوّع البذور والأطوال يمنع تكرار الأذن نفسها
    'impact_1': (thud, (0.9, 21)), 'impact_2': (thud, (1.2, 22)), 'impact_3': (thud, (0.7, 23)), 'impact_4': (thud, (1.5, 24)),
    'whoosh_1': (whoosh, (0.55, 380, 2800, 31)), 'whoosh_2': (whoosh, (1.15, 180, 1300, 32)),
    'whoosh_3': (whoosh, (0.8, 260, 2000, 33)), 'whoosh_4': (whoosh, (1.6, 150, 900, 34)),
    'rumble_1': (rumble, (14.0, 22.0, 95.0, 41)), 'rumble_2': (rumble, (18.0, 28.0, 140.0, 42)),
    'rumble_3': (rumble, (12.0, 20.0, 70.0, 43)),
    'boom_1': (boom, (4.5, 24.0, 120.0, 51)), 'boom_2': (boom, (6.0, 26.0, 160.0, 52)),
    'boom_3': (boom, (3.5, 30.0, 150.0, 53)), 'boom_4': (boom, (5.0, 28.0, 180.0, 54)),
}


def library(sfx_dir):
    """يكتب الملفّات المولَّدة في assets/sfx بصيغة المكتبة (ogg opus أحادي 48kHz) إن غابت."""
    import subprocess
    import tempfile
    made = []
    for name, (fn, args) in LIBRARY.items():
        out = os.path.join(sfx_dir, name + '.ogg')
        if os.path.exists(out):
            continue
        with tempfile.TemporaryDirectory() as td:
            w = write(os.path.join(td, 'x.wav'), fn(*args))
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-ac', '1', '-ar', '48000', '-c:a', 'libopus', '-b:a', '96k', out],
                           check=True)
        made.append(name)
    return made


def write(path, y):
    pcm = (np.clip(y, -1, 1) * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return path


def bank(work):
    """يولّد بنك المؤثّرات في work/sfx إن لم يكن (حتميّ بالبذور، فالنتيجة نفسها في كلّ شوط)."""
    d = os.path.join(work, 'sfx'); os.makedirs(d, exist_ok=True)
    spec = {'whoosh_fast': lambda: whoosh(0.55, 380, 2800, 3),
            'whoosh_slow': lambda: whoosh(1.15, 180, 1300, 5),
            'thud': lambda: thud(0.9, 7),
            'thud_soft': lambda: thud(0.6, 11) * 0.7}
    out = {}
    for k, fn in spec.items():
        p = os.path.join(d, k + '.wav')
        if not os.path.exists(p):
            write(p, fn())
        out[k] = p
    return out


def mix(hits, dur, bank_paths, out):
    """يجمع المؤثّرات القصيرة [(بداية بالثواني، اسم المؤثّر، مستوى)] في مسارٍ واحدٍ بطول dur."""
    n = int(SR * dur) + SR
    acc = np.zeros(n, np.float32)
    cache = {}
    for st, name, vol in hits:
        if name not in cache:
            with wave.open(bank_paths[name], 'rb') as w:
                cache[name] = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32767
        y = cache[name] * vol
        i = int(max(0.0, st) * SR)
        j = min(n, i + len(y))
        if j > i:
            acc[i:j] += y[:j - i]
    peak = float(np.abs(acc).max())
    if peak > 0.98:                                              # تراكبٌ نادر: يُخفض المسار كلّه لا يُقصّ
        acc *= 0.98 / peak
    return write(out, acc[:int(SR * dur)])


if __name__ == '__main__':
    import sys
    if sys.argv[1:2] == ['library']:
        d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'sfx')
        print('مولَّد:', ' '.join(library(d)) or 'لا شيء (موجودة)')
