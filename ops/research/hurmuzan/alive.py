# -*- coding: utf-8 -*-
"""حياة هادئة برمجية لصور لم تصلح فيها مدار (قناع فارغ، أو موج مصطنع، أو قناع على اليد لا اللهب): ماء I10 يجري، وسعف I03 يتمايل وغبار
الضوء ينساب، ولهب سراج I29 يرتعش ويخفق ضوؤه على الخشب. ⛔ لا جسم يتحرك هنا؛ الجسد لجروك وحده.

  python3 ops/research/hurmuzan/alive.py I10|I03|I29 <الصورة> <المخرج.mp4> <الثواني>
"""
import math
import subprocess as sp
import sys

import cv2
import numpy as np

W, H, FPS = 1920, 1080, 25
rng = np.random.default_rng(7)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)


def soft(m, k):
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), k)


def poly(points):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.array([[int(x * W), int(y * H)] for x, y in points])], 1)
    return m


def warp(im, dx, dy):
    return cv2.remap(im, X + dx, Y + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def water(im):
    """جريان بطورين متعاكسين (خريطة تدفق): نسيج الماء نفسه ينساب ولا تُرسم أمواج فوقه."""
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    river = poly([(.33, .69), (.60, .60), (.80, .48), (.92, .36), (.985, .27), (1, .27), (1, 1), (.62, 1), (.50, .88), (.36, .76)])
    green = ((hsv[..., 0] > 60) & (hsv[..., 0] < 105) & (hsv[..., 1] > 40)).astype(np.uint8)
    green = cv2.morphologyEx(cv2.morphologyEx(green, cv2.MORPH_OPEN, np.ones((5, 5))), cv2.MORPH_CLOSE, np.ones((25, 25)))
    canal = poly([(.055, .60), (.075, .60), (.25, 1), (.155, 1), (.075, .75)])
    a = soft(cv2.erode(river * green, np.ones((9, 9))), 5)[..., None]
    b = soft(cv2.erode(canal, np.ones((9, 9))), 5)[..., None]
    near = np.clip((Y / H - .25) / .75, .1, 1)
    fx, fy, gx, gy = -34 * near, 26 * near, 14 * near, 34 * near
    base = im.astype(np.float32)

    def frame(t):
        out = base
        for mask, ux, uy, period in ((a, fx, fy, 2.6), (b, gx, gy, 1.1)):
            acc = 0
            for p in (0, .5):
                f = (t / period + p) % 1
                acc = acc + warp(im, -ux * (f - .5), -uy * (f - .5)).astype(np.float32) * (1 - abs(2 * f - 1))
            out = out * (1 - mask) + acc * mask
        return out
    return frame


def fronds(im):
    """السعف القريب يتمايل حول أصله، وشعاع السقف يخفق خفيفاً وفيه ذرات غبار."""
    dark = soft(poly([(0, 0), (.06, .02), (.20, .34), (.17, .52), (.33, 1), (0, 1)]), 22)
    beam = soft(poly([(.41, .10), (.55, .10), (.63, .42), (.44, .42)]), 28)
    motes = np.stack([rng.uniform(.40, .64, 46) * W, rng.uniform(.06, .46, 46) * H, rng.uniform(.7, 1.7, 46), rng.uniform(0, 6.28, 46)], 1)
    base = im.astype(np.float32)

    def frame(t):
        s = math.sin(1.5 * t) + .35 * math.sin(3.7 * t + 1)
        out = warp(base, dark * (9 * s) * (.25 + Y / H), dark * (3.5 * math.sin(1.5 * t + .8)))
        out *= 1 + (beam * (.10 * math.sin(.9 * t) + .05 * math.sin(2.3 * t)))[..., None]
        glow = np.zeros((H, W), np.float32)
        for x, y, r, ph in motes:
            px = x + 14 * math.sin(.5 * t + ph) + 7 * t
            py = (y - .06 * H + 11 * t) % (.42 * H) + .06 * H
            cv2.circle(glow, (int(px * 8), int(py * 8)), int(r * 8), .5 + .4 * math.sin(1.7 * t + ph), -1, cv2.LINE_AA, 3)
        return out + (cv2.GaussianBlur(glow, (0, 0), 1.0) * beam * 120)[..., None]
    return frame


def lamp(im):
    """اللهب يميل ويطول ويقصر حول فتيله، وضوؤه يخفق على ما حوله بالإيقاع نفسه."""
    fx, base_y, tip = .530 * W, .656 * H, 122.0
    up = np.clip((base_y - Y) / tip, 0, 1.9)
    m = np.exp(-(((X - fx) / 52) ** 4)) * np.clip(up * 5, 0, 1) * np.clip((1.85 - up) / .5, 0, 1)
    glow = np.exp(-(((X - fx) / (.34 * W)) ** 2 + ((Y - .66 * H) / (.42 * H)) ** 2))
    base = im.astype(np.float32)

    def frame(t):
        n = .5 * math.sin(5.3 * t) + .3 * math.sin(9.1 * t + 1.3) + .2 * math.sin(14.7 * t + .4)
        lean = .6 * math.sin(2.1 * t) + .4 * math.sin(6.4 * t + 2)
        dx = -m * (15 * lean * up ** 1.6 + 2.5 * np.sin(9 * up - 11 * t) * up)
        dy = m * up * tip * .13 * n
        return warp(base, dx, dy) * (1 + (glow * (.075 * n - .02))[..., None])
    return frame


KIND = {"I10": (water, (.62, .55)), "I03": (fronds, (.66, .60)), "I29": (lamp, (.53, .60))}


def main(key, src, out, secs):
    im = cv2.resize(cv2.imread(src), (W, H), interpolation=cv2.INTER_AREA)
    make, (cx, cy) = KIND[key]
    frame, n = make(im), int(round(float(secs) * FPS))
    p = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-", "-an",
                  "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", out], stdin=sp.PIPE)
    for i in range(n):
        z = 1 + .07 * i / max(n - 1, 1)                     # تقدّم بطيء منتظم نحو موضع المعنى
        f = np.clip(frame(i / FPS), 0, 255).astype(np.uint8)
        M = np.float32([[z, 0, (1 - z) * cx * W], [0, z, (1 - z) * cy * H]])
        p.stdin.write(cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("⛔ تعذّر ترميز " + out)
    print("✅", out, n / FPS)


if __name__ == "__main__":
    main(*sys.argv[1:5])
