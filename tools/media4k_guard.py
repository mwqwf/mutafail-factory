# -*- coding: utf-8 -*-
"""حراس 4K الشاملة — أمر المالك 2026-12-03.

ثلاثة فحوص على التصدير الفعلي، وكل قيمة في tools/data/media4k_rules.json مع مصدرها
(توصيات يوتيوب الرسمية للترميز والدقة وشاشة النهاية والمناطق الآمنة، أو «سياسة المصنع» صراحة):
  1) الفيديو: الدقة (3840×2160 للفيلم الطويل)، الحاوية MP4، H.264 High تقدمي 4:2:0، إطارات B،
     GOP نصف معدل الإطارات، معدل إطارات شائع وثابت، الحد الأدنى للمعدل البتّي، BT.709 بنطاق محدود،
     بلا أشرطة سوداء؛ والصوت AAC-LC أو Opus بمعدله البتّي وتردده وجهارته؛ والتزامن (المدة والبداية).
  2) الصور والمقاطع المصدرية في images/ وclips/: دقة كافية بلا تكبير مفرط، وحدّة دنيا.
  3) التلفاز (للفيلم الطويل): tv_layout.json يصف كل نص وبطاقة وشعار وعلامة مائية بمربعه بإحداثيات
     3840×2160، فيُفحص وقوعه في المنطقة الآمنة الرسمية وحجم النص؛ ونافذة شاشة النهاية 5–20 ث؛
     والسطوع والتباين من عينة إطارات.
الاستعمال:
  python tools/media4k_guard.py FILE.mp4 --kind film|reel [--project PROJECT]
  python tools/media4k_guard.py --preset 25     # إعداد التصدير الموصى به لمعدل 25 إطارًا
تستدعيه production_review.check_export (ومنها publish_youtube في بوابة النشر المختوم).
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RULES_PATH = HERE / "data" / "media4k_rules.json"
IMG_EXT = {".jpg", ".jpeg", ".png", ".webp"}
CLIP_EXT = {".mp4", ".mov", ".webm"}


def rules() -> dict:
    return json.loads(RULES_PATH.read_text(encoding="utf-8"))


def V(r, group, key):
    return r[group][key]["value"]


# ------------------------------------------------------------------ قياس
def probe(path) -> dict:
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
        "stream=codec_type,codec_name,profile,width,height,pix_fmt,r_frame_rate,avg_frame_rate,bit_rate,"
        "color_primaries,color_transfer,color_space,color_range,field_order,channels,sample_rate,start_time,"
        "duration,has_b_frames:format=format_name,bit_rate,duration", "-of", "json", str(path)])
    return json.loads(out)


def max_keyframe_gap(path) -> int:
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "packet=flags", "-of", "csv=p=0", str(path)], text=True)
    gap = last = 0
    for n, line in enumerate(out.splitlines()):
        if "K" in line:
            gap = max(gap, n - last) if n else gap
            last = n
    return max(gap, len(out.splitlines()) - last)


def has_bars(path, w, h) -> bool:
    err = subprocess.run(["ffmpeg", "-nostats", "-skip_frame", "nokey", "-i", str(path), "-an", "-vf",
                          "cropdetect=limit=16:round=2:reset=0", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    crops = re.findall(r"crop=(\d+):(\d+):\d+:\d+", err)
    if not crops:
        return False
    cw, ch = map(int, crops[-1])
    return cw < 0.99 * w or ch < 0.99 * h


def loudness(path):
    err = subprocess.run(["ffmpeg", "-nostats", "-i", str(path), "-vn", "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    summary = err[err.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", summary)
    lra = re.search(r"LRA:\s+([\d.]+) LU", summary)
    return (float(i.group(1)) if i else None, float(lra.group(1)) if lra else None)


def luma_samples(path, every=8):
    """قيم السطوع والتباين (0–1) لإطار مفتاحي من كل `every` إطارات مفتاحية، بعد تصغيره."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-skip_frame", "nokey", "-i", str(path), "-an", "-vf",
                          f"select='not(mod(n\\,{every}))',scale=480:270,format=gray", "-vsync", "vfr",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 270, 480) / 255.0
    return [(float(x.mean()), float(x.std())) for x in a]


# ------------------------------------------------------------------ تقييم (دوال صافية تُختبر بلا ملفات)
def _fps(s):
    try:
        return Fraction(s)
    except (ValueError, ZeroDivisionError):
        return Fraction(0)


