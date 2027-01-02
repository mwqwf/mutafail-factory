# -*- coding: utf-8 -*-
"""تنقيح أربع صور بعد مراجعتها بالعين (2026-12-30)، بالقص والتلوين فقط بلا توليد، قبل التكبير.

    python3 ops/research/ajaib5/retouch.py <مجلد فيه raw/>
e02k: فانوس زجاجي حديث الصنع خارج عصر القصة ← يُقص. e02f: متفرجون يديرون ظهورهم للأسد ← يُقص أعلى الصورة.
e01f وe01k: عمائم بيضاء على ركاب متنكرين بزي العدو ← تُعتَّم إلى قلنسوة بنية.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CROP = {"e02k": (172, 90, 941, 1457), "e02f": (62, 210, 879, 1662)}
CAPS = {"e01f": [(475.7, 595, 14, 11.5), (552.5, 632.5, 11.5, 9)],
        "e01k": [(470, 645.5, 14.5, 11), (390.4, 683, 12.5, 9.5), (555.4, 683, 12.5, 9.5), (333, 712, 12.5, 9.5), (612, 692, 12, 8)]}

raw = Path(sys.argv[1]) / "raw"
for n, box in CROP.items():
    Image.open(raw / f"{n}.jpg").convert("RGB").crop(box).save(raw / f"{n}.jpg", quality=97, subsampling=0)
for n, caps in CAPS.items():
    a = np.asarray(Image.open(raw / f"{n}.jpg").convert("RGB")).astype(float)
    y, x = np.mgrid[:a.shape[0], :a.shape[1]]
    for cx, cy, rx, ry in caps:
        m = np.clip((1.08 - np.hypot((x - cx) / rx, (y - cy) / ry)) / 0.16, 0, 1)
        m *= np.clip((a.mean(2) - 60) / 50, 0, 1)
        a = a * (1 - m[..., None]) + a * [.40, .30, .23] * m[..., None]
    Image.fromarray(a.clip(0, 255).astype("uint8")).save(raw / f"{n}.jpg", quality=97, subsampling=0)
