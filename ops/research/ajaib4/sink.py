# -*- coding: utf-8 -*-
"""صورتا الغوص في d02، تركيباً من صور كوديكس المقبولة وحدها (لا توليد هنا).

كوديكس عجز عنهما في 20 نسخة. فالفرس من خلفية d02f نفسها (يداها محجوبتان بكثيب إلى الركبتين)، مكبّرة ×4 بـRealESRGAN،
تُركّب على أرض d02a المتشققة: d02a لقطة واسعة، وd02i قريبة على موضع الغوص. والتحريك لجروك.

    python3 ops/research/ajaib4/sink.py <قصاصة الفرس من d02f (230x260+460+410) مكبّرة ×4> <أرض d02a.jpg> <مجلد الخرج>
"""
import sys

import cv2
import numpy as np

rng = np.random.default_rng(7)


def matte(im, fade=True):
    """قناع الفرس: مضلّع تقريبي ثم GrabCut."""
    h, w = im.shape[:2]
    m = np.full((h, w), cv2.GC_BGD, np.uint8)
    out = np.array([[118, 330], [130, 250], [135, 180], [155, 90], [190, 105], [245, 85], [265, 140], [330, 170], [405, 212], [430, 178], [460, 178], [500, 225],
                    [560, 195], [600, 230], [630, 255], [690, 252], [760, 285], [800, 330], [822, 460], [828, 680], [800, 795], [765, 790], [740, 700], [730, 640],
                    [722, 760], [680, 750], [675, 660], [610, 520], [560, 540], [478, 540], [474, 642], [428, 628], [415, 545], [398, 545], [396, 602], [350, 582], [318, 490], [285, 420],
                    [285, 400], [240, 418], [175, 365], [150, 365]])
    cv2.fillPoly(m, [out], cv2.GC_PR_FGD)
    core = cv2.erode((m == cv2.GC_PR_FGD).astype(np.uint8), np.ones((3, 3)), iterations=14)
    m[core > 0] = cv2.GC_FGD
    m[(m == cv2.GC_PR_FGD) & (im.max(2) < 75)] = cv2.GC_FGD
    cv2.grabCut(im, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    a = np.isin(m, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8)
    holes = np.zeros((h, w), np.uint8)           # السماء بين الأذنين، وداخل اللجام، وبين القائمتين الخلفيتين
    for q in ([[150, 90], [190, 100], [232, 95], [225, 128], [190, 128], [165, 165], [140, 190]], [[185, 330], [225, 290], [262, 285], [300, 375], [290, 410], [180, 420]],
              [[690, 480], [728, 560], [745, 610], [750, 800], [712, 800], [728, 640]], [[388, 535], [424, 535], [434, 650], [388, 650]]):
        cv2.fillPoly(holes, [np.array(q)], 1)
    a[(holes > 0) & (cv2.GaussianBlur(im, (0, 0), 1).max(2) > 88)] = 0
    gap = np.zeros((h, w), np.uint8)
    cv2.fillPoly(gap, [np.array([[694, 484], [712, 500], [738, 560], [748, 612], [748, 640], [728, 640], [722, 600], [700, 560]])], 1)
    a[gap > 0] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(a)
    a = (lab == 1 + st[1:, 4].argmax()).astype(np.uint8) * 255
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3))), (0, 0), 1.2).astype(np.float32)
    if not fade:
        return a.astype(np.uint8)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)           # طرفا اليدين يذوبان في ظلمة الحفرة
    deep = np.clip((582 + (xx - 350) * 60 / 124 - 6 - yy) / 46, 0, 1)
    return np.where((xx < 500) & (yy > 480), a * deep, a).astype(np.uint8)


def place(horse, alpha, size, scale, angle, pivot, at):
    """يدير الفرس حول pivot (من صورتها) ويضعه عند at من الإطار."""
    M = cv2.getRotationMatrix2D(pivot, angle, scale)
    M[:, 2] += np.array(at) - np.array(pivot)
    fl = cv2.INTER_AREA if scale < .7 else cv2.INTER_CUBIC
    return cv2.warpAffine(horse, M, size, flags=fl, borderMode=cv2.BORDER_REPLICATE), cv2.warpAffine(alpha, M, size, flags=cv2.INTER_AREA), M


