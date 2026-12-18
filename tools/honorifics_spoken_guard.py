# -*- coding: utf-8 -*-
"""حارس نطق الصلاة على النبي ﷺ والترضي والترحم — أمر المالك: «الصلاة على النبي صلى الله عليه وسلم والترحم يجب أن يُنطق، ولا يُكتفى فقط بكتابته».

قبل أي توليد (أمر المالك 2026-12-18): يفحص هذا الحارس نفسه نصَّ السيناريو/الكتل (--script):
كل ذكر سيطلبه عند المونتاج يجب أن تكون صيغته مكتوبة بعده في النص نفسه بصيغة يقبلها فاحص
النطق نفسه، فيفشل السيناريو عند بوابة ما قبل الإنتاج لا عند المونتاج بعد توليد الصوت.

بعد توليد الصوت وقبل المونتاج، وقبل النشر:
  1) يجمع من نص الكتل المنطوق (blocks.json، وإلا script.md) كل ذكر للنبي ﷺ أو لصحابي أو لعَلَم،
     بقواعد tools/honorifics_guard.py نفسها وقوائمها، بعد حذف الصيغ المكتوبة حتى تُحصى المواضع التي كُتبت فيها الصيغة.
  2) يفرّغ صوت كل كتلة audio/<id>.wav، أو الصوت النهائي، بأداة التفريغ المحلية (openai-whisper small، على مقاطع مقطوعة عند السكوت)، مع حفظ النتيجة
     وإعادة استعمالها ما دامت بصمة الصوت لم تتغير.
  3) يطابق كلمات النص المسموع بكلمات التفريغ، ويفحص ما بعد كل اسم: هل نُطقت الصيغة المطلوبة.
     يتسامح مع أخطاء التفريغ المعتادة (صلى/صلّى/صلا، عنه/عنهو، رحمه/رحمت، سقوط كلمة «وسلم» مع بقاء «صلى الله عليه»…).
  4) يرفض إن لم تُنطق الصيغة، ويذكر الكتلة والتوقيت والاسم والصيغة الناقصة، والإصلاح: إعادة توليد الكتلة.
لا مفتاح تجاوز. كل فحص يُلحق أسطره في ops/guards/honorifics_log.jsonl.

الاستعمال:
  python tools/honorifics_spoken_guard.py PROJECT [--film NAME] [--transcript JSON] [--no-log]
  python tools/honorifics_spoken_guard.py PROJECT --script   # فحص النص المكتوب قبل أي توليد (تستدعيه بوابة ما قبل الإنتاج)
  --transcript: تفريغ محفوظ (قائمة مقاطع فيها words: [{w,s,e}]) بدل التفريغ، للتجربة على صوت نهائي.
"""
from __future__ import annotations

import argparse
import datetime
import difflib
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import honorifics_guard as hg  # noqa: E402

HONORIFIC_RX = re.compile(
    r"(?:صلى|صلّى)\s+الله\s+(?:تعالى\s+)?عليه\s*(?:وآله\s*)?(?:وسلم)?"
    r"|عليه\s+الصلاة\s+والسلام|صلوات\s+الله\s+وسلامه\s+عليه|\uFDFA"
    r"|(?:رضي|رضى)\s+الله\s+(?:تعالى\s+)?عن(?:ه|ها|هما|هم|هن)"
    r"|رضوان\s+الله\s+(?:تعالى\s+)?علي\w*"
    r"|رحم(?:ه|ها|هما|هم|هن)\s+الله|رحمة\s+الله\s+علي\w*"
    r"|عليهما\s+السلام|عليهم\s+السلام|عليه\s+السلام"
)

REQ = {
    "prophet": "صلى الله عليه وسلم",
    "companion": "رضي الله عنه",
    "figure": "رحمه الله",
    "other_prophet": "عليه السلام",
}


def strip_honorifics(text: str) -> str:
    """يحذف الصيغ المكتوبة ويُبقي الأسماء، مع خريطة مواضع إلى الأصل."""
    return HONORIFIC_RX.sub(lambda m: " " * len(m.group(0)), text)


def toks_of(text: str) -> list[str]:
    n, _ = hg.normalize_with_map(text)
    return [t.t for t in hg.tokenize(n)]


