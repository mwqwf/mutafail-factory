# -*- coding: utf-8 -*-
"""ريلز عمودي 1080×1920 ⭐بالتحريك المجسَّم (parallax)⭐ + عنوان أعلى + شعار.
الاستعمال: python mkreel3d.py <projectDir> <reelId>
⛔ شرط مسبق: python kb3d.py depth <projectDir>
يقرأ <proj>/reels.json = [{"id":"r1","title":"...","blocks":["c003","c004"],"imgs":["b02","b03"]}]

⭐ وضع التحريك المدفوع (أمر المالك: 75% على الأقل من زمن كل ريل تحريك مدفوع، و100% متحرك):
إذا وُجد <proj>/reel_shots.json = {"r1": [{"img": "r1a", "blocks": ["d_123", ...], "generation_id": "..."}]}
وكان لكل لقطة مقطع <proj>/clips/<img>.mp4 مولَّد من صورتها <proj>/img/<img>.jpg وحدها،
تُبنى اللقطات من المقاطع مقصوصة على حدود جملها (لا قطع داخل جملة، ولا تجميد: يفشل إن قصر المقطع عن نافذته)،
وتُرسم الترجمة بكتلها المشكولة بخط Noto Naskh Arabic Bold عبر libass (HarfBuzz يحفظ الحركات)،
ويُكتب <proj>/reels/<rid>.av_timeline.json و<proj>/reels/<rid>.motion.json لحارس التزامن وproduction_review.
"""
import json, os, sys, subprocess as sp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "Desktop", "claude-media"))
import kb3d
import envpaths
import loud
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# ⛔ التهيئةُ والقلبُ وإلزامُ محرّك BASIC — كلُّها في envpaths، ولا تُكرَّر هنا
# (القلبُ المزدوج مع RAQM على لينكس كان يعكس العناوين — انظر envpaths.py).
from envpaths import ar

PROJ, RID = os.path.abspath(sys.argv[1]), sys.argv[2]
FF, FP = envpaths.FF, envpaths.FP
FB = envpaths.font(bold=True)
LOGO = envpaths.logo()
W, H = 1080, 1920

reels = {r["id"]: r for r in json.load(open(os.path.join(PROJ, "reels.json"), encoding="utf-8"))}
R = reels[RID]
WORK = os.path.join(PROJ, "reelwork", RID); os.makedirs(WORK, exist_ok=True)
OUTD = os.path.join(PROJ, "reels"); os.makedirs(OUTD, exist_ok=True)

def dur(f):
    o = sp.run([FP, "-v", "error", "-show_entries", "format=duration",
                "-of", "default=nw=1:nk=1", f], capture_output=True, text=True)
    return float(o.stdout.strip())

# صوت الريلز
alist = os.path.join(WORK, "a.txt")
sil = os.path.join(WORK, "sil.wav")
sp.run([FF, "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
        "-t", "0.28", sil], check=True)
with open(alist, "w", encoding="utf-8") as fh:
    for b in R["blocks"]:
        a = os.path.join(PROJ, "audio", b + ".wav")
        fh.write(f"file '{a.replace(chr(92),'/')}'\n")
        fh.write(f"file '{sil.replace(chr(92),'/')}'\n")
voice = os.path.join(WORK, "v.wav")
sp.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", alist,
        "-filter:a", "atempo=1.05,dynaudnorm", "-ar", "48000", voice], check=True)
VD = dur(voice)
mix = os.path.join(WORK, "mix.wav")
# توقيت كل كتلة في المزيج الفعلي: (مدة الكتلة + الصمت) ÷ معامل الإسراع atempo
TEMPO, SIL = 1.05, 0.28
BT, _t = {}, 0.0
for b in R["blocks"]:
    _d = dur(os.path.join(PROJ, "audio", b + ".wav"))
    BT[b] = (_t, _t + _d / TEMPO)
    _t += (_d + SIL) / TEMPO
