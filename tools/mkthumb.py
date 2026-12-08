# -*- coding: utf-8 -*-
"""المصغّرة 1920×1080 على وصفة الناجحات: نص أصفر كبير، بلا تعتيم ولا شعار.

الاستعمال: python mkthumb.py <bg.jpg> <out.jpg> "السطر الأول" ["السطر الثاني"]

أمر المالك 2026-12-03: صافية واضحة قوية، نص قصير جدًا (حتى أربع كلمات)،
بلا شعار في الزاوية وبلا شريط تعتيم. الكتابة تُركَّب هنا بعد tools/text_gate.py،
لا داخل صورة التوليد، وبلا تشكيل.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import envpaths
from envpaths import ar
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import text_gate
import thumbnail_guard

W, H = 1920, 1080
YELLOW = (255, 242, 0)
STROKE = 14
MAX_WORDS = 4


def kufi_black(size):
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(root, "assets", "fonts", "NotoKufiArabic[wght].ttf")
    if not os.path.isfile(path):
        path = envpaths.font(bold=True)
    font = envpaths.arfont(size, path=path)  # bidicheck: لا استدعاء مباشر لـImageFont.truetype
    try:
        font.set_variation_by_axes([900])
    except OSError:
        pass
    return font


def _lines_from_args(args):
    if len(args) < 4:
        raise SystemExit("الاستعمال: python mkthumb.py <bg.jpg> <out.jpg> \"سطر\" [\"سطر\"]")
    if len(args) > 5:
        raise SystemExit("لا يُقبل شريط أحمر ولا شعار ولا سطر ثالث — أربع كلمات على سطرين كحد أقصى")
    bg, out, line1 = args[1], args[2], args[3]
    line2 = args[4] if len(args) > 4 else ""
    if line2.strip() in {"", " "}:
        line2 = ""
    return bg, out, [ln for ln in (line1, line2) if ln.strip()]


def pick_side(im):
    w, h = im.size
    top = im.crop((0, 0, w, int(h * 0.60))).convert("L")
    left = top.crop((0, 0, w // 3, top.size[1]))
    right = top.crop((2 * w // 3, 0, w, top.size[1]))
    def mean(img):
        hist = img.histogram()
        total = sum(hist) or 1
        return sum(i * c for i, c in enumerate(hist)) / total
    return "left" if mean(left) >= mean(right) else "right"


def fit_font(draw, text, start, max_w):
    size = start
    while size > 40:
        font = kufi_black(size)
        if draw.textlength(ar(text), font=font) <= max_w:
            return font
        size -= 4
    return kufi_black(40)


def compose(bg_path, out_path, lines, side=None, top=None, max_width=None, start_size=168):
    lines = [ln.strip() for ln in lines if str(ln).strip()]
    if not lines:
        raise ValueError("نص المصغّرة فارغ")
    if thumbnail_guard.word_count(lines) > MAX_WORDS:
        raise ValueError("نص المصغّرة يتجاوز أربع كلمات")
    pairs = [(f"thumb:L{i}", ln) for i, ln in enumerate(lines, 1)]
    if text_gate.check_lines(pairs, require_tashkeel=False):
        raise ValueError("بوّابة النص رفضت كتابة المصغّرة")

    im = Image.open(bg_path).convert("RGB")
    # غطِّ الإطار 16:9 ثم أنعش إلى 1920×1080 بلا تعتيم
    src_ratio = im.width / im.height
    if src_ratio > W / H:
        new_w = int(im.height * W / H)
        x = (im.width - new_w) // 2
        im = im.crop((x, 0, x + new_w, im.height))
    else:
        new_h = int(im.width * H / W)
        y = (im.height - new_h) // 2
        im = im.crop((0, y, im.width, y + new_h))
    if im.size != (W, H):
        im = im.resize((W, H), Image.Resampling.LANCZOS)
        im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=70, threshold=3))

    side = side or pick_side(im)
    d = ImageDraw.Draw(im)
    max_w = int(max_width if max_width is not None else W * 0.44)
    fonts = [fit_font(d, ln, start_size if i == 0 else max(120, start_size - 18), max_w) for i, ln in enumerate(lines)]
    heights = []
    for ln, font in zip(lines, fonts):
        box = d.textbbox((0, 0), ar(ln), font=font, stroke_width=STROKE)
        heights.append(box[3] - box[1])
    gap = 18
    total_h = sum(heights) + gap * (len(lines) - 1)
    margin_x = 72
    if top is None:
        y = max(64, int(H * 0.10))
        if y + total_h > int(H * 0.78):
            y = max(40, int((H - total_h) * 0.12))
    else:
        y = int(top)

    for ln, font, h in zip(lines, fonts, heights):
        t = ar(ln)
        width = d.textlength(t, font=font)
        x = margin_x if side == "left" else W - margin_x - width
        d.text((x, y), t, font=font, fill=YELLOW, stroke_width=STROKE, stroke_fill=(0, 0, 0))
        y += h + gap

    quality = 93
    im.save(out_path, quality=quality, subsampling=0)
    while Path_size(out_path) > thumbnail_guard.MAX_BYTES and quality > 70:
        quality -= 4
        im.save(out_path, quality=quality, subsampling=0)
    return out_path


def Path_size(path):
    return os.path.getsize(path)


def main(argv=None):
    argv = list(sys.argv if argv is None else argv)
    try:
        bg, out, lines = _lines_from_args(argv)
        compose(bg, out, lines)
        print("saved", out)
    except (OSError, ValueError) as error:
        raise SystemExit(f"توقّف تركيب المصغّرة: {error}") from error


if __name__ == "__main__":
    main()