def load_blocks(root: Path) -> list[dict]:
    p = root / "blocks.json"
    out = []
    if p.exists():
        for n, b in enumerate(json.loads(p.read_text(encoding="utf-8")), 1):
            if isinstance(b, dict) and isinstance(b.get("text"), str) and b["text"].strip():
                out.append({"id": str(b.get("id") or n), "role": str(b.get("role") or ""), "text": b["text"], "line": n})
        return out
    for name in ("script.md", "script.txt"):
        p = root / name
        if p.exists():
            for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                m = hg.LINE_RX.match(line)
                if m:
                    out.append({"id": m.group(1), "role": m.group(2), "text": m.group(3), "line": n})
                elif name == "script.txt" and line.strip():
                    out.append({"id": str(n), "role": "", "text": line, "line": n})
            return out
    return out


EXEMPT: list[dict] = []  # مواضع أعفاها استثناء الكلام المنقول في آخر جمع للأذكار


def mentions(blocks: list[dict]) -> list[dict]:
    """كل ذكر يستلزم صيغة، سواء كُتبت الصيغة في النص أم لا."""
    g = hg.Guard()
    items = []
    for b in blocks:
        items.append({"file": "blocks", "line": b["line"], "id": b["id"], "role": b["role"],
                      "text": strip_honorifics(b["text"]), "spoken": True})
    found = hg.check_items(items, g)
    by_line = {b["line"]: b for b in blocks}
    EXEMPT.clear()
    for v in hg.LAST_EXEMPT:
        v = dict(v)
        b = by_line.get(v["line"])
        v["block"] = b["id"] if b else ""
        v["file"] = "صوت: " + str(v["block"])
        EXEMPT.append(v)
    out = []
    for v in found:
        b = by_line.get(v["line"])
        if not b:
            continue
        v = dict(v)
        v["block"] = b["id"]
        v["required"] = v.get("required", REQ.get(v["kind"], "")).split(" أو ")[0]
        out.append(v)
    return out


# ---------- الفحص المبكر على نص السيناريو (قبل أي توليد) ----------
def script_violations(blocks: list[dict]) -> list[dict]:
    """كل ذكر سيطلبه حارس النطق عند المونتاج (mentions نفسها) وليست صيغته مكتوبة بعده
    في نص السيناريو نفسه بصيغة يقبلها فاحص النطق نفسه (CHECK نفسها على رموز النص المكتوب).
    ما لا يُكتب في النص لا يُنطق في الصوت، فيُرفض السيناريو هنا لا عند المونتاج."""
    mens = mentions(blocks)
    by_line = {b["line"]: b for b in blocks}
    tok_maps = {}
    for b in blocks:
        n, imap = hg.normalize_with_map(b["text"])
        tok_maps[b["line"]] = (hg.tokenize(n, b["text"], imap), imap)
    starts: dict[int, list[int]] = {}
    resolved = []
    for v in mens:
        b = by_line.get(v["line"])
        if b is None:
            continue
        toks, imap = tok_maps[v["line"]]
        idx = None
        for k, t in enumerate(toks):
            if imap[t.s] <= v["start"] < imap[t.e - 1] + 1 or imap[t.s] == v["start"]:
                idx = k
                break
        if idx is None:
            continue
        resolved.append((v, b, idx))
        starts.setdefault(v["line"], []).append(idx)
    bad = []
    for v, b, idx in resolved:
        toks, _imap = tok_maps[v["line"]]
        words = [t.t for t in toks]
        name_len = max(1, len(toks_of(v["name"])))
        end = idx + name_len
        nxt = next((s for s in sorted(starts[v["line"]]) if s > idx), None)
        if spoken_after(words, end, v["kind"], nxt):
            continue
        bad.append({"block": v["block"], "line": v["line"], "name": v["name"], "kind": v["kind"],
                    "required": v["required"], "sentence": b["text"].strip(),
                    "problem": "الصيغة المطلوبة غير مكتوبة بعد الاسم في نص السيناريو؛ ما لا يُكتب في النص لا يُنطق في الصوت"})
    return bad