def evaluate_video(meta: dict, kind: str, keyframe_gap: int | None = None, bars: bool = False, r=None) -> list[str]:
    r = r or rules()
    errs = []
    fmt = meta.get("format", {})
    vids = [s for s in meta.get("streams", []) if s.get("codec_type") == "video"]
    auds = [s for s in meta.get("streams", []) if s.get("codec_type") == "audio"]
    if not vids:
        return ["لا مسار فيديو"]
    v = vids[0]
    w, h = int(v.get("width", 0)), int(v.get("height", 0))
    if kind == "film" and [w, h] != V(r, "video", "film_size"):
        errs.append(f"الفيلم الطويل {w}×{h} لا 3840×2160")
    if "mp4" not in str(fmt.get("format_name", "")):
        errs.append("الحاوية ليست MP4")
    if v.get("codec_name") != V(r, "video", "video_codec"):
        errs.append(f"الترميز {v.get('codec_name')} لا H.264")
    elif str(v.get("profile", "")) != V(r, "video", "h264_profile"):
        errs.append(f"ملف H.264 {v.get('profile')} لا High")
    if v.get("field_order") not in (None, "", "progressive", "unknown"):
        errs.append("فيديو متشابك لا تقدمي")
    if v.get("pix_fmt") != V(r, "video", "chroma"):
        errs.append(f"صيغة البكسل {v.get('pix_fmt')} لا yuv420p (4:2:0)")
    if int(v.get("has_b_frames", 0) or 0) < 1:
        errs.append("بلا إطارات B")
    rf, af = _fps(v.get("r_frame_rate", "0")), _fps(v.get("avg_frame_rate", "0"))
    if rf != af or rf == 0:
        errs.append(f"معدل إطارات غير ثابت ({v.get('r_frame_rate')} مقابل {v.get('avg_frame_rate')})")
    fps = float(af)
    if round(fps) not in V(r, "video", "frame_rates") or abs(fps - round(fps)) > 0.01:
        errs.append(f"معدل الإطارات {fps:g} خارج المعدلات الشائعة 24/25/30/48/50/60")
    if keyframe_gap is not None and fps and keyframe_gap > math.ceil(fps / 2):
        errs.append(f"أطول GOP {keyframe_gap} إطارًا، والموصى به نصف معدل الإطارات ({math.ceil(fps / 2)})")
    short = min(w, h)
    table = V(r, "video", "min_bitrate_mbps")
    klass = next((k for k in sorted(table, key=int, reverse=True) if short >= int(k)), None)
    if klass:
        need = table[klass][1 if fps > 31 else 0]
        rate = int(v.get("bit_rate") or 0) or (int(fmt.get("bit_rate") or 0) - sum(int(a.get("bit_rate") or 0) for a in auds))
        if rate < need * 1e6:
            errs.append(f"المعدل البتّي للفيديو {rate / 1e6:.1f} Mbps دون {need} Mbps الموصى بها لـ{klass}p")
    col = V(r, "video", "color")
    for key, field in (("primaries", "color_primaries"), ("transfer", "color_transfer"), ("matrix", "color_space")):
        val = v.get(field)
        if val in (None, "", "unknown", "unspecified") and col["allow_unspecified"]:
            continue
        if val not in col[key]:
            errs.append(f"المساحة اللونية {field}={val} لا BT.709")
    if v.get("color_range") == "pc":
        errs.append("نطاق الألوان كامل (pc)؛ يُصدَّر محدودًا (tv)")
    if bars:
        errs.append("أشرطة سوداء أو حشو داخل الفيديو")
    if not auds:
        errs.append("لا مسار صوت")
    else:
        a = auds[0]
        if a.get("codec_name") not in V(r, "audio", "codecs"):
            errs.append(f"ترميز الصوت {a.get('codec_name')} لا AAC-LC ولا Opus")
        elif a.get("codec_name") == "aac" and a.get("profile") != V(r, "audio", "aac_profile"):
            errs.append(f"ملف AAC {a.get('profile')} لا LC")
        ch = str(a.get("channels"))
        need = V(r, "audio", "min_bitrate_kbps").get(ch)
        if need is None:
            errs.append(f"عدد قنوات الصوت {ch} غير مدعوم في التوصيات (1 أو 2 أو 6)")
        elif int(a.get("bit_rate") or 0) < need * 1000 * 0.95:
            errs.append(f"معدل الصوت {int(a.get('bit_rate') or 0) // 1000} kbps دون {need} kbps لـ{ch} قناة")
        if int(a.get("sample_rate") or 0) not in V(r, "audio", "sample_rates"):
            errs.append(f"تردد الصوت {a.get('sample_rate')} لا 48000 ولا 96000")
        vd, ad = float(v.get("duration") or 0), float(a.get("duration") or 0)
        if vd and ad and abs(vd - ad) > V(r, "sync", "max_av_duration_diff_s"):
            errs.append(f"مدة الصوت {ad:.3f} والصورة {vd:.3f}: فرق يتجاوز 0.1 ث")
        if abs(float(a.get("start_time") or 0) - float(v.get("start_time") or 0)) > V(r, "sync", "max_start_offset_s"):
            errs.append("بداية الصوت منزاحة عن بداية الصورة")
    return errs


