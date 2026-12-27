#!/usr/bin/env python3
"""حارس اللغة المنطوقة: يصغي إلى الفيديو أو الصوت النهائي نفسه ويمسك أي كلام غير عربي.

السبب (المالك 2026-12-27): سُمع توجيه أداء إنجليزي في ريل سابق. كان الإصغاء يقارن الكتل بنصها قبل القص،
ولا يصغي أحد إلى الملف الذي يُنشر. هنا أذنان مستقلتان على الملف النهائي:
  ١) faster-whisper: لغة كل نافذة من ثانيتين ونصف. وتفريغه يُسقط الإنجليزي ساكتاً، فلا يُعتمد عليه وحده.
  ٢) جيميناي (إن وُجدت المفاتيح): تفريغ حرفي يُبقي غير العربي بحروفه.
ومعهما اختبار ذاتي: جملة إنجليزية تُدس في نسخة من الملف الأول، فإن لم تُمسك فالفحص نفسه باطل.

الاستعمال: python3 tools/spoken_language_guard.py OUT.json FILE... [--keys keys.json]
الخروج: 0 سليم، 1 كلام غير عربي، 2 فحص ناقص أو اختبار ذاتي ساقط. ولا يُطبع التفريغ (المستودع عام).
"""
import argparse
import base64
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

RATE = 16000
WINDOW, HOP = 2.5, 1.25          # أربع ثوانٍ فوّتت «AUDIO PROFILE…» في ثانيتين ونصف من ريل الضيف (2026-12-27)
FOREIGN_PROB = {"en": 0.6}         # التوجيه إنجليزي، والتسريبات المقيسة بين 0.83 و0.96
OTHER_PROB = 0.9                   # لغة أخرى: وقفة بين جملتين عربيتين قُرئت يابانية بـ0.64 (سهم حذيفة 2026-12-27)
LATIN = re.compile(r"[A-Za-z]{3,}")
CONTROL = "Read this line quickly, with a warm and energetic voice"
GEMINI = "gemini-3.5-flash"
ROUNDS, ROUND_WAIT = 4, 40
EAR_SECONDS = 240                 # سقف محاولات جيميناي للملف: مهل متتالية أطالت شوطاً فوق ٢٥ دقيقة (2026-12-27)
PROMPT = """فرّغ كل كلام بشري في هذا الصوت حرفياً من أوله إلى آخره. اكتب العربي بالعربية، وأي كلمة إنجليزية أو أجنبية بحروفها اللاتينية كما نُطقت، ولا تترجم شيئاً ولا تحذفه، ولو كانت كلمة واحدة أو همساً خافتاً تحت غيره.
أجب بـJSON وحده: {"text":"<التفريغ>","foreign":[{"at":<الثانية>,"words":"<الكلام غير العربي>"}]}"""


def foreign_windows(probs):
    """probs: [(بداية النافذة، اللغة، الاحتمال)] ⇒ النوافذ التي غلب عليها كلام غير عربي."""
    return [{"at": t, "lang": lang, "p": round(p, 2)} for t, lang, p in probs 
            if lang != "ar" and p >= FOREIGN_PROB.get(lang, OTHER_PROB)]


def latin_segments(segments):
    """segments: [(البداية، النص)] ⇒ ما كُتب فيه لفظ لاتيني."""
    return [{"at": round(t, 1), "words": text.strip()} for t, text in segments if LATIN.search(text)]


