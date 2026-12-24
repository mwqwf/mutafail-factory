# -*- coding: utf-8 -*-
"""تصيير لقطات «مدار» بقياس 1920×1080 وبطول اللقطة الفعلي.

حارس 4K يرفض مقطعاً مصدرياً دون 1080، وواجهة مدار لا تعرض إلا 1280×720. محرّكه يقبل أي قياس، غير أن بوّابة
حضور العنصر معايَرة على 1280×720؛ فيُحسب القناع على ذلك القياس نفسه ثم يُمدّ إلى اللوحة، ويبقى حكم حارس مدار كما هو.
والمدة تأتي من طول اللقطة (حتى 14 ث، حدّ مدار) فلا تحتاج اللقطة الطويلة إلى تكملة.

الاستعمال: python tools/madar_1080.py MADAR_DIR IMAGE OUT.mp4 --desc "…" [--duration ث] [--element cloth|fire…]
           [--absent-element heuristic] [--region س0,ص0,س1,ص1]…
--region يحصر العنصر المتحرك في مستطيل بنسب الصورة (يتكرر)، كي لا يلتقط قناع اللهب سماء الغروب.
خروج 1 إن لم يكن حكم الحارس pass أو غاب العنصر عن الصورة.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

CALIBRATED = (1280, 720)
SIZE = (1920, 1080)
MAX_S = 14.0


def limit(mask, regions):
    """يصفّر القناع خارج المستطيلات (نسب من العرض والارتفاع)."""
    import numpy as np
    h, w = mask.shape[:2]
    keep = np.zeros((h, w), dtype=bool)
    for x0, y0, x1, y1 in regions:
        keep[int(y0 * h):int(round(y1 * h)), int(x0 * w):int(round(x1 * w))] = True
    out = mask.copy()
    out[~keep] = 0
    return out


def parse_region(text):
    box = tuple(float(v) for v in text.split(","))
    if len(box) != 4 or not (0 <= box[0] < box[2] <= 1 and 0 <= box[1] < box[3] <= 1):
        raise argparse.ArgumentTypeError("المستطيل أربع نسب بين 0 و1: س0,ص0,س1,ص1")
    return box


def patch(m, regions=None):
    """يجعل حساب القناع على القياس المعايَر، ثم يمدّه بأقرب جار إلى قياس اللوحة."""
    import cv2
    import numpy as np
    from PIL import Image
    inner = m.acquire_mask

    def acquire(image, *a, **k):
        h, w = image.shape[:2]
        small = np.asarray(Image.fromarray(np.asarray(image)).resize(CALIBRATED, Image.LANCZOS))
        res = inner(small, *a, **k)
        mask = np.asarray(res.mask)
        if regions:
            mask = limit(mask, regions)
        res.mask = cv2.resize(mask.astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST).astype(mask.dtype)
        return res

    m.acquire_mask = acquire


def render(madar_dir, image, out, desc, duration=6.0, element=None, absent=None, seed=7, regions=None) -> dict:
    sys.path.insert(0, str(Path(madar_dir) / "madar-i2v"))
    import madar_auto as m
    patch(m, regions)
    kw = {"absent_element": absent} if absent else {}
    out = Path(out)
    return m.run_pipeline(str(image), desc, str(out), size=SIZE, duration_s=min(MAX_S, max(3.0, duration)), fps=24,
                          element=element, seed=seed, receipt_path=str(out.with_suffix(".receipt.json")),
                          contact_sheet_path=str(out.with_suffix(".contact.png")), **kw)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("madar"); ap.add_argument("image"); ap.add_argument("out")
    ap.add_argument("--desc", required=True); ap.add_argument("--duration", type=float, default=6.0)
    ap.add_argument("--element"); ap.add_argument("--absent-element"); ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--region", type=parse_region, action="append")
    a = ap.parse_args(argv)
    r = render(a.madar, a.image, a.out, a.desc, a.duration, a.element, a.absent_element, a.seed, a.region)
    v = r["guard"].get("verdict")
    camera_only = bool(r["params"].get("camera_only"))
    print("%s · الحارس %s · القناع %s٪%s" % (Path(a.out).name, v, r["mask"]["coverage_pct"], " · كاميرا فقط" if camera_only else ""))
    return 0 if v == "pass" and not camera_only else 1


if __name__ == "__main__":
    sys.exit(main())
