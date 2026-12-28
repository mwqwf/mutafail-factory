# -*- coding: utf-8 -*-
"""يقطّع ملفات الفصول (ch01.wav…) التي ولّدها وكيل المتصفح من ورقة tools/voice_sheet.py إلى صوت لكل كتلة — بابليون 2026-12-28.

    python3 tools/voice_chapters.py PROJECT VOICE_DIR OUT_AUDIO [--fix FIX.json]

لا تفريغ ولا مفتاح ولا شبكة: يُنطق نص كل كتلة بمولّد مرجعي محلي (espeak-ng، للمحاذاة وحدها ولا يدخل الفيلم)، ويُحاذى الفصل به زمنياً،
ثم يوضع كل حدّ في أقرب سكتة حقيقية. ما بقي فيه شك (حدّ بعيد عن تقديره، أو سرعة نطق شاذة) يُسمّى ويُسقط الأمر حتى يُحسم في FIX.json:
{"d_007": 26.7} أي نهاية الكتلة d_007 عند 26.7 ث من ملف فصلها، بسبب يُكتب في "why".
--pace 86: يبطّئ الفصول الأسرع من هذا الإيقاع (كلمة في الدقيقة بالوقفات، كمقياس audio_checks) بلا تغيير طبقة الصوت، بحدّ أقصى 10٪؛
والمونتاج يسرّع الصوت كله 1.05، فأقصى إبطاء مسموع نحو 5٪.
وإن نُقلت كتلة في السيناريو بعد التسجيل داخل فصلها: "moved" في FIX.json، {"معرّفها الآن": "معرّفها في ورقة الصوت"}.
الكتلة تحمل سكتتها الأصلية بعد طرح فاصل المونتاج، فلا يتغير إيقاع الأداء.
يحتاج: pip install librosa soundfile espeakng-loader
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess as sp
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import voice_sheet  # noqa: E402

SR, HOP, MONT_GAP = 24000, 240, 0.30
OFF_MAX, RATE = 0.45, (4.0, 13.0)      # ث بين الحدّ وتقديره · أحرف في الثانية بلا سكتة الختام


def letters(t: str) -> int:
    return len(re.sub(r"[\W\u064b-\u065f\u0670\u0640]", "", t))


def silences(db: np.ndarray, below: float = -42, min_frames: int = 10) -> list[tuple[float, float]]:
    """السكتات (بداية، نهاية) بالثواني من منحنى الشدة بإطارات HOP."""
    out, i = [], 0
    while i < len(db):
        j = i
        while j < len(db) and db[j] < below:
            j += 1
        if j - i >= min_frames:
            out.append((i * HOP / SR, j * HOP / SR))
        i = max(j, i + 1)
    return out


def choose(est: list[float], sil: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """سكتة لكل حدّ، متزايدة الترتيب، بأقل بعد عن التقدير مع تفضيل السكتة الأطول (برمجة ديناميكية)."""
    k, m = len(est), len(sil)
    if not k:
        return []
    if m < k:
        raise ValueError("السكتات (%d) أقل من الحدود (%d)" % (m, k))
    cost = lambda a, b: abs(sum(sil[b]) / 2 - est[a]) - 1.2 * min(sil[b][1] - sil[b][0], 1.0)
    c, back = np.full((k, m), 1e9), np.zeros((k, m), int)
    for b in range(m):
        c[0, b] = cost(0, b)
    for a in range(1, k):
        for b in range(a, m):
            p = int(np.argmin(c[a - 1, :b]))
            c[a, b], back[a, b] = c[a - 1, p] + cost(a, b), p
    b = int(np.argmin(c[-1]))
    pick = [b]
    for a in range(k - 1, 0, -1):
        b = back[a, b]
        pick.append(b)
    return [sil[x] for x in reversed(pick)]


def spans(cuts: list[tuple[float, float]], head: float, tail: float, total: float) -> list[tuple[float, float]]:
    """مدى كل كتلة: من بداية كلامها إلى ما قبل التالية بفاصل المونتاج، فتُحفظ السكتة الأصلية ولا يُضاعف الفاصل."""
    st = [max(0.0, head - 0.04)] + [max((a + b) / 2, b - 0.04) for a, b in cuts]
    en = [max(a + min(0.04, (b - a) / 2), b - 0.04 - MONT_GAP) for a, b in cuts] + [min(total, tail + 0.25)]
    return list(zip(st, en))


def tempo_for(words: int, seconds: float, n: int, pace: float, floor: float = 0.90) -> float:
    """معامل السرعة الذي يبلغ به الفصل الإيقاع المطلوب (seconds بلا فواصل المونتاج)، بين floor و1."""
    want = words * 60 / pace - n * MONT_GAP
    return round(min(1.0, max(floor, seconds / want)), 3) if want > 0 else 1.0


def sheet_order(blocks: list[dict], moved: dict) -> list[dict]:
    """كتل الفصل بترتيب ورقة الصوت: id معرّفها في الورقة وout معرّفها الآن."""
    text, inv = {b["id"]: b["text"] for b in blocks}, {old: new for new, old in moved.items()}
    out = [dict(id=b["id"], out=inv.get(b["id"], b["id"])) for b in blocks]
    if sorted(x["out"] for x in out) != sorted(text):
        raise ValueError("moved ليس تبديلاً داخل الفصل")
    return [dict(x, text=text[x["out"]]) for x in out]


def reference(texts: list[str]) -> list[np.ndarray]:
    import ctypes
    import espeakng_loader as el
    import librosa
    lib, buf = ctypes.CDLL(el.get_library_path()), []
    cb_t = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(ctypes.c_short), ctypes.c_int, ctypes.c_void_p)

    def got(wav, n, _):
        if wav and n > 0:
            buf.append(ctypes.string_at(wav, 2 * n))
        return 0
    cb = cb_t(got)
    lib.espeak_Synth.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_uint, ctypes.c_int, ctypes.c_uint, ctypes.c_uint,
                                 ctypes.c_void_p, ctypes.c_void_p]
    lib.espeak_SetSynthCallback.argtypes = [cb_t]
    rate = lib.espeak_Initialize(2, 0, str(el.get_data_path()).encode(), 0)
    lib.espeak_SetSynthCallback(cb)
    if rate <= 0 or lib.espeak_SetVoiceByName(b"ar"):
        raise SystemExit("⛔ مولّد المحاذاة المرجعي لا يعمل")
    out = []
    for t in texts:
        buf.clear()
        raw = t.encode() + b"\0"
        lib.espeak_Synth(raw, len(raw), 0, 0, 0, 1, None, None)
        lib.espeak_Synchronize()
        x = np.frombuffer(b"".join(buf), "i2").astype("f4") / 32768
        out.append(librosa.effects.trim(librosa.resample(x, orig_sr=rate, target_sr=SR), top_db=40)[0])
    return out


def _feat(a):
    import librosa
    m = librosa.feature.mfcc(y=a, sr=SR, n_mfcc=20, hop_length=HOP, n_fft=1024)[1:]
    return (m - m.mean(1, keepdims=True)) / (m.std(1, keepdims=True) + 1e-6)


def boundaries(a: np.ndarray, ref: list[np.ndarray]) -> list[float]:
    """الزمن المقدّر لكل حدّ بين كتلتين، بمحاذاة الفصل كله بالنطق المرجعي."""
    import librosa
    gap, pos, seq, t = np.full(int(.35 * SR), 1e-5, "f4"), [], [], 0
    for x in ref:
        pos.append((t, t + len(x)))
        seq += [x, gap]
        t += len(x) + len(gap)
    _, wp = librosa.sequence.dtw(_feat(np.concatenate(seq)), _feat(a), metric="cosine",
                                 step_sizes_sigma=np.array([[1, 1], [1, 2], [2, 1], [0, 1], [1, 0]]),
                                 weights_mul=np.array([1, 1, 1, 1.2, 1.2]))
    wp = wp[::-1]
    f = lambda s: float(np.interp(s / HOP, wp[:, 0], wp[:, 1])) * HOP / SR
    return [(f(pos[k][1]) + f(pos[k + 1][0])) / 2 for k in range(len(ref) - 1)]


def chapter(path: Path, blocks: list[dict], ref: list[np.ndarray], fix: dict) -> tuple[np.ndarray, list[dict]]:
    import librosa
    import soundfile as sf
    a, sr = sf.read(path, dtype="float32")
    if sr != SR or a.ndim != 1:
        raise SystemExit("⛔ %s: المطلوب %d هرتز وقناة واحدة" % (path.name, SR))
    total = len(a) / SR
    db = 20 * np.log10(librosa.feature.rms(y=a, frame_length=480, hop_length=HOP)[0] + 1e-6)
    est = boundaries(a, ref)
    # الأداء المتسارع سكتاته قصيرة: تُجرَّب العتبة المعتادة ثم الألين، ويُؤخذ الأقرب إلى التقدير
    best = None
    for below, mf in ((-42, 10), (-36, 6)):
        s = [x for x in silences(db, below, mf) if x[0] > .05 and x[1] < total - .05]
        if len(s) < len(est):
            continue
        c = choose(est, s)
        err = sum(abs(sum(x) / 2 - e) for x, e in zip(c, est))
        if best is None or err < best[0] * 0.6:
            best = (err, c)
    if best is None:
        raise SystemExit("⛔ %s: لا سكتات تكفي حدود الكتل" % path.name)
    cuts = list(best[1])
    for k, b in enumerate(blocks[:-1]):
        if b["id"] in fix:
            t = float(fix[b["id"]])
            s = [x for x in silences(db, -30, 2) if x[0] - .05 <= t <= x[1] + .05]
            cuts[k] = s[0] if s else (t - .02, t + .02)
    edge = silences(db)
    head = edge[0][1] if edge and edge[0][0] < .05 else 0.0
    tail = edge[-1][0] if edge and edge[-1][1] > total - .05 else total
    rows = []
    st, en = [head] + [c[1] for c in cuts], [c[0] for c in cuts] + [tail]
    for k, (b, (s, e)) in enumerate(zip(blocks, spans(cuts, head, tail, total))):
        off = sum(cuts[k]) / 2 - est[k] if k < len(cuts) else 0.0
        r = letters(b["text"]) / max(en[k] - st[k], .01)
        why = []
        if abs(off) > OFF_MAX and b["id"] not in fix:
            why.append("حدّها بعيد عن تقديره %.2f ث" % off)
        if not RATE[0] <= r <= RATE[1]:
            why.append("سرعة نطق شاذة %.1f حرف/ث" % r)
        rows.append(dict(id=b.get("out", b["id"]), file=path.name, s=round(s, 3), e=round(e, 3), rate=round(r, 1), off=round(off, 2), doubt="، ".join(why)))
    return a, rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path)
    ap.add_argument("voice", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--fix", type=Path)
    ap.add_argument("--pace", type=float, default=0)
    ap.add_argument("--floor", type=float, default=0.90, help="أدنى معامل سرعة")
    o = ap.parse_args(argv)
    import soundfile as sf
    fix = json.loads(o.fix.read_text(encoding="utf-8")) if o.fix else {}
    chs = voice_sheet.chapters(o.project)
    miss = [n for n in range(1, len(chs) + 1) if not (o.voice / ("ch%02d.wav" % n)).is_file()]
    if miss:
        raise SystemExit("⛔ فصول ناقصة: %s" % miss)
    for c in chs:
        c["blocks"] = sheet_order(c["blocks"], {k: v for k, v in fix.get("moved", {}).items() if k in {b["id"] for b in c["blocks"]}})
    ref = reference([b["text"] for c in chs for b in c["blocks"]])
    o.out.mkdir(parents=True, exist_ok=True)
    rows, i = [], 0
    for n, c in enumerate(chs, 1):
        k = len(c["blocks"])
        a, r = chapter(o.voice / ("ch%02d.wav" % n), c["blocks"], ref[i:i + k], fix)
        i += k
        w = sum(len(re.findall(r"[\u0621-\u064A]+", re.sub(r"[\u064B-\u0652\u0670]", "", b["text"]))) for b in c["blocks"])
        t = tempo_for(w, sum(x["e"] - x["s"] for x in r), k, o.pace, o.floor) if o.pace else 1.0
        for x in r:
            f, x["tempo"] = o.out / (x["id"] + ".wav"), t
            for mark in (".dc", ".fs"):          # علامات إصلاح تركتها audio_checks لصوت سابق: تمنع إصلاح الجديد
                Path(str(f) + mark).unlink(missing_ok=True)
            sf.write(f, a[int(x["s"] * SR):int(x["e"] * SR)], SR, subtype="PCM_16")
            if t < 1:
                tmp = f.with_suffix(".tmp.wav")
                sp.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-af", "rubberband=tempo=%.3f:pitchq=quality:transients=smooth" % t,
                        "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(tmp)], check=True)
                tmp.replace(f)
        rows += r
    (o.out / "cuts.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    doubt = [x for x in rows if x["doubt"]]
    for x in doubt:
        print("✗ %s (%s عند %.2f–%.2f): %s" % (x["id"], x["file"], x["s"], x["e"], x["doubt"]))
    print("%s %d كتلة من %d فصلاً" % ("⛔" if doubt else "✅", len(rows), len(chs)))
    return 1 if doubt else 0


if __name__ == "__main__":
    sys.exit(main())
