# -*- coding: utf-8 -*-
"""فحص سطوع الصور — أمر المالك 2026-12-08: لا صورة داكنة.

وسيط النصوع (0–255) لا ينزل عن 100، وحصة الأسود المطموس (≤ 2) لا تتجاوز 30٪.
لا يُستدعى من مسار الرفع بعد؛ فحصٌ جاهز قبل أن يُربط بحارسٍ مانع.
الاستعمال: python tools/brightness_check.py IMAGE [IMAGE...]
"""
from __future__ import annotations

import sys
from pathlib import Path

MIN_MEAN = 100.0
MAX_BLACK = 0.30


def check_image(path, min_mean=MIN_MEAN, max_black=MAX_BLACK) -> list[str]:
    import numpy as np
    from PIL import Image
    g = np.asarray(Image.open(path).convert("L"), dtype="float32")
    mean = float(g.mean())
    black = float((g <= 2).mean())
    errs = []
    if mean < min_mean:
        errs.append(f"{Path(path).name}: وسيط النصوع {mean:.0f} دون {min_mean:.0f}")
    if black > max_black:
        errs.append(f"{Path(path).name}: {black:.0%} من الإطار أسود مطموس (السقف {max_black:.0%})")
    return errs


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print(__doc__)
        return 2
    bad = []
    for p in argv:
        bad += check_image(p)
    for e in bad:
        print("✗", e)
    if not bad:
        print("✅ السطوع مقبول")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
