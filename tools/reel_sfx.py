# -*- coding: utf-8 -*-
"""مؤثرات الريلز على فعلها وكلمتها، لا على بداية الصورة. أمر المالك 2026-12-24:
«كل المؤثرات يجب أن يضبط في موضعه المناسب مثل الصرخات… مؤثر في غير مكانه المناسب، فأصلح ذلك من المصنع».

ما كان: الورقة تُكتب من وصف الصورة قبل أن يخرج المقطع، والمؤثر يبدأ مع أول الصورة ويعود كلما عادت مهما كان الكلام.
فسُمع صراخ رجال فوق سفن ساكنة، ورعد قريب فوق «انشقّ السحاب وخرجوا يمشون في الشمس»، ومعه ملفات فيها غير اسمها.

ما صار، والورقة sfx.json بـ"v": 2 وتُختم بعد معاينة المقاطع:
  {"v": 2, "images": {"d02g": [فرش وضربات]}}
  فرش   : {"sound", "loop": true, "db"}                       جوّ المكان ما دامت الصورة ظاهرة
  ضربة  : {"sound", "db", "dur"} ومعها واحد من:
     "word": "فَسَقَطَ"                                        تقع على نطق الكلمة، ولا تُسمع إلا والصورة ظاهرة عندها
     "see": 1.4, "what": "يرفع يده عن الرمل"                    الثانية التي يُرى فيها الفعل داخل المقطع نفسه، وما رُئي فيها
  واختياري: "k" رقم الملف البديل، و"blocks": [كتل] يحصر الضربة فيها.
الحراس: صوتٌ مجهول أو ملفٌّ ممنوع، وضربة بلا كلمة ولا ثانية، والصراخ والصهيل والرعد وأصوات الحيوان بلا ما يدلّ عليها في الجملة
المنطوقة (sfx_sounds.SPEECH_STEMS)، وضربة لا تُسمع في أي ظهور. يستدعيه tools/mkreel_short.py قبل المزج فيوقف التجميع.

    python3 tools/reel_sfx.py ops/research/<slug> [مجلد العمل]     # بلا مجلد: فحص الورقة وحدها؛ ومعه يطبع موضع كل ضربة
"""
from __future__ import annotations

import functools
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sfx_sounds  # noqa: E402

SFX = HERE.parent / "assets" / "sfx"
SR = 48000
# مكتبة Soundza أولاً (أمر المالك 2027-01-01). ملفاتها في المستودع الخاص وحده: رخصتها تمنع نشرها ملفات منفردة.
SOUNDZA = [Path(p) for p in (os.environ.get("SOUNDZA_DIR", ""), HERE.parent.parent / "yarmouk-media/sfx/soundza", Path.home() / "yarmouk-media/sfx/soundza") if p]


@functools.lru_cache(maxsize=1)
def soundza():
    """(المجلد، {ملف: سطره})، وفارغ إن لم تُجلب بعد بـtools/soundza_fetch.py."""
    for d in SOUNDZA:
        if (d / "index.json").exists():
            return d, json.loads((d / "index.json").read_text(encoding="utf-8"))["files"]
    return None, {}


def library_note():
    d, t = soundza()
    return f"✅ المؤثرات: Soundza أولاً، {len(t)} ملفاً، ثم مكتبة المصنع" if t else \
        "⚠️ المؤثرات: مكتبة المصنع وحدها؛ Soundza لم تُجلب (tools/soundza_fetch.py، والمجلد sfx/soundza في مستودع الوسائط الخاص)"


@functools.lru_cache(maxsize=1)
def _heard():
    p = SFX / "heard.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def files(sound):
    """ملفات الصوت المقبولة، أوضحها مسموعاً أولاً."""
    ok = [f for f, e in sfx_sounds.table(str(SFX)).items() if e.get("sound") == sound and not e.get("ban")]
    first = sorted(f for f, e in soundza()[1].items() if e["sound"] == sound and not e.get("ban"))
    return first + sorted(ok, key=lambda f: (-_heard().get(f, {}).get("expected", 0), f))