def script_log_rows(film: str, bad: list[dict], checked: int) -> list[dict]:
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    rows = []
    for v in bad:
        rows.append({"التاريخ": now, "الفلم": film, "الملف": "نص: " + str(v["block"]), "السطر": v["line"],
                     "الجملة": v["sentence"], "الاسم": v["name"], "النوع": hg.KIND_AR.get(v["kind"], v["kind"]),
                     "الصيغة_المطلوبة": v["required"], "التوقيت": "", "المسموع": "",
                     "القرار": "مرفوض (نص قبل التوليد): " + v["problem"],
                     "الإصلاح": "اكتب «%s» بعد «%s» في السيناريو قبل أي توليد" % (v["required"], v["name"])})
    if not rows:
        rows.append({"التاريخ": now, "الفلم": film, "الملف": "نص", "السطر": "", "الجملة": "", "الاسم": "",
                     "النوع": "", "الصيغة_المطلوبة": "", "القرار": "سليم (نص قبل التوليد)", "الإصلاح": "",
                     "مواضع_مفحوصة": checked})
    return rows


def script_report(bad: list[dict]) -> None:
    for v in bad:
        print("✗ الكتلة %s «%s» (%s): %s — المطلوب كتابة «%s» في السيناريو قبل أي توليد" % (
            v["block"], v["name"], hg.KIND_AR.get(v["kind"], v["kind"]), v["problem"], v["required"]))
        print("    الجملة: %s" % v["sentence"])


def require_script(root: Path) -> None:
    """يرفض ValueError إن وُجد ذكر يستلزم صيغة غير مكتوبة في نص السيناريو.
    يُستدعى قبل أي توليد (من بوابة ما قبل الإنتاج)؛ لا يعود بلا فحص إلا إذا لم يكن في النص ذكر يستلزم صيغة."""
    root = Path(root)
    if not any((root / n).exists() for n in ("blocks.json", "script.md", "script.txt")):
        return
    blocks = load_blocks(root)
    bad = script_violations(blocks)
    hg.append_log(script_log_rows(root.name, bad, len(mentions(blocks))))
    hg.append_log(hg.exempt_log_rows(root.name, EXEMPT, "نص قبل التوليد"))
    if bad:
        f = bad[0]
        raise ValueError("حارس الصيغ على نص السيناريو رفض %d موضعًا قبل أي توليد؛ أولها الكتلة %s «%s»، "
                         "المطلوب كتابة «%s» بعد الاسم في السيناريو" % (len(bad), f["block"], f["name"], f["required"]))


# ---------- الصيغ في التفريغ ----------
def _sim(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, a, b).ratio()


def _like(tok: str, target: str, thr: float = 0.75) -> bool:
    tok = tok.strip(".,،؟!؛:")
    return tok == target or _sim(tok, target) >= thr


def salah_at(w: list[str], k: int) -> bool:
    """صلى الله عليه (وسلم) أو عليه الصلاة والسلام، بتسامح."""
    seg = w[k:k + 6]
    if not seg:
        return False
    # عليه الصلاة والسلام
    for i in range(len(seg) - 2):
        if _like(seg[i], "عليه", 0.8) and _like(seg[i + 1], "الصلاه") and i + 2 < len(seg) and _like(seg[i + 2], "والسلام"):
            return True
    if not (_like(seg[0], "صلى", 0.66) or _like(seg[0], "صلا", 0.66) or seg[0] in ("صلي", "صل", "صلّى")):
        # قد تلتصق: «صلى الله»
        if not (seg[0].startswith("صل") and "الله" in "".join(seg[:2])):
            return False
    rest = seg[1:5]
    has_allah = any(_like(x, "الله", 0.75) or x.endswith("الله") for x in rest)
    has_alayh = any(x.startswith("عليه") or _like(x, "عليه", 0.75) for x in rest)
    return has_allah and has_alayh


def radi_at(w: list[str], k: int) -> bool:
    seg = w[k:k + 5]
    if not seg:
        return False
    if _like(seg[0], "رضوان", 0.8) and any(_like(x, "الله") for x in seg[1:3]):
        return True
    if not (_like(seg[0], "رضي", 0.66) or seg[0] in ("رضى", "رضيا", "رضيَ")):
        return False
    rest = seg[1:4]
    has_allah = any(_like(x, "الله") for x in rest)
    has_an = any(re.match(r"^(و)?عن(ه|هو|ها|هما|هم|هن)?$", x) for x in rest)
    return has_allah and (has_an or len(rest) > 0 and has_allah)


