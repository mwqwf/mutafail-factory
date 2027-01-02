# -*- coding: utf-8 -*-
"""مجمّع الريلز القصيرة المستقلة 1080×1920 بنسختين: يوتيوب بشعار قناة الحكايات، وفيسبوك بشعار الصفحة.

الاستعمال: python3 tools/mkreel_short.py PROJECT WORK [r01 r02 …]
PROJECT فيه blocks.json (id وtext وdhikr وimgs وcaption) وreels.json وsfx.json.
WORK فيه images/<id>.jpg، وaudio/<كتلة>.wav، واختيارياً clips/<id>.mp4 (المقطع يغلب الصورة). وclip_starts.json في المشروع: ثانية بدء المقطع إن كان أوله لا يصلح.
المخرج: WORK/out/youtube/<ريل>.mp4 وWORK/out/facebook/<ريل>.mp4 وWORK/out/<ريل>.timeline.json

الذكر يُكتب كله مشكولاً من أول نطقه ويُضاء السطر المنطوق، فيُحفظ ويُصوَّر. وسائر الكلام بلا تشكيل.
"""
from __future__ import annotations

import json
import re
import subprocess as sp
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

import brand_font  # noqa: E402
import caption_split  # noqa: E402
import facebook_logo  # noqa: E402
import reel_rules_gate  # noqa: E402
import reel_sfx  # noqa: E402
import voice_first  # noqa: E402
import kb3d  # noqa: E402

ROOT = HERE.parent
W, H, FPS, SR = 1080, 1920, 25, 48000
LONG_STILL = 5.5                            # فوقها تُقسم الصورة الثابتة لقطتين
MINUTE = 61.0                                # أدنى مدة للريل القصصي
GAP, TAIL = 0.14, 0.55                      # سكتة بين الكتل، وذيل قصير بلا بطاقة ختام
LOGO = (60, 150, 128)                       # أعلى اليسار، خارج أزرار المنصّتين
TEXT_Y, TEXT_W = 1330, 900                  # فوق وصف المنصّة وأزرارها
SFX = ROOT / "assets" / "sfx"
KUFI = str(ROOT / "assets" / "fonts" / "NotoKufiArabic[wght].ttf")
AMIRI = str(ROOT / "assets" / "Amiri-Bold.ttf")
HIKAYAT = ROOT / "ops/branding/2026-11-27-v2/hikayat/hikayat_youtube_icon_800x800.png"
HARAKAT = re.compile(r"[\u064b-\u065f\u0670\u0640]")
# كلمات يلتبس معناها بلا فتحتها («دَين» و«دِين»، «مَلَك» و«مَلِك»)؛ \ue000 موضع الفتحة الباقية
AMBIGUOUS = {"دَيْن": "د\ue000ين", "مَلَك": "م\ue000ل\ue000ك"}
# شدّة يتغير المعنى بحذفها: «أذّن» و«أذِن»، و«حدّث» و«حدث»، و«صلِّ» و«صل»؛ \ue001 موضع الشدّة الباقية
SHADDA = re.compile(r"(?<=ذ)[\u064e\u0650]?\u0651[\u064e\u0650]?(?=ن)|(?<=حَد)[\u064e]?\u0651[\u064e]?(?=ثَ)|(?<=صَل)[\u064e\u0650]?\u0651[\u064e\u0650]?(?= )")
SALAH = "صلى الله عليه وسلم"
MOVES = ["dolly_in", "crane_up", "truck_r", "dolly_out", "truck_l", "push_tilt"]


