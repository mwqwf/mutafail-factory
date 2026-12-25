# -*- coding: utf-8 -*-
"""مقطعا الغوص d02a وd02i، تحريكاً برمجياً: أخرج جروك يدي الفرس من الأرض في محاولاته الأربع.

الفرس واقفة، ثم تنشق القشرة تحت يديها فتغوصان إلى الركبتين: القشرة تتطاير بقوس وتستقر، والغبار يثور، والرأس يرتفع وينخفض.

    python3 ops/research/ajaib4/sink_motion.py <h8.png: قصاصة الفرس ×8> <h4.png> <g2.png: أرض d02a ×2> <مجلد المقاطع> [d02a d02i] [--still ثانية …]
"""
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sink  # noqa: E402

FPS, W, H = 25, 1080, 1920
rng = np.random.default_rng(11)
smooth = lambda x: (lambda v: v * v * (3 - 2 * v))(np.clip(x, 0, 1))  # noqa: E731


def horse(h8, h4):
    """الفرس وقناعها ×8 مع إتمام اليدين إلى الحافرين (كانتا محجوبتين بالكثيب)."""
    im = cv2.imread(h8)
    small = cv2.imread(h4)
    a = sink.matte(small, fade=False).astype(np.float32) / 255
    hh, ww = small.shape[:2]
    leg = np.zeros((hh, ww), np.uint8)
    img4 = small.copy()
    for cx, top, foot in ((375, 570, 768), (454, 612, 782)):
        k = foot - top
        prof = [(0, 20), (.18, 17), (.30, 18), (.40, 13), (.66, 10), (.80, 13), (.87, 11), (1, 19)]      # الساعد فالركبة فالوظيف فالرسغ فالحافر
        L = [[cx - w - 2 * u, top + u * k] for u, w in prof]
        R = [[cx + w - 2 * u, top + u * k] for u, w in prof]
        cv2.fillPoly(leg, [np.array(L + R[::-1]).round().astype(int)], 255, cv2.LINE_AA)
    lm = cv2.GaussianBlur(leg, (0, 0), 1.2).astype(np.float32) / 255
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    local = np.where(xx < 415, 375, 454)
    shade = 1.0 + .55 * np.clip((xx - local) / 16, -1, 1)                                              # الشمس يميناً: حدّ مضيء
    col = np.stack([14 * shade, 19 * shade, 30 * shade], 2)
    own = np.clip((np.where(xx < 415, 585 + (xx - 355) * .5, 622 + (xx - 433) * .4) - yy) / 14, 0, 1)      # حيث الأصل ظاهر يبقى الأصل
    zone = (xx < 500) & (yy > 480)
    a = np.where(zone, np.maximum(a * own, lm * (yy > 560)), a)
    use = np.where(zone, 1 - own, 0) * (lm > 0)
    big = lambda m: cv2.resize(m, (ww * 2, hh * 2), interpolation=cv2.INTER_LINEAR)  # noqa: E731
    im = sink.blend(im.astype(np.float32), big(col.astype(np.float32)), big(use.astype(np.float32)))
    im = np.clip((im - 6) * 1.12, 0, 255)
    return im.astype(np.uint8), big(a.astype(np.float32)), img4


def sprite(s, tex):
    """كتلة قشرة (صورة، قناع) بحجم s: وجه مضاء وجانب داكن مائل."""
    n = int(4 * s) + 6
    c = n / 2
    ang = np.sort(rng.random(rng.integers(5, 9)) * 6.283)
    top = np.stack([c + s * np.cos(ang) * rng.uniform(.7, 1.1, len(ang)), c + s * .5 * np.sin(ang) + s * .16 * np.cos(ang + rng.random() * 6)], 1)
    top = cv2.convexHull(top.astype(np.float32))[:, 0]
    low = top.mean(0) + (top - top.mean(0)) * rng.uniform(.65, .85, (len(top), 1)) + [rng.uniform(-.12, .12) * s, s * rng.uniform(.25, .5)]

    def mask(p):
        m = np.zeros((n, n), np.uint8)
        cv2.fillConvexPoly(m, np.round(cv2.convexHull(p.astype(np.float32)) * 8).astype(np.int32), 255, cv2.LINE_AA, 3)
        return cv2.GaussianBlur(m, (0, 0), .8).astype(np.float32) / 255
    k = min(500, tex.shape[0] - 2)
    y, x = rng.integers(0, tex.shape[0] - k), rng.integers(0, tex.shape[1] - k)
    t = cv2.resize(tex[y:y + k, x:x + k], (n, n), interpolation=cv2.INTER_AREA)
    mt = mask(top)
    return sink.blend(t * .33, np.clip(t * rng.uniform(.95, 1.35), 0, 255), mt), np.maximum(mask(np.concatenate([top, low.astype(np.float32)])), mt)