def rahm_at(w: list[str], k: int) -> bool:
    seg = w[k:k + 4]
    if not seg:
        return False
    t = seg[0]
    if re.match(r"^(و|ف)?رحم(ه|هو|ها|هما|هم|هن|ة|ت)?$", t) or _like(t, "رحمه", 0.8) or _like(t, "رحمهو", 0.8):
        if any(_like(x, "الله") or x.startswith("الله") for x in seg[1:3]):
            return True
        if t.endswith("الله"):
            return True
    if t.startswith("رحم") and "الله" in t:
        return True
    if _like(t, "رحمة", 0.8) and any(x.startswith("الله") for x in seg[1:2]) and any(x.startswith("علي") for x in seg[1:3]):
        return True
    return False


def salam_at(w: list[str], k: int) -> bool:
    seg = w[k:k + 3]
    return bool(seg) and any(x.startswith("عليه") or x.startswith("عليهما") or x.startswith("عليهم") for x in seg[:1]) \
        and any(_like(x, "السلام", 0.8) for x in seg[1:3])


CHECK = {"prophet": salah_at, "companion": radi_at, "figure": rahm_at, "other_prophet": salam_at}
LOOKAHEAD = 7


SPEECH_VERB = re.compile(r"^(و|ف)?(قال|قالت|قالوا|يقول|فقال|قلت|قلنا|نادى|صاح)$")


def spoken_after(words: list[str], end_idx: int, kind: str, limit: int | None = None) -> bool:
    """الصيغة تُحسب لهذا الاسم فقط إن جاءت بعده مباشرة أو بعد وصف قصير،
    قبل فعل قول جديد (فقال…) وقبل بداية الذكر التالي؛ وإلا فهي صيغة ذكر آخر."""
    fn = CHECK[kind]
    stop = min(len(words), end_idx + LOOKAHEAD)
    if limit is not None:
        stop = min(stop, limit)
    for k in range(end_idx, stop):
        if fn(words, k):
            return True
        if k > end_idx and SPEECH_VERB.match(words[k].strip('.,،؟!؛:«»"')):
            return False
    return False


# ---------- التفريغ ----------
def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def decode(path: Path):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


_MODEL = None


ASR_INSTALL = "python3 -m pip install --user openai-whisper"


class AsrUnavailable(ValueError):
    """أداة التفريغ غير متاحة في بيئة التشغيل؛ يُرفض الفحص برسالة واضحة ولا يُتجاوز."""


def ensure_asr() -> None:
    """يتحقق من وجود openai-whisper قبل التفريغ، وإلا يرفض بسبب واضح وأمر التثبيت."""
    import importlib.util
    try:
        ok = importlib.util.find_spec("whisper") is not None and importlib.util.find_spec("torch") is not None
    except (ImportError, ValueError):
        ok = False
    if not ok:
        raise AsrUnavailable(
            "أداة التفريغ openai-whisper غير مثبّتة في بيئة تشغيل المصنع (%s)، فلا يمكن التحقق من نطق الصيغ في الصوت. "
            "التثبيت: %s" % (sys.executable, ASR_INSTALL))


def model():
    global _MODEL
    if _MODEL is None:
        ensure_asr()
        import whisper
        name = os.environ.get("HONORIFICS_ASR_MODEL", "small")
        _MODEL = whisper.load_model(name, device="cpu")
    return _MODEL


def _quiet_cut(audio, sr: int, target: float) -> float:
    a = max(0, int((target - 2) * sr))
    b = min(len(audio), int((target + 2) * sr))
    win = int(0.3 * sr)
    best, bv = target, 1e9
    s = a
    while s < b - win:
        v = float(abs(audio[s:s + win]).mean())
        if v < bv:
            bv, best = v, (s + win / 2) / sr
        s += int(0.05 * sr)
    return best


