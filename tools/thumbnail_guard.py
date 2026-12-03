# -*- coding: utf-8 -*-
"""حارس المصغّرات الملزم للقناتين (أمر المالك 3 ديسمبر 2026).

يفشل عند: دقة دون 1920×1080، أو سطوع/تباين/حدّة دون عتبات وصفة الناجحات،
أو نص أكثر من أربع كلمات، أو عنوان أطول من 50 حرفًا، أو غياب الفحص البصري
المسجّل أو رسوبه، أو ظهور وجه خصم خائف بملامح مسلم وقور، أو ملف أكبر من 2 ميغابايت.

الاستعمال:
  python tools/thumbnail_guard.py PROJECT
  python tools/thumbnail_guard.py --image FILE.jpg --text "جاء مقيدا"
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

MIN_WIDTH = 1920
MIN_HEIGHT = 1080
MIN_MEAN = 65.0
MIN_SPAN = 120.0
MIN_SHARP = 400.0
MAX_WORDS = 4
MAX_TITLE = 50
MAX_BYTES = 2_000_000
ASPECT = 16 / 9
ASPECT_TOL = 0.05
SHARP_SIZE = (1280, 720)
REVIEW_NAME = "thumbnail_review.json"
REQUIRED_VISUAL = ("passed", "readable_at_160", "hook", "prohibitions_ok", "no_logo", "notes")


def word_count(lines):
    text = " ".join(lines or [])
    text = re.sub(r"[^\w\u0600-\u06FF]+", " ", text, flags=re.UNICODE)
    return len([w for w in text.split() if w])


def metrics(path):
    path = Path(path)
    with Image.open(path) as im:
        im = im.convert("RGB")
        width, height = im.size
        gray = ImageOps.grayscale(im)
        hist = gray.histogram()
        total = sum(hist) or 1
        mean = sum(i * c for i, c in enumerate(hist)) / total
        acc = 0
        p10 = p90 = 0
        t10, t90 = total * 0.10, total * 0.90
        for i, count in enumerate(hist):
            acc += count
            if acc >= t10 and p10 == 0:
                p10 = i
            if acc >= t90:
                p90 = i
                break
        span = float(p90 - p10)
        sharp_src = gray.resize(SHARP_SIZE, Image.Resampling.LANCZOS)
        lap = sharp_src.filter(ImageFilter.Kernel((3, 3), [0, 1, 0, 1, -4, 1, 0, 1, 0], 1, 0))
        lap_vals = lap.tobytes()
        n = len(lap_vals)
        mu = sum(lap_vals) / n
        var = sum((v - mu) ** 2 for v in lap_vals) / n
    size = path.stat().st_size
    return {
        "width": width,
        "height": height,
        "mean": mean,
        "span": span,
        "sharp": var,
        "bytes": size,
        "aspect": width / height if height else 0,
    }


def check_image(path, lines=None):
    path = Path(path)
    if not path.is_file():
        return f"ملف المصغّرة غير موجود: {path}"
    data = metrics(path)
    if data["width"] < MIN_WIDTH or data["height"] < MIN_HEIGHT:
        return (
            f"دقة المصغّرة {data['width']}×{data['height']} دون الحدّ "
            f"{MIN_WIDTH}×{MIN_HEIGHT}"
        )
    if abs(data["aspect"] - ASPECT) > ASPECT_TOL:
        return f"نسبة المصغّرة {data['aspect']:.3f} ليست 16:9"
    if data["bytes"] > MAX_BYTES:
        return f"حجم المصغّرة {data['bytes']} يتجاوز 2 ميغابايت"
    if data["mean"] < MIN_MEAN:
        return f"سطوع المصغّرة {data['mean']:.1f} دون العتبة {MIN_MEAN:.0f}"
    if data["span"] < MIN_SPAN:
        return f"تباين المصغّرة {data['span']:.1f} دون العتبة {MIN_SPAN:.0f}"
    if data["sharp"] < MIN_SHARP:
        return f"حدّة المصغّرة {data['sharp']:.1f} دون العتبة {MIN_SHARP:.0f}"
    if lines is not None:
        n = word_count(lines)
        if n == 0:
            return "نص المصغّرة فارغ"
        if n > MAX_WORDS:
            return f"كلمات نص المصغّرة {n} تتجاوز {MAX_WORDS}"
    return None


def _load_review(root):
    path = Path(root) / REVIEW_NAME
    if not path.is_file():
        raise ValueError("غياب ملف الفحص البصري المسجّل: " + REVIEW_NAME)
    data = json.loads(path.read_text(encoding="utf-8"))
    items = data.get("items")
    if not isinstance(items, list) or not items:
        raise ValueError("ملف الفحص البصري بلا عناصر")
    if not str(data.get("inspector") or "").strip() or not str(data.get("inspected_at") or "").strip():
        raise ValueError("يلزم اسم الفاحص وتاريخ الفحص البصري")
    by_file = {}
    for row in items:
        if not isinstance(row, dict) or not str(row.get("file") or "").strip():
            raise ValueError("عنصر فحص بصري بلا ملف")
        by_file[str(row["file"])] = row
    return data, by_file


def _check_visual_item(row, label):
    for key in REQUIRED_VISUAL:
        if key not in row:
            raise ValueError(f"الفحص البصري لـ{label} ينقصه الحقل {key}")
    if row.get("passed") is not True:
        raise ValueError(f"الفحص البصري رفض {label}: {row.get('notes') or 'بلا سبب'}")
    for flag in ("readable_at_160", "prohibitions_ok", "no_logo"):
        if row.get(flag) is not True:
            raise ValueError(f"الفحص البصري لـ{label} لم يثبت {flag}")
    if not str(row.get("hook") or "").strip() or not str(row.get("notes") or "").strip():
        raise ValueError(f"الفحص البصري لـ{label} بلا وصف للعنصر المشوق أو للملاحظات")
    if "shows_opponent_face" not in row or not isinstance(row.get("shows_opponent_face"), bool):
        raise ValueError(f"الفحص البصري لـ{label} ينقصه الحقل shows_opponent_face")
    if row.get("shows_opponent_face") is True:
        if row.get("opponent_face_not_dignified_muslim") is not True:
            raise ValueError(
                f"الفحص البصري لـ{label} لم يثبت أن وجه الخصم لا يبدو بملامح مسلم وقور"
            )


def check_project(root):
    root = Path(root)
    thumbs_path = root / "thumbs.json"
    if not thumbs_path.is_file():
        raise ValueError("غياب thumbs.json")
    meta = json.loads(thumbs_path.read_text(encoding="utf-8"))
    thumbs = meta.get("thumbs")
    if not isinstance(thumbs, list) or len(thumbs) < 2:
        raise ValueError("يلزم تصوران للمصغّرة على الأقل")
    title = meta.get("title")
    if isinstance(title, str) and title.strip() and len(title.strip()) > MAX_TITLE:
        raise ValueError(f"العنوان {len(title.strip())} حرفًا يتجاوز {MAX_TITLE}")
    _, by_file = _load_review(root)
    errors = []
    for thumb in thumbs:
        file = str(thumb.get("file") or "").strip()
        if not file:
            errors.append("مصغّرة بلا مسار ملف")
            continue
        lines = thumb.get("text") or []
        if isinstance(lines, str):
            lines = [lines]
        visual = by_file.get(file)
        if visual is None:
            errors.append("غياب فحص بصري للمصغّرة " + file)
            continue
        try:
            _check_visual_item(visual, file)
        except ValueError as exc:
            errors.append(str(exc))
            continue
        err = check_image(root / file, lines)
        if err:
            errors.append(file + ": " + err)
    if errors:
        raise ValueError("؛ ".join(errors))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", nargs="?", type=Path)
    parser.add_argument("--image", type=Path)
    parser.add_argument("--text", action="append", default=[])
    args = parser.parse_args(argv)
    try:
        if args.image:
            err = check_image(args.image, args.text or None)
            if err:
                raise ValueError(err)
            print("نجحت المصغّرة:", args.image)
        elif args.project:
            check_project(args.project)
            print("نجح حارس المصغّرات:", args.project)
        else:
            parser.error("عيّن مجلد الحلقة أو --image")
    except (OSError, ValueError, TypeError, KeyError, json.JSONDecodeError) as error:
        parser.exit(1, f"توقّف حارس المصغّرات: {error}\n")


if __name__ == "__main__":
    main()