def paste(img, sp, x, y, k=1.0):
    s, a = sp
    n = a.shape[0]
    x0, y0 = int(round(x - n / 2)), int(round(y - n / 2))
    ax, ay, bx, by = max(0, x0), max(0, y0), min(img.shape[1], x0 + n), min(img.shape[0], y0 + n)
    if bx > ax and by > ay:
        m = (a[ay - y0:by - y0, ax - x0:bx - x0] * k)[..., None]
        img[ay:by, ax:bx] = img[ay:by, ax:bx] * (1 - m) + s[ay - y0:by - y0, ax - x0:bx - x0] * m


PUFFS = []
for _ in range(7):
    yy, xx = np.mgrid[-1:1:96j, -1:1:96j].astype(np.float32)
    n = sum(cv2.resize(rng.random((c, c)).astype(np.float32), (96, 96), interpolation=cv2.INTER_CUBIC) / 2 ** i for i, c in enumerate((4, 8, 16))) / 1.75
    PUFFS.append(np.clip(1 - np.hypot(xx, yy), 0, 1) ** 1.1 * np.clip((n - .30) * 2.6, 0, 1))


def dust(img, puffs, t, k=1.0):
    """غبار بربع المقاس: كل نفثة تكبر وتبطؤ وتتلاشى مع الريح إلى اليسار."""
    q = 4
    acc = np.zeros((H // q, W // q), np.float32)
    lit = np.zeros_like(acc)
    for born, life, x, y, vx, vy, r, p, v in puffs:
        u = t - born
        if not 0 <= u < life:
            continue
        drag = (1 - np.exp(-2.6 * u)) / 2.6
        cx, cy, rad = (x + vx * drag - 60 * u) / q, (y + vy * drag) / q, r * (.45 + 1.9 * (1 - np.exp(-1.8 * u))) / q
        n = max(4, int(2 * rad))
        s = cv2.resize(PUFFS[v], (n, n), interpolation=cv2.INTER_LINEAR) * p * min(1, u / .08) * (1 - u / life) ** 1.3
        x0, y0 = int(cx - rad), int(cy - rad)
        ax, ay, bx, by = max(0, x0), max(0, y0), min(acc.shape[1], x0 + n), min(acc.shape[0], y0 + n)
        if bx > ax and by > ay:
            m = s[ay - y0:by - y0, ax - x0:bx - x0]
            acc[ay:by, ax:bx] += (1 - acc[ay:by, ax:bx]) * m
            lit[ay:by, ax:bx] = lit[ay:by, ax:bx] * (1 - m) + m * np.linspace(1.15, .62, by - ay)[:, None]
    a = cv2.resize(acc, (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)[..., None] * k
    li = cv2.resize(lit / np.maximum(acc, 1e-3), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return img * (1 - a) + np.array([92, 146, 205], np.float32) * li * a


def make(name, HI, A, ground, out, stills=()):
    close = name == "d02i"
    scale, fore_end, dur = (.98 if close else .555), ((585, 1210) if close else (483, 1245)), (3.0 if close else 6.0)   # المقياس على ×8
    g = ground.astype(np.float32)
    tex = g[1100:]
    fore, hind = np.array((810, 1220)), np.array((1484, 1530))
    th1 = 17 if not close else 18
    rot = lambda d: np.deg2rad(d)  # noqa: E731

    def place(d):
        c, s = np.cos(rot(d)) * scale, np.sin(rot(d)) * scale
        return np.array([[c, s, 0], [-s, c, 0]], np.float32)
    R1 = place(th1)
    anchor = np.array(fore_end) - R1[:, :2] @ (fore - hind)                          # الحافر الخلفي ثابت على الأرض طوال المشهد
    pit = (fore_end[0], fore_end[1] + 14 * scale / .555)
    S = scale / .555 * 1.5 * .74
    RX, RY = 215 * S, 74 * S
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rad, an = np.hypot((yy - pit[1]) / RY, (xx - pit[0]) / RX), np.arctan2((yy - pit[1]) / RY, (xx - pit[0]) / RX)
    ph = rng.random(9) * 6.28
    edge = 1 + sum(.10 / k ** .4 * np.sin((k + 1) * an + ph[k - 1]) for k in range(1, 9))
    sh = np.zeros((H, W), np.float32)
    mid = ((pit[0] + anchor[0]) / 2 - 40 * S, (pit[1] + anchor[1]) / 2 + 10 * S)
    cv2.ellipse(sh, (int(mid[0]), int(mid[1])), (int(330 * S), int(48 * S)), 0, 0, 360, 1, -1)
    for q in ((1400, 1504), (1556, 1576)):
        p = anchor + R1[:, :2] @ (np.array(q) - hind)
        cv2.ellipse(sh, (int(p[0]), int(p[1])), (int(36 * S), int(10 * S)), 0, 0, 360, 1.4, -1)
    g *= (1 - .55 * cv2.GaussianBlur(sh, (0, 0), 16 * S).clip(0, 1))[..., None]
    chunks = []
    for _ in range(90 if not close else 70):
        t = rng.random() * 6.283
        far = rng.uniform(.88, 1.75) if rng.random() < .8 else rng.uniform(1.6, 2.6)
        near = 1.0 + .35 * np.sin(t)
        size = rng.uniform(.06, .23) * RX * (1.35 - .35 * far) * near
        chunks.append(dict(x=pit[0] + RX * far * np.cos(t), y=pit[1] + RY * far * np.sin(t), s=sprite(max(4, size), tex), born=rng.uniform(.30, .62) + .10 * far,
                           fly=rng.uniform(.28, .75), up=rng.uniform(60, 330) * S * (1.2 - .25 * far), fx=pit[0] + RX * .5 * np.cos(t), fy=pit[1] + RY * .5 * np.sin(t)))
    chunks.sort(key=lambda c: c["y"])
    t0 = 0.0 if not close else -.25                                                      # القريبة تبدأ والأرض تنهار فعلاً
    back, front = [], []
    for k, dst, n in ((1, back, 90), (0, front, 80)):
        for i in range(n):
            b = rng.uniform(.38, .95) if i < n * .6 else (rng.uniform(1.75, 2.1) if i < n * .8 else rng.uniform(.9, 5))
            a = rng.random() * 6.283
            dst.append((b, rng.uniform(1.2, 2.6), pit[0] + RX * rng.uniform(.1, 1.1) * np.cos(a), pit[1] + RY * (rng.uniform(-.7, .1) if k else rng.uniform(.4, 1.1)),
                        rng.normal(0, 420) * S, -rng.uniform(150, 760 if k else 420) * S, rng.uniform(60, 170) * S, rng.uniform(.25, .6 if k else .42), rng.integers(7)))
    # الرأس والذيل: دوران موضعي بأوزان ملساء على صورة ×8
    hy, hx = np.mgrid[0:HI.shape[0], 0:HI.shape[1]].astype(np.float32)
    wh = smooth((700 - hx + .25 * (hy - 500)) / 420) * smooth((960 - hy) / 220)
    wt = smooth((hx - 1480) / 60) * smooth((hy - 640) / 500)

    def frame(t):
        t = t - t0
        d = .80 * smooth((t - .42) / .42) ** 1.6 + .20 * smooth((t - 1.80) / .22)              # هبوطان: المفاجأة ثم الثانية
        jolt = lambda a, w, q: np.exp(-(t - a) * w) * np.sin((t - a) * q) if t > a else 0.0  # noqa: E731
        ang = th1 * d + 1.5 * jolt(.86, 4, 17) + 1.0 * jolt(2.02, 4, 15) + (.35 * np.sin(t * 2.1) if t > 1 else 0)
        nod = 7 * smooth((t - .5) / .3) * np.exp(-max(0, t - .8) * 1.6) - 6 * jolt(1.0, 1.5, 5.2) + 2.0 * np.sin(t * 1.5)
        M = place(ang)
        M[:, 2] = anchor - M[:, :2] @ hind
        px, py, r = 640, 640, np.deg2rad(nod) * wh
        c, s = np.cos(r), np.sin(r)
        mx, my = px + (hx - px) * c - (hy - py) * s, py + (hx - px) * s + (hy - py) * c
        mx = mx + wt * 16 * np.sin(t * 3 + hy / 260)
        mx, my = mx.astype(np.float32), my.astype(np.float32)
        hi = cv2.remap(HI, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        al = cv2.remap(A, mx, my, cv2.INTER_LINEAR)
        fl = cv2.INTER_AREA if scale < .8 else cv2.INTER_LINEAR
        hs = cv2.warpAffine(cv2.GaussianBlur(hi, (0, 0), .7) if scale < .7 else hi, M, (W, H), flags=fl, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        ha = cv2.warpAffine(al, M, (W, H), flags=cv2.INTER_LINEAR)
        fore_only = cv2.warpAffine(((hx < 1000) & (hy > 960)).astype(np.float32), M, (W, H))
        lip = pit[1] + RY * (.04 - .26 * d)
        ha = ha * (1 - fore_only * smooth((yy - lip) / (30 * S)) * smooth((t - .40) / .10))
        grow = 1.12 * smooth((t - .36) / .40) ** .7
        pitm = np.clip((edge * grow - rad) * 8, 0, 1) if grow > .02 else np.zeros_like(rad)
        rim = np.clip(1.7 * grow - rad, 0, 1) * (1 - pitm) * .55
        img = g * (1 - pitm * (.86 + .06 * smooth((yy - pit[1] + RY) / RY)))[..., None] * (1 - rim * .6)[..., None]

        def debris(rear):
            for q in chunks:
                if (q["y"] < pit[1] + RY * .30) != rear or t < q["born"]:
                    continue
                u = (t - q["born"]) / q["fly"]
                if u < 1:
                    paste(img, q["s"], q["fx"] + (q["x"] - q["fx"]) * u, q["fy"] + (q["y"] - q["fy"]) * u - q["up"] * 4 * u * (1 - u))
                else:
                    paste(img, q["s"], q["x"], q["y"])
        debris(True)
        img = dust(img, back, t, .95)
        img = img * (1 - ha[..., None]) + hs * ha[..., None]
        debris(False)
        img = dust(img, front, t, .9)
        hit = 1.0 * (np.exp(-(t - .84) * 5) if t > .84 else 0) + .6 * (np.exp(-(t - 2.0) * 6) if t > 2 else 0) + .25 * smooth((t - .25) / .2) * (t < .84)
        z = 1.035 + (.012 if close else .018) * t
        cx, cy = pit[0] * .5 + W * .25, pit[1] * .6 + H * .2
        C = np.float32([[z, 0, cx - z * cx + 13 * hit * np.sin(t * 71)], [0, z, cy - z * cy + 17 * hit * np.sin(t * 59 + 1)]])
        return cv2.warpAffine(np.clip(img, 0, 255).astype(np.uint8), C, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    if stills:
        cv2.imwrite(f"{out}/{name}_stills.jpg", np.hstack([cv2.resize(frame(s), (360, 640), interpolation=cv2.INTER_AREA) for s in stills]))
        return
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", f"{out}/{name}.mp4"], stdin=subprocess.PIPE)
    for i in range(int(dur * FPS) + 2):
        ff.stdin.write(cv2.cvtColor(frame(i / FPS), cv2.COLOR_BGR2RGB).tobytes())
    ff.stdin.close()
    assert ff.wait() == 0


def wall(image, out):
    """d01n: اقتراب من صف الظهور إلى الجبل، وغبار يثور بينه وبين الجيش (جروك يبدّل الجيش البعيد)."""
    im = cv2.resize(cv2.imread(image), (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    row = np.clip((np.mgrid[0:H, 0:W][0] - 925) / 26, 0, 1).astype(np.float32)[..., None]                  # صف المسلمين وما دونه أمام الغبار
    far = [(rng.uniform(-1.2, 1.3), rng.uniform(1.6, 2.8), rng.uniform(-60, W + 200), rng.uniform(850, 960), rng.normal(-60, 90), -rng.uniform(40, 190),
            rng.uniform(110, 230), rng.uniform(.22, .5), rng.integers(7)) for _ in range(90)]
    low = [(rng.uniform(-1, 1.4), rng.uniform(1.2, 2.2), rng.uniform(0, W + 200), rng.uniform(1230, 1290), rng.normal(-90, 90), -rng.uniform(10, 70),
            rng.uniform(70, 150), rng.uniform(.12, .3), rng.integers(7)) for _ in range(50)]
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", f"{out}/d01n.mp4"], stdin=subprocess.PIPE)
    for i in range(50):
        t = i / FPS
        f = dust(im, far, t, .8)
        f = dust(f * (1 - row) + im * row, low, t, .8)
        z = 1.02 + .075 * smooth(t / 2.6 + .12)
        C = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, 1060 * (1 - z)]])
        ff.stdin.write(cv2.cvtColor(cv2.warpAffine(np.clip(f, 0, 255).astype(np.uint8), C, (W, H), flags=cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB).tobytes())
    ff.stdin.close()
    assert ff.wait() == 0


def main(argv):
    if argv[0] == "wall":
        return wall(argv[1], argv[2])
    stills = [float(x) for x in argv[argv.index("--still") + 1:]] if "--still" in argv else []
    argv = argv[:argv.index("--still")] if stills else argv
    HI, A, _ = horse(argv[0], argv[1])
    g = cv2.imread(argv[2])
    for name in argv[4:] or ["d02a", "d02i"]:
        gr = cv2.resize(g, (W, H), interpolation=cv2.INTER_AREA) if name == "d02a" else cv2.resize(g[1000:2000, 330:892], (W, H), interpolation=cv2.INTER_CUBIC)
        make(name, HI, A, gr, argv[3], stills)


if __name__ == "__main__":
    main(sys.argv[1:])
