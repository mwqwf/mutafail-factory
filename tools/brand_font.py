# -*- coding: utf-8 -*-
"""خط الكتابة على الريلز بأوزانه الثلاثة — أمر المالك 2027-01-01: «خط ثمانية بمختلف أوزانها: الرقيق للكتابات الكثيرة والطويلة،
والوسط للكابشن، والسميك للعناوين وما إلى ذلك». لكل ريل، بأي أداة صُنعت صوره.

    from brand_font import font      # font("title" | "caption" | "long", المقاس)
    python3 tools/brand_font.py      # يطبع الخط المستعمل فعلاً

رخصة ثمانية (font.thmanyah.com/licenses) تمنع رفع ملفاته أو مشاركتها، فلا تُودَع في أي مستودع: تُقرأ من THMANYAH_DIR،
أو من مجلد ملفات المشروع الخاص. وإن غابت فخط بلكس العربي (IBM Plex Sans Arabic، رخصته مفتوحة) بالأوزان نفسها، ويُطبع تنبيه.
"""
from __future__ import annotations

import functools
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEIGHT = {"long": "Light", "caption": "Medium", "title": "Bold"}
PLACES = [os.environ.get("THMANYAH_DIR", ""), "/mnt/project-files/fonts/thmanyah"]


@functools.lru_cache(maxsize=None)
def path(role: str) -> tuple[str, bool]:
    """(الملف، أهو ثمانية). خط الشاشات (Sans) أولاً، ثم أي عائلة من ثمانية بالوزن نفسه."""
    w = WEIGHT[role].lower()
    for d in filter(None, PLACES):
        fs = [f for f in sorted(Path(d).rglob("*.otf")) if f.stem.lower().replace(" ", "").endswith(w)] if Path(d).is_dir() else []
        if fs:
            return str(min(fs, key=lambda f: ("sans" not in f.stem.lower(), f.name))), True
    return str(ROOT / "assets" / "fonts" / f"IBMPlexSansArabic-{WEIGHT[role]}.ttf"), False


@functools.lru_cache(maxsize=None)
def font(role: str, size: int):
    from PIL import ImageFont
    return ImageFont.truetype(path(role)[0], size, layout_engine=ImageFont.Layout.RAQM)


def note() -> str:
    if all(path(r)[1] for r in WEIGHT):
        return "✅ الخط: ثمانية بأوزانه الثلاثة"
    return "⚠️ الخط: بلكس العربي بدلاً من ثمانية؛ ضع ملفات ثمانية في " + PLACES[1]


if __name__ == "__main__":
    print(note(), *(f"{r}: {path(r)[0]}" for r in WEIGHT), sep="\n")
    sys.exit(0)