def transcribe(path: Path) -> list[dict]:
    """تفريغ على مقاطع قصيرة مقطوعة عند مواضع السكوت.
    جُرّب على صوت فلم مؤتة كاملًا: faster-whisper (small وmedium) أسقط مقاطع طويلة ومعظم صيغ الصلاة،
    أما openai-whisper small على مقاطع نحو 25 ثانية ففرّغ الفلم كاملًا وأثبت صيغ الصلاة الإحدى عشرة كلها."""
    import whisper
    audio = decode(path)
    sr = 16000
    chunk = float(os.environ.get("HONORIFICS_ASR_CHUNK", "25"))
    dur = len(audio) / sr
    bounds = [0.0]
    while bounds[-1] + chunk < dur - 5:
        bounds.append(_quiet_cut(audio, sr, bounds[-1] + chunk))
    bounds.append(dur)
    m = model()
    words = []
    for s0, s1 in zip(bounds, bounds[1:]):
        r = m.transcribe(audio[int(s0 * sr):int(s1 * sr)], language="ar", fp16=False,
                         word_timestamps=True, condition_on_previous_text=False)
        for seg in r["segments"]:
            for w in seg.get("words", []):
                words.append({"w": w["word"].strip(), "s": round(w["start"] + s0, 2), "e": round(w["end"] + s0, 2)})
    return words


def block_audio(root: Path, bid: str) -> Path | None:
    for ext in (".wav", ".mp3", ".m4a"):
        p = root / "audio" / (bid + ext)
        if p.exists():
            return p
    return None


def final_audio(root: Path) -> Path | None:
    for rel in ("work/audio_final.m4a", "audio_final.m4a", "final.mp4", "audio/narration.mp3"):
        p = root / rel
        if p.exists():
            return p
    for p in sorted(root.glob("*.mp4")):
        return p
    return None


def cached_transcribe(cache: dict, path: Path) -> list[dict]:
    key = str(path)
    digest = sha(path)
    ent = cache.get(key)
    if ent and ent.get("sha") == digest:
        return ent["words"]
    words = transcribe(path)
    cache[key] = {"sha": digest, "words": words}
    return words