SFXD = os.path.join(PROJ, "sfx", RID)
if os.path.exists(os.path.join(SFXD, "sfx_cues.json")):
    # ⭐ ورقة إشارات الريل بتوقيت قصّه (المهارة §6): مؤثرات المكتبة CC0 بمواضع مسمّاة، وصمت فوق الجمل المفتاحية،
    #    ثم sfx_cues gate على المسار المصيَّر نفسه قبل المزج؛ لا ضجيج مركّب
    _bt = {b["id"]: b for b in json.load(open(os.path.join(PROJ, "blocks.json"), encoding="utf-8"))}
    json.dump([_bt[b] for b in R["blocks"]], open(os.path.join(SFXD, "blocks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({b: [round(a, 3), round(e, 3)] for b, (a, e) in BT.items()}, open(os.path.join(SFXD, "times.json"), "w", encoding="utf-8"), indent=1)
    stem = os.path.join(WORK, "sfx_stem.wav")
    _sc = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx_cues.py")
    sp.run([sys.executable, _sc, "render", SFXD, voice, stem], check=True)
    sp.run([sys.executable, _sc, "gate", SFXD, voice, stem], check=True)
    sp.run([FF, "-v", "error", "-y", "-i", voice, "-i", stem,
            "-filter_complex", "[0:a]aformat=sample_rates=48000:channel_layouts=mono[v];[1:a]aformat=sample_rates=48000:channel_layouts=mono[s];"
            "[v][s]amix=inputs=2:duration=first:normalize=0[a]",
            "-map", "[a]", "-c:a", "pcm_s16le", mix], check=True)
else:
    sp.run([FF, "-v", "error", "-y", "-i", voice, "-f", "lavfi", "-t", str(VD),
            "-i", "anoisesrc=c=pink:r=48000",
            "-filter_complex", "[1:a]lowpass=520,highpass=60,volume=0.13[w];[0:a][w]amix=inputs=2:duration=first[a]",
            "-map", "[a]", "-c:a", "pcm_s16le", mix], check=True)
# ⛔ مؤتة 2026-10-07: بلا تسويةٍ خرج كلامٌ بجهارة −20 ريلزاً بـ−26 LUFS (amix ينصّف، وdynaudnorm لا يرفع المعدّل)،
#    فيُسوّى المزيج إلى −14 على مرّتين ويبقى PCM حتى الترميز الأخير (لا ترميزَ AAC مرّتين)
aud = loud.norm(mix, os.path.join(WORK, "a.wav"), FF)

_rs = os.path.join(PROJ, "reel_shots.json")
SHOTS = json.load(open(_rs, encoding="utf-8")).get(RID) if os.path.exists(_rs) else None

# العنوان طبقةً شفافة
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(ov)
d.rectangle([0, 0, W, 300], fill=(6, 8, 14, 205))
d.rectangle([0, H - 190, W, H], fill=(6, 8, 14, 190))
words = R["title"].split()
lines, cur = [], ""
size = 74
f = envpaths.arfont(size, path=FB)
for w in words:
    t = (cur + " " + w).strip()
    if d.textlength(ar(t), font=f) > W - 90 and cur:
        lines.append(cur); cur = w
    else: cur = t
if cur: lines.append(cur)
y = 60
for i, ln in enumerate(lines[:3]):
    t = ar(ln); tw = d.textlength(t, font=f)
    col = (247, 199, 74, 255) if i == len(lines[:3]) - 1 else (255, 255, 255, 255)
    for dx, dy in ((-3,0),(3,0),(0,-3),(0,3)):
        d.text(((W - tw) / 2 + dx, y + dy), t, font=f, fill=(0, 0, 0, 255))
    d.text(((W - tw) / 2, y), t, font=f, fill=col)
    y += size + 18
# نسخةُ الطبقة قبل الشعار: يستعملها logocheck خطَّ أساسٍ بصرياً، كي يقيس
# إضافةَ الشعار وحدها لا الشريطَ والعنوانَ معاً.
ov_no_logo = os.path.join(WORK, "ov_no_logo.png")
ov.save(ov_no_logo)
# ⛔ لا شرطَ هنا: غيابُ الشعار أسقط الشوطَ في envpaths.logo() قبل أن نصل
lg = Image.open(LOGO).convert("RGBA").resize((118, 118), Image.LANCZOS)
m = Image.new("L", (472, 472), 0)
ImageDraw.Draw(m).ellipse([6, 6, 466, 466], fill=255)
m = m.filter(ImageFilter.GaussianBlur(4)).resize((118, 118), Image.LANCZOS)
ov.paste(lg, ((W - 118) // 2, H - 158), m)
ovp = os.path.join(WORK, "ov.png"); ov.save(ovp)

# ⭐ نداء «اشترك» البصريّ — آخر ثلاث ثوانٍ (أكثر مشاهدة الشورتات بلا صوت)
cta = Image.new("RGBA", (W, H), (0, 0, 0, 0))
dc = ImageDraw.Draw(cta)
fc = envpaths.arfont(86, path=FB)
_t = ar("اشترك في القناة")
_tw = dc.textlength(_t, font=fc)
_bw, _bh = _tw + 140, 170
_bx, _by = (W - _bw) // 2, H - 560
dc.rounded_rectangle([_bx + 8, _by + 10, _bx + _bw + 8, _by + _bh + 10],
                     radius=44, fill=(0, 0, 0, 150))
dc.rounded_rectangle([_bx, _by, _bx + _bw, _by + _bh], radius=44, fill=(200, 32, 34, 245))
dc.text(((W - _tw) / 2, _by + 38), _t, font=fc, fill=(255, 255, 255, 255))
_f2 = envpaths.arfont(52, path=FB)
_pub = os.path.join(PROJ, "publish.json")
_meta = json.load(open(_pub, encoding="utf-8")) if os.path.exists(_pub) else {}
_ro = bool(_meta.get("reels_only"))
# الخاتمة تدل على أول السلسلة. وسلسلة ريلز بلا فيلم تحيل إلى الحلقة التالية، لا إلى فيلم غير موجود.
_line = "وأول السلسلة في الوصف" if _meta.get("finale") else ("والحلقة التالية في السلسلة" if _ro else "والفيلم كاملًا في الوصف")
_s = ar(_line)
_sw = dc.textlength(_s, font=_f2)
for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
    dc.text(((W - _sw) / 2 + dx, _by + _bh + 26 + dy), _s, font=_f2, fill=(0, 0, 0, 255))
dc.text(((W - _sw) / 2, _by + _bh + 26), _s, font=_f2, fill=(247, 199, 74, 255))
ctap = os.path.join(WORK, "cta.png"); cta.save(ctap)
CTA_AT = max(0.0, VD - 3.0)

FPS = 25
if SHOTS:
    # ⭐ لقطات من مقاطع التحريك المدفوع، كل لقطة بصورتها وحدها ومقصوصة على حدود جملها
    order = [b for sh in SHOTS for b in sh["blocks"]]
    if order != list(R["blocks"]):
        raise SystemExit("⛔ reel_shots.json لا يغطي كتل الريل بترتيبها")
    segs, tl_shots, motion, frame = [], [], [], 0
    bounds = [BT[sh["blocks"][0]][0] for sh in SHOTS] + [VD]
    for n, sh in enumerate(SHOTS):
        clip = os.path.join(PROJ, "clips", sh["img"] + ".mp4")
        if not os.path.exists(clip) or not os.path.exists(os.path.join(PROJ, "img", sh["img"] + ".jpg")):
            raise SystemExit("⛔ مقطع اللقطة أو صورتها غائب: " + sh["img"])
        f1 = round(bounds[n + 1] * FPS) if n + 1 < len(SHOTS) else None
        f0 = frame
        nf = (f1 - f0) if f1 is not None else None
        win = (nf / FPS) if nf else (VD - f0 / FPS)
        cd = dur(clip)
        if cd + 1e-3 < win:
            raise SystemExit("⛔ المقطع %s (%.2f ث) أقصر من نافذته (%.2f ث): تجميد" % (sh["img"], cd, win))
        out = os.path.join(WORK, f"s{n:02d}.mp4")
        nf = nf or int(round(win * FPS + 0.5))
        sp.run([FF, "-v", "error", "-y", "-i", clip, "-an", "-vf",
                f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1",
                "-frames:v", str(nf), "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", out], check=True)
        print(f"  لقطة {sh['img']} · مقطع مدفوع · {nf / FPS:.2f} ث من {cd:.2f}", flush=True)
        segs.append(out)
        tl_shots.append({"id": sh["img"], "start": round(f0 / FPS, 3), "end": round((f0 + nf) / FPS, 3),
                         "kind": "clip", "clip_dur": round(cd, 3), "blocks": sh["blocks"]})
        motion.append({"start_frame": f0, "end_frame": f0 + nf, "kind": "paid",
                       "generation_id": sh["generation_id"], "shot": sh["img"]})
        frame = f0 + nf
else:
    # ⭐ لقطات مجسَّمة (parallax) بدل كين-بيرنز المسطّح
    imgs = R["imgs"]; per = VD / len(imgs)
    segs = []
    for n, im in enumerate(imgs):
        src = os.path.join(PROJ, "img", im + ".jpg")
        out = os.path.join(WORK, f"s{n:02d}.mp4")
        mv = kb3d.render(src, out, per, n, (W, H))
        print(f"  لقطة {im} · {mv} · {per:.1f} ث", flush=True)
        segs.append(out)
vl = os.path.join(WORK, "v.txt")
with open(vl, "w", encoding="utf-8") as fh:
    for s in segs: fh.write(f"file '{s.replace(chr(92),'/')}'\n")
vid = os.path.join(WORK, "v.mp4")
sp.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", vl, "-c", "copy", vid], check=True)

# الترجمة المشكولة: libass يشكّل بـHarfBuzz فلا تسقط الحركات (PIL BASIC وarabic_reshaper يحذفانها)
subs_filter = ""
if SHOTS:
    btxt = {b["id"]: b["text"] for b in json.load(open(os.path.join(PROJ, "blocks.json"), encoding="utf-8"))}
    def _ts(x):
        h, r = divmod(max(0.0, x), 3600); m, s_ = divmod(r, 60)
        return "%d:%02d:%05.2f" % (h, m, s_)
    ass = os.path.join(WORK, "subs.ass")
    with open(ass, "w", encoding="utf-8") as fh:
        fh.write("[Script Info]\nScriptType: v4.00+\nPlayResX: %d\nPlayResY: %d\nWrapStyle: 0\n\n" % (W, H))
        fh.write("[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
                 "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
                 "Alignment, MarginL, MarginR, MarginV, Encoding\n")
        fh.write("Style: Cap,Noto Naskh Arabic,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,6,2,2,60,60,640,1\n\n")
        fh.write("[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
        for b in R["blocks"]:
            a, e = BT[b]
            fh.write("Dialogue: 0,%s,%s,Cap,,0,0,0,,%s\n" % (_ts(a), _ts(e + 0.15), btxt[b].strip()))
    subs_filter = ",subtitles='%s'" % ass.replace("'", r"\'")
    tl = {"blocks": [{"id": b, "start": round(BT[b][0], 3), "end": round(BT[b][1], 3), "text": btxt[b]} for b in R["blocks"]],
          "shots": tl_shots, "sfx": []}
    json.dump(tl, open(os.path.join(OUTD, f"{RID}.av_timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(motion, open(os.path.join(OUTD, f"{RID}.motion.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

final = os.path.join(OUTD, f"{RID}.mp4")
# ترميز يوافق media4k_guard للريل 1080: H.264 High و2 B وGOP مغلق 13 وBT.709 و≥8 Mbps، وAAC-LC أحادي 192k و48 kHz (الراوي أحادي؛ مرمّز ffmpeg يقصر عن 384k في الستيريو المكرر)
sp.run([FF, "-v", "error", "-y", "-i", vid, "-i", ovp, "-i", ctap, "-i", aud,
        "-filter_complex",
        f"[0:v][1:v]overlay=0:0[v1];[v1][2:v]overlay=0:0:enable='gte(t,{CTA_AT:.2f})'{subs_filter},fps={FPS},format=yuv420p[v]",
        "-map", "[v]", "-map", "3:a", "-c:v", "libx264", "-profile:v", "high", "-preset", "medium",
        "-pix_fmt", "yuv420p", "-bf", "2", "-g", "13", "-keyint_min", "13", "-sc_threshold", "0", "-flags", "+cgop",
        "-b:v", "12M", "-minrate", "9M", "-maxrate", "14M", "-bufsize", "24M",
        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709", "-color_range", "tv",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-profile:a", "aac_low", "-b:a", "192k", "-ac", "1", "-ar", "48000",
        "-movflags", "+faststart", "-t", f"{VD:.3f}", final], check=True)
# ⛔ تصحيح الجهارة على الملف المصدَّر نفسه: loudnorm الخطي قد يقصر عن −14 (خرجت الريلزات −14.7…−15.4)،
#    فيُقاس التصدير ويُصحَّح الكسب مع محدِّد ذروة (alimiter عند −2.5 dBFS) يبقي الذروة الحقيقية ≤ −1 dBTP، ثم يُعاد مزج الصوت وحده (الصورة نسخًا).
import re as _re
def _meas(f):
    e = sp.run([FF, "-nostats", "-i", f, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    e = e[e.rfind("Summary:"):]
    return float(_re.search(r"I:\s+(-?[\d.]+) LUFS", e).group(1)), float(_re.search(r"Peak:\s+(-?[\d.]+) dBFS", e).group(1))
for _ in range(6):
    _i, _tp = _meas(final)
    _g = -14.0 - _i
    if abs(_g) <= 0.2 and _tp <= -1.0:
        break
    _fx = final + ".gain.mp4"
    sp.run([FF, "-v", "error", "-y", "-i", final, "-map", "0:v", "-map", "0:a", "-c:v", "copy",
            "-af", f"volume={_g:.2f}dB,alimiter=limit=0.75:attack=1:release=60:level=disabled", "-c:a", "aac", "-profile:a", "aac_low", "-b:a", "192k", "-ac", "1", "-ar", "48000",
            "-movflags", "+faststart", _fx], check=True)
    os.replace(_fx, final)
print("  الجهارة %.1f LUFS · الذروة %.1f dBTP" % _meas(final), flush=True)
if SHOTS:
    # سجل الحركة ينتهي عند عدد إطارات الملف الفعلي (production_review يعدّها بـffprobe)
    _nb = int(sp.run([FP, "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                      "stream=nb_read_frames", "-of", "csv=p=0", final], capture_output=True, text=True).stdout.strip())
    if motion[-1]["start_frame"] >= _nb:
        raise SystemExit("⛔ اللقطة الأخيرة خارج الملف")
    motion[-1]["end_frame"] = _nb
    tl["shots"][-1]["end"] = round(_nb / FPS, 3)
    json.dump(tl, open(os.path.join(OUTD, f"{RID}.av_timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(motion, open(os.path.join(OUTD, f"{RID}.motion.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"✅ {final} | {dur(final):.1f} ثانية")