def sheet_errors(sheet, blocks, reels):
    """فحص المعنى قبل أي مزج، بلا صوت ولا مقاطع."""
    if sheet.get("v") != 2:
        return ["ورقة المؤثرات قديمة: كل ضربة تلزمها كلمة (word) أو ثانية رُئي فيها الفعل في المقطع (see وwhat)، و\"v\": 2"]
    where = {}
    for r in reels:
        for b in r["blocks"]:
            for im in blocks[b]["imgs"]:
                where.setdefault(im, []).append(b)
    errs = [f"{im}: صورة بلا مؤثرات في الورقة" for im in where if not sheet["images"].get(im)]
    for im, cues in sheet["images"].items():
        for c in cues:
            tag = f"{im} «{c.get('sound')}»"
            if c.get("sound") not in sfx_sounds.SOUNDS:
                errs.append(f"{tag}: صوت خارج القاموس"); continue
            if len(files(c["sound"])) <= c.get("k", 0):
                errs.append(f"{tag}: لا ملف مقبولاً برقم {c.get('k', 0)}")
            texts = [blocks[b]["text"] for b in where.get(im, []) if b in c.get("blocks", [b])]
            if not any(reason(c, t) is None for t in texts):
                errs.append(f"{tag}: {reason(c, ' '.join(texts)) or 'الكتل المسماة ليست لهذه الصورة'}")
            if c.get("loop"):
                continue
            if c.get("word"):
                if not any(word_index(t, c["word"]) is not None for t in texts):
                    errs.append(f"{tag}: الكلمة «{c['word']}» ليست في كلام هذه الصورة")
            elif not isinstance(c.get("see"), (int, float)) or len(c.get("what", "").strip()) < 8:
                errs.append(f"{tag}: ضربة بلا موضع: اكتب word، أو see وwhat مما رأيته في المقطع")
    return errs


def reason(c, text):
    """ما يسوّغ الصوت: كلام الجملة، ومعه ما رُئي في المقطع إلا للصراخ فلا يسوّغه إلا الكلام."""
    return sfx_sounds.speech_error(c["sound"], text + ("" if c["sound"] == "صياح_رجال" or c.get("loop") else " " + c.get("what", "")))


def _words(t):
    return [w for w in (sfx_sounds.plain(x).strip("،.:!؟«»…") for x in t.split()) if w]


def word_index(text, word):
    ws, w = _words(text), _words(word)
    return next((i for i in range(len(ws) - len(w) + 1) if ws[i:i + len(w)] == w), None)