def load_transcript(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    words = []
    if isinstance(data, dict):
        data = data.get("segments", data.get("words", []))
    for s in data:
        if "words" in s and s["words"]:
            for w in s["words"]:
                words.append({"w": str(w.get("w", w.get("word", ""))).strip(), "s": w.get("s", w.get("start", 0)),
                              "e": w.get("e", w.get("end", 0))})
        elif "w" in s or "word" in s:
            words.append({"w": str(s.get("w", s.get("word"))).strip(), "s": s.get("s", s.get("start", 0)),
                          "e": s.get("e", s.get("end", 0))})
    return words


# ---------- المطابقة ----------
def norm_words(words: list[dict]) -> tuple[list[str], list[dict]]:
    out_t, out_w = [], []
    for w in words:
        for t in toks_of(w["w"]):
            out_t.append(t)
            out_w.append(w)
    return out_t, out_w


def align(script: list[str], heard: list[str]) -> dict[int, int]:
    """خريطة من موضع كلمة النص إلى موضعها في التفريغ (للكلمات المتطابقة أو المتقاربة)."""
    sm = difflib.SequenceMatcher(None, script, heard, autojunk=False)
    m = {}
    for tag, a1, a2, b1, b2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(a2 - a1):
                m[a1 + k] = b1 + k
        elif tag == "replace":
            n = min(a2 - a1, b2 - b1)
            for k in range(n):
                if _sim(script[a1 + k], heard[b1 + k]) >= 0.6:
                    m[a1 + k] = b1 + k
    return m


def locate(m: dict[int, int], i: int, j: int, heard_len: int) -> tuple[int | None, int | None]:
    """موضع بداية الاسم ونهايته في التفريغ."""
    start = None
    for k in range(i, j):
        if k in m:
            start = m[k] - (k - i)
            break
    end = None
    for k in range(j - 1, i - 1, -1):
        if k in m:
            end = m[k] + 1 + (j - 1 - k)
            break
    if start is None and end is None:
        # أقرب كلمة مطابقة قبل الاسم
        prev = [k for k in m if k < i]
        if prev:
            k = max(prev)
            start = m[k] + 1 + (i - k - 1)
            end = start + (j - i)
    if start is None:
        start = end - (j - i) if end is not None else None
    if end is None:
        end = start + (j - i) if start is not None else None
    if start is not None:
        start = max(0, min(start, heard_len))
    if end is not None:
        end = max(0, min(end, heard_len))
    return start, end


def fmt_time(s) -> str:
    try:
        s = float(s)
    except (TypeError, ValueError):
        return ""
    return "%d:%05.2f" % (int(s // 60), s % 60)


def _locate_mention(blocks, v, spans, m, heard_len):
    line = v["line"]
    b = next((x for x in blocks if x["line"] == line), None)
    if b is None:
        return None, None, None
    text = strip_honorifics(b["text"])
    n, imap = hg.normalize_with_map(text)
    idx = None
    for t in hg.tokenize(n, text, imap):
        if imap[t.s] <= v["start"] < imap[t.e - 1] + 1 or imap[t.s] == v["start"]:
            idx = spans.get((line, t.s))
            break
    if idx is None:
        cands = [spans[(ln, s)] for (ln, s) in spans if ln == line]
        if not cands:
            return b, None, None
        idx = cands[0]
    name_len = max(1, len(toks_of(v["name"])))
    s_i, e_i = locate(m, idx, idx + name_len, heard_len)
    return b, s_i, e_i


def check_stream(blocks: list[dict], mens: list[dict], heard_words: list[dict], offset: float = 0.0) -> tuple[list[dict], list[dict]]:
    """يطابق نص الكتل المتتالية مع تفريغ متصل. يعيد (المخالفات، غير المحسومة)."""
    script, owner = [], []
    spans = {}  # (line, start_char) -> (i, j) في كلمات النص
    for b in blocks:
        text = strip_honorifics(b["text"])
        n, imap = hg.normalize_with_map(text)
        for t in hg.tokenize(n, text, imap):
            spans[(b["line"], t.s)] = len(script)
            script.append(t.t)
            owner.append(b)
    heard, hw = norm_words(heard_words)
    m = align(script, heard)
    bad, unsure = [], []
    located = []
    for v in mens:
        located.append(_locate_mention(blocks, v, spans, m, len(heard)))
    starts = sorted(x[1] for x in located if x[1] is not None)
    for v in mens:
        # موضع الاسم في كلمات النص
        key = None
        line = v["line"]
        b = next((x for x in blocks if x["line"] == line), None)
        if b is None:
            continue
        text = strip_honorifics(b["text"])
        n, imap = hg.normalize_with_map(text)
        idx = None
        base = None
        cnt = 0
        for t in hg.tokenize(n, text, imap):
            if imap[t.s] <= v["start"] < imap[t.e - 1] + 1 or imap[t.s] == v["start"]:
                idx = spans.get((line, t.s))
                break
        if idx is None:
            cands = [spans[(ln, s)] for (ln, s) in spans if ln == line]
            if not cands:
                continue
            idx = cands[0]
        name_len = max(1, len(toks_of(v["name"])))
        s_i, e_i = locate(m, idx, idx + name_len, len(heard))
        rec = {"block": v["block"], "line": line, "name": v["name"], "kind": v["kind"],
               "required": v["required"], "sentence": b["text"].strip()}
        if s_i is None:
            rec["problem"] = "لم يُعثر على الاسم في التفريغ؛ يُستمع إلى الكتلة"
            rec["time"] = ""
            unsure.append(rec)
            continue
        rec["time"] = fmt_time(float(hw[min(s_i, len(hw) - 1)]["s"]) + offset) if hw else ""
        heard_name = " ".join(heard[s_i:e_i])
        window = heard[e_i:e_i + LOOKAHEAD]
        rec["heard"] = " ".join(heard[s_i:e_i + LOOKAHEAD])
        nxt = next((x for x in starts if x > e_i), None)
        if spoken_after(heard, e_i, v["kind"], nxt):
            continue
        # إن كان الاسم نفسه غير مسموع بوضوح والمنطقة مضطربة، لا يُحسم
        if _sim(heard_name, hg.norm(v["name"])) < 0.5 and not any(k in m and idx <= k < idx + name_len for k in m):
            rec["problem"] = "الاسم غير واضح في التفريغ؛ يُستمع إلى الكتلة"
            unsure.append(rec)
            continue
        rec["problem"] = "الصيغة المطلوبة لم تُنطق بعد الاسم"
        bad.append(rec)
    return bad, unsure


def log_rows(film: str, bad: list[dict], unsure: list[dict], checked: int) -> list[dict]:
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    rows = []
    for v in bad:
        rows.append({"التاريخ": now, "الفلم": film, "الملف": "صوت: " + str(v["block"]), "السطر": v["line"],
                     "الجملة": v["sentence"], "الاسم": v["name"], "النوع": hg.KIND_AR.get(v["kind"], v["kind"]),
                     "الصيغة_المطلوبة": v["required"], "التوقيت": v.get("time", ""),
                     "المسموع": v.get("heard", ""),
                     "القرار": "مرفوض (نطق): " + v["problem"],
                     "الإصلاح": "أعد توليد الكتلة %s بنطق «%s» بعد «%s»" % (v["block"], v["required"], v["name"])})
    for v in unsure:
        rows.append({"التاريخ": now, "الفلم": film, "الملف": "صوت: " + str(v["block"]), "السطر": v["line"],
                     "الجملة": v["sentence"], "الاسم": v["name"], "النوع": hg.KIND_AR.get(v["kind"], v["kind"]),
                     "الصيغة_المطلوبة": v["required"], "التوقيت": v.get("time", ""),
                     "المسموع": v.get("heard", ""),
                     "القرار": "غير محسوم (نطق): " + v["problem"],
                     "الإصلاح": "استمع إلى الكتلة %s، فإن لم تُسمع الصيغة فأعد توليد الكتلة" % v["block"]})
    if not rows:
        rows.append({"التاريخ": now, "الفلم": film, "الملف": "صوت", "السطر": "", "الجملة": "", "الاسم": "",
                     "النوع": "", "الصيغة_المطلوبة": "", "القرار": "سليم (نطق)", "الإصلاح": "", "مواضع_مفحوصة": checked})
    return rows


def run(root: Path, transcript: Path | None = None) -> tuple[list[dict], list[dict], int]:
    blocks = load_blocks(root)
    mens = mentions(blocks)
    bad, unsure = [], []
    if transcript is not None:
        b, u = check_stream(blocks, mens, load_transcript(transcript))
        return b, u, len(mens)
    per_block = all(block_audio(root, b["id"]) for b in blocks) and bool(blocks)
    cache_p = root / "work" / "honorifics_asr_cache.json"
    cache = json.loads(cache_p.read_text(encoding="utf-8")) if cache_p.exists() else {}
    if per_block:
        # كل كتلة على حدة: التوقيت داخل الكتلة
        for b in blocks:
            bm = [v for v in mens if v["line"] == b["line"]]
            if not bm:
                continue
            words = cached_transcribe(cache, block_audio(root, b["id"]))
            bb, uu = check_stream([b], bm, words)
            bad += bb
            unsure += uu
    else:
        fa = final_audio(root)
        if fa is None:
            raise FileNotFoundError("لا صوت للكتل audio/<id>.wav ولا صوت نهائي في " + str(root))
        words = cached_transcribe(cache, fa)
        bad, unsure = check_stream(blocks, mens, words)
    cache_p.parent.mkdir(parents=True, exist_ok=True)
    cache_p.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
    return bad, unsure, len(mens)


def report(bad, unsure) -> None:
    for v in bad:
        print("✗ الكتلة %s [%s] «%s» (%s): %s — المطلوب نطق «%s» — المسموع: %s" % (
            v["block"], v.get("time", ""), v["name"], hg.KIND_AR.get(v["kind"], v["kind"]), v["problem"],
            v["required"], v.get("heard", "")))
        print("    الجملة: %s\n    الإصلاح: أعد توليد الكتلة %s" % (v["sentence"], v["block"]))
    for v in unsure:
        print("؟ الكتلة %s [%s] «%s»: %s — المسموع: %s" % (v["block"], v.get("time", ""), v["name"], v["problem"], v.get("heard", "")))
        print("    الإصلاح: استمع إلى الكتلة %s، فإن لم تُسمع الصيغة فأعد توليد الكتلة" % v["block"])


def has_audio(root: Path, blocks: list[dict]) -> bool:
    if blocks and all(block_audio(root, b["id"]) for b in blocks):
        return True
    return final_audio(root) is not None


def require_spoken(root: Path) -> None:
    """يرفض ValueError إن لم تُنطق صيغة، أو بقي موضع غير محسوم، أو غاب الصوت مع وجود ذكر يستلزم صيغة،
    أو غابت أداة التفريغ. لا يعود بلا فحص إلا إذا لم يكن في النص ذكر يستلزم صيغة."""
    root = Path(root)
    if not any((root / n).exists() for n in ("blocks.json", "script.md", "script.txt")):
        return
    blocks = load_blocks(root)
    mens = mentions(blocks)
    if not mens:
        return
    if not has_audio(root, blocks):
        f = mens[0]
        raise ValueError(
            "حارس نطق الصيغ: في النص %d ذكرًا يستلزم صيغة (أولها الكتلة %s «%s»، المطلوب نطق «%s») ولا يوجد صوت "
            "audio/<id>.wav ولا صوت نهائي، فلا يمكن التحقق من النطق. الإصلاح: ولّد صوت الكتل ثم أعد الفحص"
            % (len(mens), f.get("block", ""), f["name"], f.get("required", "")))
    ensure_asr()
    try:
        bad, unsure, n = run(root)
    except ImportError as e:
        raise AsrUnavailable("تعذّر تحميل أداة التفريغ (%s). التثبيت: %s" % (e, ASR_INSTALL))
    hg.append_log(log_rows(root.name, bad, unsure, n))
    hg.append_log(hg.exempt_log_rows(root.name, EXEMPT, "نطق"))
    if bad:
        f = bad[0]
        raise ValueError("حارس نطق الصيغ رفض %d موضعًا؛ أولها الكتلة %s [%s] «%s»، المطلوب نطق «%s»؛ أعد توليد الكتلة"
                         % (len(bad), f["block"], f.get("time", ""), f["name"], f["required"]))
    if unsure:
        f = unsure[0]
        raise ValueError(
            "حارس نطق الصيغ: %d موضعًا غير محسوم لا يُعرف من التفريغ هل نُطقت فيه الصيغة؛ أولها الكتلة %s [%s] «%s» (%s). "
            "الإصلاح: استمع إلى الكتلة %s، فإن لم تُسمع الصيغة فأعد توليد الكتلة"
            % (len(unsure), f["block"], f.get("time", ""), f["name"], f["problem"], f["block"]))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="حارس نطق الصلاة والترضي والترحم")
    ap.add_argument("project")
    ap.add_argument("--film")
    ap.add_argument("--transcript")
    ap.add_argument("--no-log", action="store_true")
    ap.add_argument("--script", action="store_true", help="فحص نص السيناريو قبل أي توليد: الصيغ مكتوبة في مواضعها")
    ap.add_argument("--strict-unsure", action="store_true", help="مهمل: غير المحسوم يمنع دائمًا")
    a = ap.parse_args(argv)
    root = Path(a.project)
    if a.script:
        blocks = load_blocks(root)
        bad = script_violations(blocks)
        if not a.no_log:
            hg.append_log(script_log_rows(a.film or root.name, bad, len(mentions(blocks))))
            hg.append_log(hg.exempt_log_rows(a.film or root.name, EXEMPT, "نص قبل التوليد"))
        for v in EXEMPT:
            print("◦ مُعفى (كلام منقول — %s): الكتلة %s «%s»" % (v["exempt_reason"], v["block"], v["name"]))
        script_report(bad)
        if bad:
            print("⛔ حارس الصيغ على نص السيناريو: %d موضعًا بلا صيغة مكتوبة — يُصلح السيناريو قبل أي توليد" % len(bad))
            return 1
        print("✅ حارس الصيغ على نص السيناريو: سليم (%d ذكرًا، صيغها كلها مكتوبة في مواضعها)" % len(mentions(blocks)))
        return 0
    bad, unsure, n = run(root, Path(a.transcript) if a.transcript else None)
    if not a.no_log:
        hg.append_log(log_rows(a.film or root.name, bad, unsure, n))
        hg.append_log(hg.exempt_log_rows(a.film or root.name, EXEMPT, "نطق"))
    for v in EXEMPT:
        print("◦ مُعفى (كلام منقول — %s): الكتلة %s «%s»" % (v["exempt_reason"], v["block"], v["name"]))
    report(bad, unsure)
    if bad or (a.strict_unsure and unsure):
        print("⛔ حارس نطق الصيغ: %d موضعًا لم تُنطق فيه الصيغة، و%d غير محسوم، من %d ذكرًا" % (len(bad), len(unsure), n))
        return 1
    print("✅ حارس نطق الصيغ: سليم (%d ذكرًا، %d غير محسوم)" % (n, len(unsure)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