def run(*a):
    r = sp.run([str(x) for x in a], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("⛔ " + " ".join(map(str, a))[:300] + "\n" + r.stderr[-1500:])
    return r


def read_audio(p) -> np.ndarray:
    r = sp.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def trim(a: np.ndarray, floor=0.012) -> np.ndarray:
    n = SR // 100
    env = np.sqrt(np.mean(a[:len(a) // n * n].reshape(-1, n) ** 2, axis=1))
    on = np.nonzero(env > floor)[0]
    return a[max(0, on[0] - 3) * n:(on[-1] + 8) * n] if len(on) else a


def level(a: np.ndarray, ref=0.13) -> np.ndarray:
    """يوحّد علو الكتل: المولّد يفرّق بينها حتى 7 ديسيبل فيخفت الراوي فجأة. السقف ±6 ديسيبل."""
    on = a[np.abs(a) > 0.01]
    return a * float(np.clip(ref / np.sqrt(np.mean(on ** 2)), 0.5, 2.0)) if len(on) else a


def bare(t: str) -> str:
    """بلا تشكيل ولا علامة وقف في آخر السطر؛ يبقى تنوين الفتح لأن حذفه يغيّر القراءة («ثلثًا»)."""
    t = t.replace("ةً", "ة")
    for full, short in AMBIGUOUS.items():
        t = t.replace(full, short)
    t = SHADDA.sub("\ue001", t)
    t = re.sub(r"[\u064c-\u065f\u0670\u0640]", "", t).replace("\ue000", "\u064e").replace("\ue001", "\u0651").replace(" " + SALAH, "\u00a0ﷺ").strip()
    return t.rstrip("،.: ")


def spread(parts, a, t, lo, hi):
    """بدايات القطع داخل سطرها: نصيب كل قطعة من حروفه على زمن الكلام المسموع وحده، فلا تسبق الكتابة السكتة."""
    if len(parts) == 1:
        return [lo]
    n = SR // 100
    x = a[max(0, int((lo - t) * SR)):int((hi - t) * SR)]
    e = np.sqrt(np.mean(x[:len(x) // n * n].reshape(-1, n) ** 2, axis=1))
    on = np.nonzero(e > 0.06 * e.max())[0]
    w = np.cumsum([len(re.sub(r"\W", "", p)) + 1 for p in parts])
    return [lo] + [lo + float(on[min(len(on) - 1, int(k / w[-1] * len(on)))]) / 100 for k in w[:-1]]


def timeline(reel, blocks, work):
    """مواضع الكتل والصور وأسطر الكتابة بالثواني."""
    t, voice, caps, spans = 0.0, [], [], []
    for bid in reel["blocks"]:
        b = blocks[bid]
        a = level(trim(read_audio(work / "audio" / (bid + ".wav"))))
        d, rest = len(a) / SR, GAP + b.get("breath", 0)     # breath: وقفة مقصودة بعد الذروة، تبقى فيها الصورة والمؤثر بلا كلام
        voice.append((t, a))
        weights = np.array([len(re.sub(r"\W", "", HARAKAT.sub("", c))) + 1 for c in b["caption"]], float)
        cuts = t + d * np.concatenate([[0], np.cumsum(weights) / weights.sum()])
        if b.get("cap_at"):                                 # بدايات مقيسة من الصوت نفسه (cut_voice.py)، كسوراً من زمن الكلام
            cuts = t + d * np.array([0.0, *b["cap_at"][1:], 1.0])
        for i, c in enumerate(b["caption"]):
            end = cuts[i + 1] if i + 1 < len(b["caption"]) else t + d + GAP
            parts = [None] if b["dhikr"] else caption_split.split(bare(c))      # ثلاث كلمات كحد أقصى (أمر المالك 2027-01-01)
            at = [float(cuts[i])] if b["dhikr"] else spread(parts, a, t, float(cuts[i]), float(cuts[i + 1]))
            for p, s, e in zip(parts, at, at[1:] + [float(end)]):
                caps.append(dict(start=round(s, 3), end=round(e, 3), i=i, dhikr=b["dhikr"], accent=b.get("accent", []),
                                 text=c, lines=b["caption"] if b["dhikr"] else [p]))
        edges = [t + (d + rest) * i / len(b["imgs"]) for i in range(len(b["imgs"]) + 1)]
        if reel.get("story"):                               # القطع مع بداية العبارة لا في وسطها
            for i in range(1, len(edges) - 1):
                near = min(cuts[1:-1], key=lambda c: abs(c - edges[i]), default=edges[i])
                if abs(near - edges[i]) <= 1.0 and near - edges[i - 1] > 0.8 and edges[i + 1] - near > 0.8:
                    edges[i] = float(near)
        for i, im in enumerate(b["imgs"]):
            s, e = edges[i], edges[i + 1]
            if spans and spans[-1][0] == im:
                spans[-1][2] = e
            else:
                spans.append([im, s, e])
        t += d + rest
    total = t - rest + TAIL
    if reel.get("story") and total <= MINUTE:
        raise SystemExit(f"⛔ {reel['id']}: مدته {total:.1f} ث. الريل القصصي يتجاوز الدقيقة (أرقام صفحة المالك 2026-12-25): أطِل الوقفات بعد الذروة بحقل breath، لا بالحشو")
    spans[-1][2] = caps[-1]["end"] = total
    return dict(id=reel["id"], total=round(total, 3), spans=[[i, round(s, 3), round(e, 3)] for i, s, e in spans], caps=caps), voice


def prophet_errors(reel, tl, figures):
    """«النبي ﷺ» مكتوباً فوق رجل ظاهر يوهم أن الظاهر هو. فلا يجتمعان على الشاشة إلا لمحة القطع."""
    if figures is None:
        return [f"{reel['id']}: figures.json غائب: اكتب فيه كل صورة يظهر فيها إنسان أو يده"] if reel.get("story") else []
    out = []
    for c in tl["caps"]:
        if "ﷺ" in "".join(c["lines"]):
            for im, s, e in tl["spans"]:
                both = min(e, c["end"]) - max(s, c["start"])
                if im in figures and both > 0.12:
                    out.append(f"{reel['id']}: «{c['lines'][0]}» فوق إنسان ظاهر في {im} مدة {both:.1f} ث: ضع معها صورة بلا إنسان")
    return out


def font(path, size, weight=None):
    f = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
    if weight:
        f.set_variation_by_axes([weight])
    return f


def wrap(d, text, f, width):
    """أقل عدد أسطر يسع النص، بأسطر متقاربة الطول لا كلمة وحيدة في آخرها."""
    words = [w for w in re.split(r"[ \n]+", text.strip()) if w]
    size = lambda ws: d.textlength(" ".join(ws), font=f, direction="rtl", language="ar")  # noqa: E731
    for n in range(1, len(words) + 1):
        best = min(([words[i:j] for i, j in zip((0, *c), (*c, len(words)))] for c in combinations(range(1, len(words)), n - 1)),
                   key=lambda rows: max(map(size, rows)))
        if max(map(size, best)) <= width or n == len(words):
            return [" ".join(r) for r in best]


def accent(d, rows, words, f, top, lh):
    """يعيد رسم الكلمات المفتاحية بالذهبي فوق موضعها نفسه في السطر."""
    key = lambda t: re.sub(r"[^\w\u064b-\u0652]", "", bare(t))  # noqa: E731
    words = {key(w) for w in words}
    wide = lambda t: d.textlength(t, font=f, direction="rtl", language="ar")  # noqa: E731
    for k, r in enumerate(rows):
        parts = r.split(" ")
        for i, w in enumerate(parts):
            if key(w) in words:
                x = W / 2 + wide(r) / 2 - (wide(" ".join(parts[:i]) + " ") if i else 0)
                d.text((x, top + lh * (k + 0.5)), w, font=f, fill=(255, 205, 60, 255), stroke_width=5, stroke_fill=(0, 0, 0, 255),
                       anchor="rm", direction="rtl", language="ar")


def caption_png(cap, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    kw = dict(anchor="mm", direction="rtl", language="ar")
    if cap["dhikr"]:
        size = 80
        while True:
            f = brand_font.font("long", size)
            rows = [(r, i == cap["i"]) for i, l in enumerate(cap["lines"]) for r in wrap(d, l, f, TEXT_W - 90)]
            if len(rows) * size * 1.55 <= 660 or size <= 58:
                break
            size -= 4
        lh = size * 1.55
        h = lh * len(rows) + 60
        top = min(TEXT_Y - h / 2, 1520 - h)
        d.rounded_rectangle([(W - TEXT_W) / 2, top, (W + TEXT_W) / 2, top + h], 34, fill=(9, 22, 38, 205), outline=(214, 176, 96, 230), width=3)
        for k, (r, on) in enumerate(rows):
            d.text((W / 2, top + 30 + lh * (k + 0.5)), r, font=f, fill=(255, 214, 110, 255) if on else (244, 240, 228, 255), **kw)
    else:
        f = brand_font.font("caption", 100)
        rows = wrap(d, cap["lines"][0], f, TEXT_W)
        lh, top = 140, TEXT_Y - 140 * len(rows) / 2
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for layer, st in ((ImageDraw.Draw(sh), 14), (d, 5)):
            for k, r in enumerate(rows):
                y = top + lh * (k + 0.5)
                layer.text((W / 2, y), r, font=f, fill=(255, 255, 255, 255), stroke_width=st, stroke_fill=(0, 0, 0, 255), **kw)
        accent(d, rows, cap.get("accent", []), f, top, lh)
        im = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)), im)
    im.save(path)


def lift(work, im):
    """معامل غاما يرفع المشهد المعتم إلى حد يُقرأ على الهاتف في الضوء، بسقف لا يغسل الليل."""
    mean = float(np.asarray(Image.open(work / "images" / (im + ".jpg")).convert("L").resize((90, 160))).mean())
    return min(1.35, max(1.0, 1 + (46 - mean) / 60))


def still(work, im, n, k, out, close):
    """صورة ثابتة بحركة عمق؛ close قصّة أقرب لنصفها الثاني."""
    src = Image.open(work / "images" / (im + ".jpg")).convert("RGB")
    if close:
        w, h = src.size
        src = src.crop((round(w * .12), round(h * .08), round(w * .88), round(h * .84)))
    g = lift(work, im)
    if g > 1:
        src = src.point([round(255 * (v / 255) ** (1 / g)) for v in range(256)] * 3)
    tmp = out.with_suffix(".jpg")
    src.save(tmp, quality=95)
    kb3d.render(str(tmp), str(out), dur=n / FPS, size=(W, H), move=MOVES[k % len(MOVES)])


def slowdown(work, im, dur, start):
    """معامل إبطاء مقطع أقصر من موضعه."""
    have = facebook_logo.probe(str(work / "clips" / (im + ".mp4")))[2] - start
    slow = max(1.0, dur / max(0.1, have - 0.05))
    if slow > 1.35:
        raise SystemExit("⛔ %s: المقطع %.1f ث أقصر من موضعه %.1f ث" % (im, have, dur))
    return slow


def shots(tl, work, starts):
    """لكل ظهور: (بداية المقطع المستعملة، معامل الإبطاء)، أو None لصورة ثابتة. قائمة البدايات: بداية لكل ظهور فلا يتكرر مشهد بعينه."""
    out = []
    for k, (im, s, e) in enumerate(tl["spans"]):
        start = starts.get(im, 0.0)
        if isinstance(start, list):
            start = start[min(sum(x[0] == im for x in tl["spans"][:k]), len(start) - 1)]
        dur = round(e * FPS) / FPS - round(s * FPS) / FPS
        out.append((start, slowdown(work, im, dur, start)) if (work / "clips" / (im + ".mp4")).exists() else None)
    return out


def segment(work, im, dur, k, out, shot=None):
    """يكتب مقطع الصورة ويعيد نوعه. الصورة الثابتة الطويلة لقطتان: واسعة ثم أقرب."""
    clip = work / "clips" / (im + ".mp4")
    n = round(dur * FPS)
    if shot:
        start, slow = shot
        run("ffmpeg", "-v", "error", "-y", "-ss", start, "-i", clip, "-vf",
            f"setpts={slow:.4f}*PTS,fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1,"
            f"eq=gamma={lift(work, im):.3f}",
            "-frames:v", n, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", out)
        return "clip", [out]
    if dur <= LONG_STILL:
        still(work, im, n, k, out, False)
        return "still", [out]
    second = out.with_name(out.stem + "b.mp4")
    still(work, im, n // 2, k, out, False)
    still(work, im, n - n // 2, k + 3, second, True)
    return "still", [out, second]


def hits_of(events):
    return [(x["t"], x["end"], x["sound"]) for x in events if not x.get("loop")]


def effects(v, events, total):
    """المؤثرات مُفسَحةً للكلام، وكل ضربة خفتت بعد الإفساح تُرفع حتى تُسمع (8 dB على الأكثر). ثم حارسا الإزعاج والغياب معاً."""
    base = {id(x): x["db"] for x in events}
    for _ in range(4):
        fx = voice_first.clear(v, reel_sfx.track(events, total), SR)
        hits = [x for x in events if not x.get("loop")]
        weak = [(x, l) for x, l in zip(hits, voice_first.hit_levels(v, fx, hits_of(events), SR)) if l < voice_first.HIT_MIN + 1 and x["db"] < base[id(x)] + 8]
        if not weak:
            break
        for x, l in weak:
            x["db"] = min(base[id(x)] + 8, x["db"] + max(2, voice_first.HIT_MIN + 1 - l))
    hits = hits_of(events)
    lv = voice_first.hit_levels(v, fx, hits, SR)
    ts = sorted([0.0, float(total), *(h[0] for h in hits)])
    rules = dict(hits=[round(x, 1) for x in lv], all=round(voice_first._rms(fx) - voice_first._rms(v[np.abs(v) > 0.01]), 1), gap=round(max(np.diff(ts)), 1))
    return fx, voice_first.gate(v, fx, SR) + voice_first.absent(v, fx, hits, SR), rules


def mix(tl, voice, events, out):
    n = int(tl["total"] * SR)
    v = np.zeros(n, np.float32)
    for t, a in voice:
        i = int(t * SR); a = a[:n - i]; v[i:i + len(a)] += a
    v *= 0.12 / max(1e-6, np.sqrt(np.mean(v[np.abs(v) > 0.01] ** 2)))
    raw = out.with_suffix(".raw.wav")
    p = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", str(raw)], stdin=sp.PIPE)
    fx, bad, rules = effects(v, events, tl["total"])        # الكلام أولاً (2026-12-29)، والمؤثر مسموع (2027-01-01)
    if bad:
        p.stdin.close(); p.wait()
        raise SystemExit("⛔ المؤثرات:\n" + "\n".join(bad))
    p.communicate(np.clip(v + fx, -1, 1).tobytes())
    m = run("ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-").stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    run("ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:measured_I=%s:measured_TP=%s:measured_LRA=%s:"
        "measured_thresh=%s:offset=%s,alimiter=limit=0.84" % (j["input_i"], j["input_tp"], j["input_lra"], j["input_thresh"], j["target_offset"]),
        "-ar", SR, "-ac", 2, out)
    return rules


def logo(which, path):
    d = LOGO[2]
    if which == "facebook":
        facebook_logo.disc(d).save(path); return
    m = Image.new("L", (d * 4, d * 4), 0)
    ImageDraw.Draw(m).ellipse([2, 2, d * 4 - 3, d * 4 - 3], fill=255)
    im = Image.open(HIKAYAT).convert("RGB").resize((d, d), Image.LANCZOS).convert("RGBA")
    im.putalpha(m.resize((d, d), Image.LANCZOS)); im.save(path)


def build(reel, blocks, sfx, work, starts, figures=None):
    tmp = work / "tmp" / reel["id"]; tmp.mkdir(parents=True, exist_ok=True)
    tl, voice = timeline(reel, blocks, work)
    bad = prophet_errors(reel, tl, figures)
    if bad:
        raise SystemExit("⛔ إيهام تصوير النبي ﷺ:\n" + "\n".join(bad))
    long = [c["lines"][0] for c in tl["caps"] if not c["dhikr"] and caption_split.too_long(c["lines"][0])]
    if long:
        raise SystemExit("⛔ كابشن فوق ثلاث كلمات: " + " | ".join(long))
    cuts = shots(tl, work, starts)
    events, bad = reel_sfx.place(tl, voice, reel, blocks, sfx, cuts)      # قبل أي ترميز: ضربة بلا موضعها توقف هنا
    if bad:
        raise SystemExit("⛔ مؤثرات في غير موضعها:\n" + "\n".join(bad))
    names, kinds = [], []
    for k, (im, s, e) in enumerate(tl["spans"]):
        seg = tmp / f"s{k}.mp4"
        dur = round(e * FPS) / FPS - round(s * FPS) / FPS
        kind, files = segment(work, im, dur, k, seg, cuts[k])
        kinds.append((kind, dur)); names += [f"file '{f}'" for f in files]
    (tmp / "list.txt").write_text("\n".join(names))
    tl["motion_seconds"] = round(sum(d for _, d in kinds), 2)
    tl["clip_seconds"] = round(sum(d for k, d in kinds if k == "clip"), 2)
    rules = mix(tl, voice, events, tmp / "mix.wav")
    tl["sfx"] = [dict(t=round(x["t"], 2), image=x["image"], sound=x["sound"], on=x.get("word") or x["what"]) for x in events if not x.get("loop")]
    inputs, chain, last = [], [], "0:v"
    for k, c in enumerate(tl["caps"]):
        caption_png(c, tmp / f"c{k}.png")
        inputs += ["-i", tmp / f"c{k}.png"]
        chain.append(f"[{last}][{k + 3}:v]overlay=0:0:enable='gte(t,{c['start']})*lt(t,{c['end']})'[v{k}]"); last = f"v{k}"
    if reel.get("punch"):                   # ضربة تقريب في أول ثلث ثانية: تعود من 1.16 إلى الحجم الأصلي
        chain.insert(0, f"[0:v]scale=w='trunc({W}*(1+0.16*pow(max(0,1-t/0.35),2))/2)*2':h=-2:eval=frame:flags=bicubic,crop={W}:{H}[p]")
        chain[1] = chain[1].replace("[0:v]", "[p]", 1)
    chain.append(f"[{last}][2:v]overlay={LOGO[0]}:{LOGO[1]},format=yuv420p[v]")
    for which, enc in (("youtube", ["-crf", "18", "-maxrate", "12M", "-bufsize", "24M", "-preset", "medium", "-b:a", "192k"]), ("facebook", ["-crf", "28", "-preset", "veryfast", "-b:a", "128k"])):
        logo(which, tmp / f"logo_{which}.png")
        out = work / "out" / which / (reel["id"] + ".mp4"); out.parent.mkdir(parents=True, exist_ok=True)
        run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "list.txt", "-i", tmp / "mix.wav", "-i", tmp / f"logo_{which}.png",
            *inputs, "-filter_complex", ";".join(chain), "-map", "[v]", "-map", "1:a", "-c:v", "libx264", *enc, "-c:a", "aac",
            "-t", tl["total"], "-movflags", "+faststart", out)
    words = lambda t: len([w for w in t.replace("ﷺ", "").split() if re.search(r"\w", w)]) if caption_split.too_long(t) else min(3, len(t.split()))  # noqa: E731
    tl["rules"] = dict(rules, caption_words=max([words(c["lines"][0]) for c in tl["caps"] if not c["dhikr"]] or [0]), font=brand_font.path("caption")[1] and "ثمانية" or "بلكس",
                       soundza=sum(x["file"] in reel_sfx.soundza()[1] for x in events), sha256=[reel_rules_gate.sha(work / "out" / w / (reel["id"] + ".mp4")) for w in ("youtube", "facebook")])
    (work / "out" / (reel["id"] + ".timeline.json")).write_text(json.dumps(tl, ensure_ascii=False, indent=1))
    print(f"✅ {reel['id']}: {tl['total']:.1f} ث، مقاطع حية {tl['clip_seconds']:.1f} ث", flush=True)


def main(argv):
    proj, work, only = Path(argv[0]), Path(argv[1]).resolve(), set(argv[2:])
    load = lambda n: json.loads((proj / n).read_text(encoding="utf-8"))  # noqa: E731
    blocks, sfx = {b["id"]: b for b in load("blocks.json")}, load("sfx.json")
    starts = load("clip_starts.json") if (proj / "clip_starts.json").exists() else {}
    figures = load("figures.json")["figures"] if (proj / "figures.json").exists() else None
    print(brand_font.note(), reel_sfx.library_note(), sep="\n", flush=True)
    bad = reel_sfx.sheet_errors(sfx, blocks, load("reels.json"))
    if bad:
        raise SystemExit("⛔ ورقة المؤثرات:\n" + "\n".join(bad))
    for r in load("reels.json"):
        if not only or r["id"] in only:
            build(r, blocks, sfx, work, starts, figures)


if __name__ == "__main__":
    main(sys.argv[1:])
