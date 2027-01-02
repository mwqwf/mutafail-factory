# -*- coding: utf-8 -*-
"""من إطارات scenes.py إلى مقاطع التجميع: مدة كل لقطة من الصوت، وتوليد الإطار البيني بالتدفق البصري، والتوهج والتدرج والتكبير والكتابة على المجسم.

    python3 ops/research/mujassam1/finish.py WORK [لقطات…]        # يقرأ WORK/frames وWORK/audio ويكتب WORK/clips وWORK/images
"""
import json
import subprocess as sp
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
import mkreel_short as M  # noqa: E402

W, H, FPS = M.W, M.H, M.FPS
cv2.setNumThreads(1)
# توقيت الفعل على الكلمة: أزواج (كسر من زمن اللقطة على الشاشة، كسر من زمن المشهد)
WARP = {"g01d": [(0, 0), (.44, .30), (.655, .56), (.875, .84), (1, 1)], "g01h": [(0, 0), (.55, .28), (.80, .66), (1, 1)]}
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - .34 * np.clip(((xx / W - .5) ** 2 * 1.5 + (yy / H - .47) ** 2 * 1.25) ** .5 * 1.35 - .30, 0, 1) ** 1.4)[..., None]
RNG = np.random.default_rng(3)
GRAIN = [cv2.GaussianBlur(RNG.normal(0, 1, (H, W, 1)).astype(np.float32), (0, 0), .7)[..., None] * 3.2 for _ in range(6)]


def between(a, b, k, flows):
    """إطار بين a وb: كل منهما يُزاح على مسار الحركة ثم يُمزجان."""
    if k < .02 or a is b:
        return a.astype(np.float32)
    if k > .98:
        return b.astype(np.float32)
    f, g = flows
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    A = cv2.remap(a, x - f[..., 0] * k, y - f[..., 1] * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    B = cv2.remap(b, x - g[..., 0] * (1 - k), y - g[..., 1] * (1 - k), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    return A * (1 - k) + B * k


def grade(im, i, gam=1.0):
    """توهج المضيء، ثم التكبير وشحذ خفيف، ثم إظلام الأطراف وحبيبات تكسر تدرج السماء."""
    im = 255 * (np.clip(im, 0, 255) / 255) ** (1 / gam)
    lum = im.max(axis=2, keepdims=True)
    hot = im * np.clip((lum - 165) / 90, 0, 1)
    glow = cv2.GaussianBlur(hot, (0, 0), 5) * .30 + cv2.GaussianBlur(hot, (0, 0), 22) * .42
    im = 255 - (255 - im) * (255 - np.clip(glow, 0, 255)) / 255
    x = im / 255; im = 255 * (x + .32 * (x * x * (3 - 2 * x) - x))
    big = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
    big = big + .55 * (big - cv2.GaussianBlur(big, (0, 0), 1.6))
    return np.clip(big * VIG + GRAIN[i % 6], 0, 255).astype(np.uint8)


def tag(text, size, gold=False):
    f = M.font(M.KUFI, size, 800)
    w = int(f.getlength(text, direction="rtl", language="ar")) + 60; h = int(size * 1.9)
    im = Image.new("RGBA", (w, h)); kw = dict(font=f, anchor="mm", direction="rtl", language="ar")
    ImageDraw.Draw(im).text((w / 2, h / 2), text, fill=(0, 0, 0, 230), stroke_width=9, stroke_fill=(0, 0, 0, 230), **kw)
    im = im.filter(ImageFilter.GaussianBlur(7)); ImageDraw.Draw(im).text((w / 2, h / 2), text, fill=(255, 205, 60, 255) if gold else (255, 255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0, 255), **kw)
    return im


def write_on(shot, big, t, src, pts, ph):
    """تسمية أجزاء الآلة مع نطقها، ووزن الحديد فوق الميزان."""
    ease = lambda a, b: float(np.clip((t - a) / .22, 0, 1) * np.clip((b - t) / .18, 0, 1))  # noqa: E731
    if shot == "g01c" and pts:
        todo = [("plate", "صفائح الحديد", ph["g01_3"][1][1] + .5, ph["g01_3"][1][2], (300, 470)), ("wheel", "العجل", ph["g01_3"][2][1] + .1, 99, (230, 640))]
    elif shot == "g01n":
        s = ph["g01_16"][0][2] - 1.15; todo = [(None, "١٠٠ قنطار", s, s + 3.0, (540, 430))]
    else:
        return big
    im = Image.fromarray(big[..., ::-1]).convert("RGBA")
    for name, text, a, b, at in todo:
        k = ease(a, b)
        if k <= 0:
            continue
        l = tag(text, 62 if name else 128, not name)
        if not name:
            z = 1 + .35 * (1 - min(1, (t - a) / .22)) ** 2; l = l.resize((int(l.width * z), int(l.height * z)))
        lay = Image.new("RGBA", im.size)
        if name:
            p = pts[name][min(int(src), len(pts[name]) - 1)]; q = (at[0], at[1] + (46 if p[1] > at[1] else -46))
            e = (q[0] + (p[0] - q[0]) * k, q[1] + (p[1] - q[1]) * k); d = ImageDraw.Draw(lay)
            d.line([q, e], fill=(0, 0, 0, 150), width=9); d.line([q, e], fill=(255, 205, 60, 255), width=5); d.ellipse([e[0] - 11, e[1] - 11, e[0] + 11, e[1] + 11], fill=(255, 205, 60, 255), outline=(0, 0, 0, 200), width=3)
        lay.alpha_composite(l, (max(0, int(at[0] - l.width / 2)), int(at[1] - l.height / 2)))
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * k))); im = Image.alpha_composite(im, lay)
    return np.asarray(im.convert("RGB"))[..., ::-1]