def noise(h, w, cell):
    s = rng.random((h // cell + 3, w // cell + 3)).astype(np.float32)
    return cv2.resize(s, (w, h), interpolation=cv2.INTER_CUBIC)


def blend(bg, fg, a):
    a = a[..., None] if a.ndim == 2 else a
    return bg * (1 - a) + fg * a


def crater(img, c, rx, ry, tex):
    """حفرة مكسورة: جوف داكن غير منتظم، وحولها ألواح من قشرة الأرض نفسها مائلة ومرفوعة."""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    th = np.arctan2((yy - c[1]) / ry, (xx - c[0]) / rx)
    rad = np.hypot((yy - c[1]) / ry, (xx - c[0]) / rx)
    ph = rng.random(6) * 6.28
    edge = 1 + sum(.09 / (k ** .4) * np.sin((k + 2) * th + ph[k - 1]) for k in range(1, 7))
    a = np.clip((edge - rad) * 9, 0, 1)
    img = blend(img, img * .1, a)
    img = blend(img, img * .62, np.clip(1.6 - rad, 0, 1) * (1 - a) * .8)
    chunks = []
    for k in range(34):
        t = rng.random() * 6.283
        far = rng.uniform(.9, 1.5)
        x, y = c[0] + rx * far * np.cos(t), c[1] + ry * far * np.sin(t)
        chunks.append((y, x, rng.uniform(.10, .30) * rx * (1.25 - .3 * (far - .9)) * (1 + .35 * np.sin(t))))
    front = []
    for y, x, s in sorted(chunks):
        (front if y > c[1] + ry * .35 else [None]).append((y, x, s))
        if y <= c[1] + ry * .35:
            img = chunk(img, x, y, s, tex)
    return img, front


def chunk(img, x, y, s, tex):
    """كتلة قشرة: وجه علوي من نسيج الأرض، وجانب داكن، وظل على الأرض."""
    n = rng.integers(5, 8)
    ang = np.sort(rng.random(n) * 6.283)
    top = np.stack([x + s * np.cos(ang) * rng.uniform(.75, 1.1, n), y - s * .28 + s * .42 * np.sin(ang) + s * .18 * np.cos(ang + rng.random() * 6)], 1)
    top = cv2.convexHull(top.astype(np.float32))[:, 0]
    thick = s * rng.uniform(.22, .4)
    low = top.mean(0) + (top - top.mean(0)) * rng.uniform(.68, .85, (len(top), 1)) + [rng.uniform(-.12, .12) * s, thick]
    h, w = img.shape[:2]

    def mask(p, b=.7):
        m = np.zeros((h, w), np.uint8)
        cv2.fillConvexPoly(m, np.round(cv2.convexHull(p.astype(np.float32)) * 8).astype(np.int32), 255, cv2.LINE_AA, 3)
        return cv2.GaussianBlur(m, (0, 0), b).astype(np.float32) / 255

    img = blend(img, img * .25, mask(np.concatenate([low + [-s * .3, thick * .3], low]), s * .16 + .8) * .75)   # الشمس يميناً: الظل يساراً
    ty, tx = rng.integers(0, tex.shape[0] - 260), rng.integers(0, tex.shape[1] - 260)
    patch = cv2.resize(tex[ty:ty + 260, tx:tx + 260], (int(3.4 * s) + 2,) * 2, interpolation=cv2.INTER_AREA)
    full = np.full_like(img, patch.reshape(-1, 3).mean(0))
    x0, y0 = int(x - 1.7 * s), int(y - 1.7 * s)
    ph, pw = patch.shape[:2]
    ax, ay, bx, by = max(0, x0), max(0, y0), min(w, x0 + pw), min(h, y0 + ph)
    if bx <= ax or by <= ay:
        return img
    full[ay:by, ax:bx] = patch[ay - y0:by - y0, ax - x0:bx - x0]
    img = blend(img, full * .33, mask(np.concatenate([top, low])))
    return blend(img, np.clip(full * rng.uniform(.95, 1.3), 0, 255), mask(top))


def dust(img, c, rx, ry, k, color=(100, 150, 200)):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot((xx - c[0]) / rx, (yy - c[1]) / ry)
    n = .5 * noise(h, w, 90) + .3 * noise(h, w, 38) + .2 * noise(h, w, 15)
    a = np.clip(1 - r, 0, 1) ** 1.2 * np.clip((n - .28) * 2.2, 0, 1) * k
    return blend(img, np.full_like(img, color), a)


def main(horse_png, ground_jpg, out):
    H = cv2.imread(horse_png)
    A = matte(H)
    cv2.imwrite(f"{out}/_matte.png", np.dstack([H, A]))
    G = cv2.imread(ground_jpg)
    tex = G[900:1280].astype(np.float32)
    fore, hind = (405, 610), (742, 765)          # في h4: موضع اختفاء اليدين، وحافرا القائمتين الخلفيتين

    def scene(ground, scale, angle, at, crop=None):
        h, w = ground.shape[:2]
        fg, a, M = place(H, A, (w, h), scale, angle, fore, at)
        p = lambda q: M @ np.array([*q, 1.0])
        img, front = crater(ground.astype(np.float32), (at[0], at[1] + 4 * scale), 215 * scale, 74 * scale, tex)
        # ظل الفرس على الأرض إلى اليسار
        sh = np.zeros((h, w), np.float32)
        hx, hy = p(hind)
        cv2.ellipse(sh, (int((at[0] + hx) / 2 - 40 * scale), int((at[1] + hy) / 2 + 14 * scale)), (int(330 * scale), int(48 * scale)), 0, 0, 360, 1, -1)
        img = blend(img, img * .35, cv2.GaussianBlur(sh, (0, 0), 26 * scale) * .7)
        for q in ((700, 752), (778, 788)):
            x, y = p(q)
            s2 = np.zeros((h, w), np.float32)
            cv2.ellipse(s2, (int(x), int(y)), (int(34 * scale), int(9 * scale)), 0, 0, 360, 1, -1)
            img = blend(img, img * .2, cv2.GaussianBlur(s2, (0, 0), 6 * scale) * .8)
        img = dust(img, (at[0], at[1] - 40 * scale), 560 * scale, 230 * scale, .6)
        fgf = np.clip((fg.astype(np.float32) - 6) * 1.12, 0, 255)
        img = blend(img, fgf, a.astype(np.float32) / 255)
        for y, x, s in [q for q in front if q]:
            img = chunk(img, x, y, s, tex)
        for _ in range(16):                      # فتات متطاير صغير
            t = rng.random()
            img = chunk(img, at[0] + rng.normal(0, 170) * scale, at[1] - abs(rng.normal(0, 90)) * scale * t, rng.uniform(3, 11) * scale, tex)
        return np.clip(dust(img, (at[0] - 30 * scale, at[1] + 10 * scale), 460 * scale, 80 * scale, .3), 0, 255).astype(np.uint8)

    a = scene(G, .74, 17, (322, 830))
    cv2.imwrite(f"{out}/d02a.jpg", a, [1, 90])
    big = cv2.resize(G[430:1030, 190:528], (720, 1280), interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(f"{out}/d02i.jpg", scene(big, 1.12, 20, (400, 800)), [1, 90])


if __name__ == "__main__":
    main(*sys.argv[1:4])
