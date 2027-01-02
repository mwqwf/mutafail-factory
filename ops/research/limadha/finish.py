# -*- coding: utf-8 -*-
"""من إطارات اللقطات إلى مقاطع التجميع: مدة اللقطة من الصوت (التصيير بمدة مقدّرة يُمدّ عليها)، والإطار البيني والتدرج من mujassam1/finish.py.

    python3 finish.py WORK [لقطات…]        # يقرأ WORK/frames وWORK/audio ويكتب WORK/clips وWORK/images
"""
import importlib.util
import json
import subprocess as sp
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("finish1", HERE.parent / "mujassam1" / "finish.py")
F = importlib.util.module_from_spec(_s); _s.loader.exec_module(F)
import brand_font  # noqa: E402

M, W, H, FPS = F.M, F.W, F.H, F.FPS
# تسمية المكان على المشهد: النص، وموضعه، وكسر ظهوره واختفائه من زمن اللقطة
LABELS = {"l01c": ("القاهرة", (540, 420), .10, .95), "l02l": ("300 فارس", (540, 470), .60, 1.01), "l03c": ("قرطبة", (540, 420), .12, .95), "l04c": ("سمرقند", (540, 400), .10, .95), "l05g": ("نهر النيل", (540, 400), .10, .95)}


def label(text, size=92):
    f = brand_font.font("title", size); kw = dict(font=f, anchor="mm", direction="rtl", language="ar")
    w, h = int(f.getlength(text, direction="rtl", language="ar")) + 90, int(size * 2.1); im = Image.new("RGBA", (w, h))
    ImageDraw.Draw(im).text((w / 2, h / 2), text, fill=(0, 0, 0, 220), stroke_width=8, stroke_fill=(0, 0, 0, 220), **kw); im = im.filter(ImageFilter.GaussianBlur(8))
    ImageDraw.Draw(im).text((w / 2, h / 2), text, fill=(255, 205, 60, 255), stroke_width=3, stroke_fill=(0, 0, 0, 255), **kw); return im


def write_on(shot, big, u, D):
    if shot not in LABELS:
        return big
    text, at, a, b = LABELS[shot]; k = float(np.clip((u - a) * D / .25, 0, 1) * np.clip((b - u) * D / .20, 0, 1))
    if k <= 0:
        return big
    l = label(text); z = 1 + .25 * (1 - k) ** 2; l = l.resize((int(l.width * z), int(l.height * z))); l.putalpha(l.getchannel("A").point(lambda v: int(v * k)))
    im = Image.fromarray(big[..., ::-1]).convert("RGBA"); im.alpha_composite(l, (int(at[0] - l.width / 2), int(at[1] - l.height / 2))); return np.asarray(im.convert("RGB"))[..., ::-1]


def clip(work, shot, n):
    I = [cv2.imread(str(f)) for f in sorted((work / "frames" / shot).glob("*.png"))]; g = [cv2.cvtColor(i, cv2.COLOR_BGR2GRAY) for i in I]; dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    p = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", str(work / "clips" / (shot + ".mp4"))], stdin=sp.PIPE)
    last, flows = -1, None; m = np.mean([x.mean() for x in g[len(g) // 4::max(1, len(g) // 4)]]); gam = float(np.clip(np.log(max(m, 8) / 255) / np.log(66 / 255), 1, 1.5))
    for i in range(n):
        u = i / (n - 1); x = u * (len(I) - 1); a = min(int(x), len(I) - 2); k = x - a
        if a != last:
            cut = np.abs(g[a].astype(int) - g[a + 1]).mean() > 30      # قطع داخل اللقطة: لا إطار مولّد بين مشهدين
            flows, last = (None if cut else (dis.calc(g[a], g[a + 1], None), dis.calc(g[a + 1], g[a], None))), a
        if flows is None:
            k = float(round(k))
        big = write_on(shot, F.grade(F.between(I[a], I[a + 1], k, flows), i, gam), u, n / FPS); p.stdin.write(big.tobytes())
        if i == n // 2:
            cv2.imwrite(str(work / "images" / (shot + ".jpg")), big, [cv2.IMWRITE_JPEG_QUALITY, 90])
    p.stdin.close()
    if p.wait():
        raise SystemExit("⛔ ترميز " + shot)
    print("✅", shot, len(I), "→", n, flush=True)


def main(work, only):
    load = lambda n: json.loads((HERE / n).read_text(encoding="utf-8"))  # noqa: E731
    blocks = {b["id"]: b for b in load("blocks.json")}
    for d in ("clips", "images"):
        (work / d).mkdir(exist_ok=True)
    if "--silent" in only:                       # معاينة قبل الصوت: كل لقطة بمدتها المقدّرة
        for shot, d in load("seconds.json").items():
            if only == {"--silent"} or shot in only:
                clip(work, shot, round(d * FPS))
        return
    spans = [x for r in load("reels.json") for x in M.timeline(r, blocks, work)[0]["spans"]]
    (HERE / "spoken.json").write_text(json.dumps({k: round(e - s, 3) for k, s, e in spans}), encoding="utf-8")     # مدد اللقطات بوقفاتها، منها مواضع sfx.py
    for r in load("reels.json"):
        if (work / "audio" / (r["blocks"][0] + ".wav")).exists():
            for shot, s, e in M.timeline(r, blocks, work)[0]["spans"]:
                if not only or shot in only:
                    clip(work, shot, round((e - s) * FPS) + 3)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), set(sys.argv[2:]))