def main(work, only):
    load = lambda n: json.loads((HERE / n).read_text(encoding="utf-8"))  # noqa: E731
    blocks = {b["id"]: b for b in load("blocks.json")}
    ph = {b: x["phrases"] for b, x in json.loads((work / "phrases.json").read_text(encoding="utf-8")).items()}
    (work / "clips").mkdir(exist_ok=True); (work / "images").mkdir(exist_ok=True)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    for r in load("reels.json"):
        for shot, s, e in M.timeline(r, blocks, work)[0]["spans"]:
            if only and shot not in only:
                continue
            fr = sorted((work / "frames" / shot).glob("*.png")); n = round((e - s) * FPS) + 3
            I = [cv2.imread(str(f)) for f in fr]; g = [cv2.cvtColor(i, cv2.COLOR_BGR2GRAY) for i in I]
            pf = work / "frames" / shot / "points.json"; pts = json.loads(pf.read_text())["labels"] if pf.exists() else None
            out = work / "clips" / (shot + ".mp4")
            p = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", str(out)], stdin=sp.PIPE)
            last, flows = -1, None
            m = np.mean([x.mean() for x in g[len(g) // 4::max(1, len(g) // 4)]]); gam = float(np.clip(np.log(max(m, 8) / 255) / np.log(66 / 255), 1, 1.7))   # المعتم يُرفع ليُقرأ على الهاتف
            for i in range(n):
                u = i / (n - 1)
                if shot in WARP:
                    u = float(np.interp(u, *zip(*WARP[shot])))
                x = u * (len(I) - 1); a = min(int(x), len(I) - 2); k = x - a
                if len(I) >= n - 3:                          # مصيَّرة بعدد الإطارات كاملاً: لا إطار مولّد
                    k = float(round(k))
                if a != last and .02 < k < .98:
                    flows, last = (dis.calc(g[a], g[a + 1], None), dis.calc(g[a + 1], g[a], None)), a
                big = write_on(shot, grade(between(I[a], I[a + 1], k, flows), i, gam), i / FPS, x, pts, ph)
                p.stdin.write(big.tobytes())
                if i == n // 2:
                    cv2.imwrite(str(work / "images" / (shot + ".jpg")), big, [cv2.IMWRITE_JPEG_QUALITY, 90])
            p.stdin.close()
            if p.wait():
                raise SystemExit("⛔ ترميز " + shot)
            print("✅", shot, len(I), "→", n, flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), set(sys.argv[2:]))