def word_time(text, word, a):
    """ثانية نطق الكلمة داخل صوت كتلتها: نصيبها من الحروف على زمن الكلام المسموع وحده، فلا تزيحها السكتات."""
    ws, i = _words(text), word_index(text, word)
    n = SR // 100
    env = np.sqrt(np.mean(a[:len(a) // n * n].reshape(-1, n) ** 2, axis=1))
    on = np.nonzero(env > 0.06 * env.max())[0]
    share = sum(len(w) for w in ws[:i]) / max(1, sum(len(w) for w in ws))
    return float(on[min(len(on) - 1, int(share * len(on)))]) / 100


@functools.lru_cache(maxsize=256)
def onset(name):
    """أول لحظة يعلو فيها الملف إلى ثُمن ذروته، كي تقع الضربة على ثانيتها لا بعد صمت أوله."""
    e = np.convolve(np.abs(load(name)), np.ones(SR // 50) / (SR // 50), "same")
    return max(0.0, float(np.argmax(e > e.max() * 0.125)) / SR - 0.02)


@functools.lru_cache(maxsize=256)
def load(name):
    import subprocess
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str((soundza()[0] if name in soundza()[1] else SFX) / name), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def place(tl, voice, reel, blocks, sheet, shots):
    """مواضع كل المؤثرات بالثواني. shots: لكل ظهور (بداية المقطع المستعملة، معامل الإبطاء) أو None لصورة ثابتة."""
    talk = [(b, t, a) for b, (t, a) in zip(reel["blocks"], voice)]
    events, played, errs = [], set(), []
    for (im, s, e), shot in zip(tl["spans"], shots):
        here = [x for k, x in enumerate(talk) if im in blocks[x[0]]["imgs"] and x[1] < e - 0.05
                and (talk[k + 1][1] if k + 1 < len(talk) else tl["total"]) > s + 0.05]
        for n, c in enumerate(sheet["images"].get(im, [])):
            mine = [x for x in here if x[0] in c.get("blocks", [x[0]])]
            fits = [x for x in mine if reason(c, blocks[x[0]]["text"]) is None]
            if not fits:
                continue                                  # الكلام في هذا الظهور لا يدلّ عليه: يسكت هنا
            if c.get("loop"):
                events.append(dict(c, image=im, t=s, end=e, file=files(c["sound"])[c.get("k", 0)])); played.add((im, n)); continue
            if c.get("word"):
                ts = [t + word_time(blocks[b]["text"], c["word"], a) for b, t, a in fits if word_index(blocks[b]["text"], c["word"]) is not None]
            else:
                ts = [] if shot is None else [s + (c["see"] - shot[0]) * shot[1]]
                ts = [t for t in ts if any(t < x[1] + len(x[2]) / SR + 0.6 for x in fits)]
            ts = [t for t in ts if s - 0.02 <= t < e - 0.15]
            for t in ts:
                f = files(c["sound"])[c.get("k", 0)]
                lead = sfx_sounds.LEAD.get(c["sound"], 0)
                events.append(dict(c, image=im, t=max(s, t - lead), end=min(e + 0.25, t - lead + c.get("dur", 1.6)), file=f, skip=max(0.0, onset(f))))
                played.add((im, n))
    for im in {x[0] for x in tl["spans"]}:
        errs += [f"{im} «{c['sound']}»: لا يُسمع في أي ظهور للصورة (الكلمة تُنطق والصورة غائبة، أو الثانية خارج الجزء المستعمل)"
                 for n, c in enumerate(sheet["images"].get(im, [])) if (im, n) not in played]
    return sorted(events, key=lambda x: x["t"]), errs


def track(events, total):
    fx = np.zeros(int(total * SR), np.float32)
    for c in events:
        a, m = load(c["file"])[int(c.get("skip", 0) * SR):], int((c["end"] - c["t"]) * SR)
        if c.get("loop"):
            a = np.tile(a, m // max(1, len(a)) + 1)
        i = int(c["t"] * SR)
        a = a[:min(m, len(fx) - i)]
        if not len(a):
            continue
        env = np.ones(len(a), np.float32)
        up, down = (min(len(a) // 3, int(x * SR)) for x in ((0.2, 0.2) if c.get("loop") else (0.01, 0.25)))
        env[:up], env[len(a) - down:] = np.linspace(0, 1, up), np.linspace(1, 0, down)
        fx[i:i + len(a)] += a * env * (0.12 * 10 ** (c["db"] / 20) / (np.sqrt(np.mean(a ** 2)) + 1e-6))
    return fx


def main(argv):
    proj = Path(argv[0])
    load_ = lambda n: json.loads((proj / n).read_text(encoding="utf-8"))  # noqa: E731
    blocks, reels, sheet = {b["id"]: b for b in load_("blocks.json")}, load_("reels.json"), load_("sfx.json")
    errs = sheet_errors(sheet, blocks, reels)
    if not errs and len(argv) > 1:
        import mkreel_short as m
        starts = load_("clip_starts.json") if (proj / "clip_starts.json").exists() else {}
        for r in reels:
            tl, voice = m.timeline(r, blocks, Path(argv[1]))
            ev, bad = place(tl, voice, r, blocks, sheet, m.shots(tl, Path(argv[1]), starts))
            errs += bad
            for x in ev:
                if not x.get("loop"):
                    print(f"{r['id']} {x['t']:6.2f} {x['image']} {x['sound']} ← {x.get('word') or x['what']}")
    for x in errs:
        print("⛔", x)
    if not errs:
        print("✅ المؤثرات: كل ضربة على كلمتها أو على فعل رُئي في مقطعها")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