def evaluate_audio_level(integrated, lra, r=None) -> list[str]:
    r = r or rules()
    lo, hi = V(r, "audio", "loudness_lufs")
    errs = []
    if integrated is None:
        return ["تعذّر قياس الجهارة"]
    if not lo <= integrated <= hi:
        errs.append(f"الجهارة {integrated} LUFS خارج {lo}…{hi} (صوت خافت أو صاخب على التلفاز)")
    if lra is not None and lra > V(r, "audio", "max_lra_lu"):
        errs.append(f"مدى الجهارة {lra} LU يتجاوز {V(r, 'audio', 'max_lra_lu')} (كلام خافت بين مقاطع عالية)")
    return errs


def evaluate_luma(samples, r=None) -> list[str]:
    r = r or rules()
    if not samples:
        return ["تعذّر أخذ عينة الإطارات"]
    lum = sorted(s[0] for s in samples)
    con = sorted(s[1] for s in samples)
    med = lambda xs: xs[len(xs) // 2]
    errs = []
    if med(lum) < V(r, "tv", "median_luma"):
        errs.append(f"وسيط السطوع {med(lum):.2f} دون {V(r, 'tv', 'median_luma')}")
    if med(con) < V(r, "tv", "median_rms_contrast"):
        errs.append(f"وسيط التباين {med(con):.2f} دون {V(r, 'tv', 'median_rms_contrast')}")
    dark = r["tv"]["max_dark_share"]
    share = sum(1 for x in lum if x < dark["dark_luma"]) / len(lum)
    if share > dark["value"]:
        errs.append(f"{share:.0%} من الإطارات المعاينة مظلمة (السقف {dark['value']:.0%})")
    return errs


def _mask():
    import numpy as np
    from PIL import Image
    r = rules()
    p = ROOT / V(r, "tv", "safe_zone_mask")
    m = Image.open(p).convert("RGBA").resize((3840, 2160), Image.NEAREST)
    return np.asarray(m)[..., 3] < 20


def evaluate_layout(layout: dict, duration: float, mask=None, r=None) -> list[str]:
    r = r or rules()
    mask = _mask() if mask is None else mask
    errs = []
    if not isinstance(layout.get("elements"), list):
        return ["tv_layout.json بلا قائمة elements (فارغة إن لم يظهر نص ولا بطاقة ولا شعار)"]
    min_h = V(r, "tv", "min_text_height_px_2160")
    for e in layout["elements"]:
        box = e.get("box")
        if not (isinstance(box, list) and len(box) == 4):
            errs.append(f"عنصر {e.get('id')} بلا مربع [x,y,w,h]")
            continue
        x, y, w, h = map(int, box)
        if x < 0 or y < 0 or x + w > 3840 or y + h > 2160 or w <= 0 or h <= 0:
            errs.append(f"عنصر {e.get('id')} خارج الإطار")
            continue
        if not mask[y:y + h, x:x + w].all():
            errs.append(f"عنصر {e.get('id')} ({e.get('kind')}) يخرج عن المنطقة الآمنة الرسمية")
        if e.get("kind") in ("text", "card") and int(e.get("text_height_px") or 0) < min_h:
            errs.append(f"نص {e.get('id')} بارتفاع {e.get('text_height_px')} بكسل دون {min_h} (غير مقروء من بعد)")
    es = layout.get("end_screen")
    if es:
        lo, hi = V(r, "tv", "end_screen_seconds")
        length = float(es["end"]) - float(es["start"])
        if not lo <= length <= hi or abs(float(es["end"]) - duration) > 0.5:
            errs.append(f"شاشة النهاية {length:.1f} ث لا تقع في آخر {lo}–{hi} ث من الفيديو")
    return errs


def evaluate_images(root: Path, r=None) -> list[str]:
    import numpy as np
    from PIL import Image
    r = r or rules()
    errs = []
    for p in sorted((root / "images").glob("*")) if (root / "images").is_dir() else []:
        if p.suffix.lower() not in IMG_EXT:
            continue
        im = Image.open(p)
        w, h = im.size
        if max(w, h) < V(r, "images", "min_long_edge_px"):
            errs.append(f"{p.name} {w}×{h}: تكبير مفرط إلى 4K (الحد الأدنى للضلع الأطول {V(r, 'images', 'min_long_edge_px')})")
            continue
        g = im.convert("L").resize((1920, max(1, round(1920 * h / w))))
        a = np.asarray(g, float)
        lap = a[1:-1, 1:-1] * 4 - a[:-2, 1:-1] - a[2:, 1:-1] - a[1:-1, :-2] - a[1:-1, 2:]
        if lap.var() < V(r, "images", "min_laplacian_var_at_1920"):
            errs.append(f"{p.name}: حدّة {lap.var():.0f} دون {V(r, 'images', 'min_laplacian_var_at_1920')}")
    for p in sorted((root / "clips").glob("*")) if (root / "clips").is_dir() else []:
        if p.suffix.lower() not in CLIP_EXT:
            continue
        s = [x for x in probe(p).get("streams", []) if x.get("codec_type") == "video"]
        if s and min(int(s[0]["width"]), int(s[0]["height"])) < V(r, "images", "clip_min_short_edge_px"):
            errs.append(f"{p.name} {s[0]['width']}×{s[0]['height']}: مقطع مصدري دون 1080")
    return errs


# ------------------------------------------------------------------ تجميع
def check_export(root, media, kind) -> list[str]:
    root, media = Path(root), Path(media)
    meta = probe(media)
    v = next(s for s in meta["streams"] if s.get("codec_type") == "video")
    errs = evaluate_video(meta, kind, max_keyframe_gap(media), has_bars(media, int(v["width"]), int(v["height"])))
    errs += evaluate_audio_level(*loudness(media))
    errs += [f"صورة/مقطع مصدري: {e}" for e in evaluate_images(root)]
    if kind == "film":
        errs += [f"التلفاز: {e}" for e in evaluate_luma(luma_samples(media))]
        lay = root / "tv_layout.json"
        if not lay.exists():
            errs.append("التلفاز: يلزم tv_layout.json لكل نص وبطاقة وشعار وعلامة مائية وشاشة النهاية")
        else:
            errs += [f"التلفاز: {e}" for e in evaluate_layout(json.loads(lay.read_text(encoding="utf-8")),
                                                               float(meta["format"]["duration"]))]
    return errs


def require(root, media, kind) -> None:
    errs = check_export(root, media, kind)
    if errs:
        raise ValueError("حراس 4K رفضت التصدير (%d): %s" % (len(errs), " | ".join(errs[:8])))


def preset(fps: int) -> str:
    r = rules()
    p = r["export_preset"]["value"]
    p = p.replace("{GOP}", str(math.ceil(fps / 2)))
    if fps > 31:
        p = p.replace("-b:v 40M -minrate 35M -maxrate 45M", "-b:v 60M -minrate 53M -maxrate 68M")
    return p


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("media", nargs="?", type=Path)
    ap.add_argument("--kind", choices=("film", "reel"), default="film")
    ap.add_argument("--project", type=Path)
    ap.add_argument("--preset", type=int)
    a = ap.parse_args(argv)
    if a.preset:
        print(preset(a.preset))
        return 0
    if not a.media:
        ap.error("حدّد ملف التصدير")
    errs = check_export(a.project or a.media.parent, a.media, a.kind)
    for e in errs:
        print("✗", e)
    print(f"⛔ حراس 4K: {len(errs)} مخالفة" if errs else "✅ حراس 4K: التصدير يطابق التوصيات")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