def samples(path):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def whisper_ear(model, audio):
    probs = []
    step, size = int(HOP * RATE), int(WINDOW * RATE)
    for i in range(0, max(1, len(audio) - size // 2), step):
        lang, p, _ = model.detect_language(audio[i:i + size])
        probs.append((i / RATE, lang, p))
    segs, _ = model.transcribe(audio, multilingual=True, language=None, beam_size=5, vad_filter=False,
                               condition_on_previous_text=False)
    segs = [(s.start, s.text) for s in segs]
    return {"windows": foreign_windows(probs), "latin": latin_segments(segs),
            "transcript": [[round(t, 1), x.strip()] for t, x in segs]}


def gemini_ear(path, keys):
    with tempfile.TemporaryDirectory() as d:
        mp3 = Path(d, "a.mp3")
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-b:a", "96k", str(mp3)], check=True)
        audio = base64.b64encode(mp3.read_bytes()).decode()
    body = json.dumps({"contents": [{"parts": [{"text": PROMPT}, {"inlineData": {"mimeType": "audio/mp3", "data": audio}}]}],
                       "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}).encode()
    why = "لا مفاتيح"
    until = time.time() + EAR_SECONDS
    for n, key in enumerate(keys * ROUNDS):
        if time.time() > until:
            break
        if n and n % len(keys) == 0:            # مرّت المفاتيح كلها: زحام عابر أو حد الدقيقة
            time.sleep(ROUND_WAIT)
        req = urllib.request.Request(
            "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % GEMINI, body,
            {"content-type": "application/json", "x-goog-api-key": key})
        try:
            reply = json.load(urllib.request.urlopen(req, timeout=60))
            got = json.loads("".join(p.get("text", "") for p in reply["candidates"][0]["content"]["parts"]))
            foreign = list(got.get("foreign") or [])
            if not foreign and LATIN.search(got["text"]):
                foreign = [{"at": None, "words": " ".join(LATIN.findall(got["text"]))}]
            return {"foreign": foreign, "transcript": got["text"]}
        except urllib.error.HTTPError as e:
            why = "HTTP %d" % e.code
        except (OSError, KeyError, IndexError, TypeError, ValueError) as e:
            why = type(e).__name__
        time.sleep(1)
    return {"error": why}


def spiked(path, folder):
    """نسخة صوت من الملف دُسّت في ثانيتها العاشرة (أو في وسطه إن قصر) جملة إنجليزية."""
    at = min(10, len(samples(path)) / RATE / 2)
    say, out = Path(folder, "say.wav"), Path(folder, "control.wav")
    subprocess.run(["espeak-ng", "-v", "en-us", "-s", "150", "-w", str(say), CONTROL], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(path), "-i", str(say), "-filter_complex",
                    "[0:a]aresample=24000,aformat=channel_layouts=mono,asplit[p][q];[p]atrim=0:%.2f[a];"
                    "[q]atrim=%.2f:%.2f,asetpts=PTS-STARTPTS[c];[1:a]aresample=24000,aformat=channel_layouts=mono[b];"
                    "[a][b][c]concat=n=3:v=0:a=1" % (at, at, at + 10), str(out)], check=True)
    return out


def found(result):
    w, g = result["whisper"], result["gemini"]
    return w["windows"] + w["latin"] + (g.get("foreign") or [])


def unheard(assets, reports):
    """assets: ملفات الإصدار {الاسم: بصمته} · reports: تقارير هذا الحارس ⇒ الفيديوهات التي لم يجتز صوتها الفحص بنسختها الحالية."""
    passed = {r["sha256"] for rep in reports for r in rep["files"].values() if r.get("ok")}
    return sorted(n for n, digest in assets.items() if n.endswith(".mp4") and digest.removeprefix("sha256:") not in passed)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--keys")
    ap.add_argument("--one-ear", action="store_true")
    ap.add_argument("--model", default="large-v3-turbo")
    a = ap.parse_args()
    from faster_whisper import WhisperModel
    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    keys = []
    if a.keys:
        raw = json.loads(Path(a.keys).read_text())
        raw = raw.get("keys", list(raw.values())) if isinstance(raw, dict) else raw
        keys = [k.strip() for k in raw if isinstance(k, str)]

    def listen(path):
        return {"whisper": whisper_ear(model, samples(path)), "gemini": {} if a.one_ear else gemini_ear(path, keys)}

    report = {"files": {}}
    with tempfile.TemporaryDirectory() as d:
        control = listen(spiked(a.files[0], d))
    w = control["whisper"]
    report["control"] = {"whisper": bool(w["windows"] or w["latin"]), "gemini": bool(control["gemini"].get("foreign")),
                         "detail": control}
    print("الاختبار الذاتي: المحلي %s · جيميناي %s" % tuple(
        "أمسك الجملة المدسوسة" if report["control"][k] else "لم يمسكها" for k in ("whisper", "gemini")), flush=True)
    bad = lacking = 0
    for f in a.files:
        r = report["files"][Path(f).name] = listen(f)
        hits = found(r)
        r["sha256"] = hashlib.sha256(Path(f).read_bytes()).hexdigest()
        # لا اجتياز بأذن واحدة: كل منهما فوّتت تسريباً أمسكته الأخرى. --one-ear للكتل، فلها إصغاء جيميناي في listen.js
        r["ok"] = not hits and report["control"]["whisper"] and (a.one_ear or "error" not in r["gemini"])
        lacking += not hits and not r["ok"]
        bad += bool(hits)
        print("%s %s: %s%s" % ("⛔" if hits else "✅", Path(f).name,
                               "كلام غير عربي عند %s" % sorted({h["at"] for h in hits if h.get("at") is not None}) if hits
                               else "لا كلام غير عربي",
                               "" if "error" not in r["gemini"] else " (جيميناي لم يصغِ: %s)" % r["gemini"]["error"]), flush=True)
    Path(a.out).write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    if lacking and report["control"]["whisper"]:
        print("⛔ لم تصغِ الأذن الثانية إلى %d ملف: يُعاد الشوط" % lacking)
    if not report["control"]["whisper"]:
        print("⛔ الاختبار الذاتي سقط: لا يُعتد بهذا الفحص")
        return 2
    return 1 if bad else 2 if lacking else 0


if __name__ == "__main__":
    sys.exit(main())
