# -*- coding: utf-8 -*-
"""تحريك هجين مجاني لصورة واحدة: كاميرا مجسّمة بخريطة العمق، وفوقها حركة موضعية تُسمّى مواضعها باليد في وصف الصورة.

  python3 tools/hybrid_motion.py SPECS.json IMAGES_DIR OUT_DIR [--only I32,I33] [--jobs 2] [--draft] [--portrait]

--portrait للريلز: 1080×1920 والنقاط على لوحة طولها 1920، والصورة مقصوصة مسبقًا على 9:16.
IMAGES_DIR فيه <الاسم>.jpg وبجانبها <الاسم>_depth.png (tools/kb3d.py depth). وSPECS قاموس: الاسم ⇒ وصف. الإحداثيات نسب من الصورة:
  seconds     المدة
  camera      {"zoom":[1.04,1.14], "pan":[dx,dy], "at":[x,y], "par":22, "shake":0, "gallop":0}  (pan وpar وshake بنقاط على لوحة 1920)
  flames      [[x,y,w,h,نصف قطر الوهج]]   رأس اللهب وقاعدته داخل المستطيل
  cloth       [{"poly":[..], "from":[x,y], "to":[x,y], "amp":9, "hz":.7}]     موجة تسري من المثبت إلى الطرف
  sway        [{"poly":[..], "pivot":[x,y], "deg":1.5, "hz":.5, "phase":0}]   ميل حول مفصل
  lift        [{"poly":[..], "by":[dx,dy], "hz":.6, "phase":0}]                دفع ورجوع بلا دوران
  crowd       [{"poly":[..], "amp":3, "cell":60, "hz":1.4}]                    حركة جمع: كل خلية بطورها
  water       [{"poly":[..], "flow":[dx,dy], "glint":.25}]
  clouds      [{"poly":[..], "v":[dx,dy]}]                                     نقاط في الثانية
  dust        [{"at":[x,y], "r":[rx,ry], "v":[dx,dy], "a":.3, "rgb":[205,170,120]}]
  motes       [{"poly":[..], "n":60, "rgb":[255,225,170], "v":[4,-8]}]          ذرات في شعاع أو شرر
  rays        [{"poly":[..], "gain":.18, "to":0}]                              خفق الضوء، وto زيادة متدرجة إلى آخر المقطع
  movers      [{"poly":[..], "toward":[x,y], "k":.9, "bob":4, "hz":1.8, "roll":.6}] أو {"poly":..,"path":[[t,x,y,scale],..]}
              قصّ العنصر من الصورة وترميم ما خلفه، ثم سيره نحو نقطة أو على مسار. "raw":1 يأخذ المضلع كما هو بلا تنقيح
  track       {"poly":[..], "v":60, "blur":21}                                 خلفية تجري خلف عنصر ثابت في الإطار
الحركة كلها من بكسلات الصورة نفسها: لا يُولَّد شخص ولا وجه ولا عنصر جديد. ومع ذلك يُعاين كل مقطع بالعين قبل قبوله.
"""
import argparse
import json
import math
import os
import subprocess as sp
import sys

import cv2
import numpy as np

W, H, FPS = 1920, 1080, 25
CW, CH = 2112, 1188                     # لوحة العمل: هامش للكاميرا
Q = 4                                   # حقول الإزاحة تُحسب على ربع القياس ثم تُمدّ
S = CW / 1920.0
TAU = 2 * math.pi


def portrait():
    """لوحة الريلز العمودية؛ تُستدعى قبل أي مشهد."""
    global W, H, CW, CH, S
    W, H, CW, CH, S = 1080, 1920, 1188, 2112, 1.1


def blur(a, k):
    return cv2.GaussianBlur(a, (0, 0), k)


def poly(pts, w, h):
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.array([[int(x * w), int(y * h)] for x, y in pts], np.int32)], 255)
    return m


def noise1(t, seed, hz):
    """ضجيج أملس في الزمن بين −1 و1."""
    return (math.sin(TAU * hz * t + seed * 1.7) + .6 * math.sin(TAU * hz * 1.83 * t + seed * 3.1) + .4 * math.sin(TAU * hz * 3.17 * t + seed * 5.3)) / 2


class Scene:
    def __init__(self, img, depth, spec, seed=1):
        self.sp, self.rng = spec, np.random.default_rng(seed)
        self.im = cv2.resize(img, (CW, CH), interpolation=cv2.INTER_AREA if img.shape[1] > CW else cv2.INTER_CUBIC)
        self.w, self.h = CW // Q, CH // Q
        d = cv2.resize(depth, (self.w, self.h), interpolation=cv2.INTER_AREA).astype(np.float32)
        d = (d - d.min()) / max(1.0, float(d.max() - d.min()))
        self.d = blur(d, 3.0)
        self.dn = blur(cv2.dilate(d, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))), 4.0)    # حافة القريب صلبة، والتمدد في الخلفية وراءها
        self.X, self.Y = np.meshgrid(np.arange(self.w, dtype=np.float32), np.arange(self.h, dtype=np.float32))
        self.FX, self.FY = np.meshgrid(np.arange(CW, dtype=np.float32), np.arange(CH, dtype=np.float32))
        self.OX, self.OY = np.meshgrid(np.linspace(0, CW - 1, W // Q, dtype=np.float32), np.linspace(0, CH - 1, H // Q, dtype=np.float32))
        self.T = float(spec["seconds"])
        self.soft = lambda p, k=4: blur(poly(p, self.w, self.h).astype(np.float32) / 255, k)
        self._warps(), self._light(), self._flow(), self._sprites(), self._dust()

    # ─── الحقول الثابتة ───
    def _warps(self):
        self.W_ = []
        for c in self.sp.get("cloth", []):
            fx, fy = c["from"][0] * self.w, c["from"][1] * self.h
            vx, vy = c["to"][0] * self.w - fx, c["to"][1] * self.h - fy
            n = max(1.0, math.hypot(vx, vy))
            s = np.clip(((self.X - fx) * vx + (self.Y - fy) * vy) / n / n, 0, 1.2)
            m = self.soft(c["poly"], c.get("soft", 4)) * s ** 1.2 * c.get("amp", 9) * S
            self.W_.append(("cloth", m, s, (-vy / n, vx / n), c.get("hz", .7), c.get("waves", 1.3), self.rng.uniform(0, 6)))
        for c in self.sp.get("sway", []):
            px, py = c["pivot"][0] * self.w, c["pivot"][1] * self.h
            m = self.soft(c["poly"], c.get("soft", 3)) * math.radians(c.get("deg", 1.5)) * Q
            self.W_.append(("sway", m * -(self.Y - py), m * (self.X - px), c.get("hz", .5), c.get("phase", 0), c.get("once")))
        for c in self.sp.get("lift", []):
            m = self.soft(c["poly"], c.get("soft", 5))
            self.W_.append(("lift", m * c["by"][0] * S, m * c["by"][1] * S, c.get("hz", .6), c.get("phase", 0)))
        for c in self.sp.get("crowd", []):
            cell = c.get("cell", 60) * S / Q
            g = lambda: blur(cv2.resize(self.rng.uniform(0, TAU, (int(self.h / cell) + 2, int(self.w / cell) + 2)).astype(np.float32),
                                        (self.w, self.h), interpolation=cv2.INTER_NEAREST), max(1.2, cell / 5))
            m = self.soft(c["poly"], 4) * c.get("amp", 3) * S * np.clip(.35 + .9 * self.d, 0, 1.2)
            self.W_.append(("crowd", m, g(), g(), c.get("hz", 1.4)))
        for c in self.sp.get("clouds", []):
            far = math.hypot(*c["v"]) * self.T * S / Q                       # لا تجرّ الغيوم معها برجًا ولا رمحًا
            m = blur(self._behind(poly(c["poly"], self.w, self.h), 5 + int(far)), 4)
            self.W_.append(("clouds", m * c["v"][0] * S, m * c["v"][1] * S))
        for f in self.sp.get("flames", []):
            x, y, w, h = f[0] * self.w, f[1] * self.h, f[2] * self.w, f[3] * self.h
            up = np.clip((y + h - self.Y) / h, 0, 1.3)                       # صفر عند الفتيل وواحد عند رأس اللهب
            m = np.exp(-(((self.X - x - w / 2) / (w * .75)) ** 2) ** 2) * np.clip(1.5 - np.abs(self.Y - y - h / 2) / h, 0, 1) * up ** 1.3
            self.W_.append(("flame", m * w * Q * .42, m * h * Q * .26, up, self.rng.uniform(0, 50)))

    def _behind(self, m, grow):
        """يخرج من القناع كل ما هو أقرب من سطحه (بخريطة العمق)، فيتحرك الماء والسماء خلف الأجسام لا معها."""
        d = cv2.resize(self.d, (m.shape[1], m.shape[0]))
        base = cv2.resize(np.where(m > 127, d, np.nan).astype(np.float32), (m.shape[1] // 4, m.shape[0] // 4), interpolation=cv2.INTER_NEAREST)
        row = np.array([np.nanpercentile(r, 25) if np.isfinite(r).any() else 1 for r in base], np.float32)
        row = np.repeat(np.maximum.accumulate(np.where(row == 1, 0, row)), 4)
        row = np.pad(row, (0, max(0, m.shape[0] - len(row))), mode="edge")[:m.shape[0], None]
        near = cv2.dilate(((d > row + .06) & (m > 127)).astype(np.uint8), np.ones((grow | 1, grow | 1)))
        return ((m > 127) & (near == 0)).astype(np.float32)

    def field(self, t):
        dx, dy = np.zeros((self.h, self.w), np.float32), np.zeros((self.h, self.w), np.float32)
        for w in self.W_:
            k = w[0]
            if k == "cloth":
                _, m, s, (nx, ny), hz, waves, ph = w
                a = m * (np.sin(TAU * (hz * t - waves * s) + ph) + .35 * np.sin(TAU * (hz * 1.7 * t - waves * 2.1 * s) + ph * 2)) - 0
                a0 = m * (np.sin(TAU * (-waves * s) + ph) + .35 * np.sin(TAU * (-waves * 2.1 * s) + ph * 2))
                a = a - a0 * math.exp(-t * 1.2)                              # يبدأ من شكل الصورة نفسه
                dx += a * nx
                dy += a * ny
            elif k == "sway":
                _, mx, my, hz, ph, once = w
                e = (math.exp(-t * 1.1) * math.sin(TAU * hz * t)) if once else math.sin(TAU * hz * t + ph) - math.sin(ph) * math.exp(-t * 2)
                dx += mx * e
                dy += my * e
            elif k == "lift":
                _, mx, my, hz, ph = w
                e = .5 - .5 * math.cos(TAU * hz * t + ph)
                e = e * e * (3 - 2 * e) - (.5 - .5 * math.cos(ph)) * math.exp(-t * 2)
                dx += mx * e
                dy += my * e
            elif k == "crowd":
                _, m, p1, p2, hz = w
                e = min(1.0, t * 2)
                dy += m * np.sin(TAU * hz * t + p1) * e
                dx += .6 * m * np.sin(TAU * hz * .5 * t + p2) * e
            elif k == "clouds":
                dx += w[1] * t
                dy += w[2] * t
            elif k == "flame":
                _, mx, my, up, sd = w
                dx += mx * (.6 * np.sin(TAU * (2.3 * t - .55 * up) + sd) + .4 * np.sin(TAU * (3.7 * t - 1.1 * up) + sd * 2))
                dy += my * (noise1(t, sd, 2.1) * .9)
        return dx, dy

    def _light(self):
        self.L = []
        for f in self.sp.get("flames", []):
            x, y, r = (f[0] + f[2] / 2) * self.w, (f[1] + f[3] / 2) * self.h, (f[4] if len(f) > 4 else .15) * self.w
            self.L.append((np.exp(-(((self.X - x) ** 2 + (self.Y - y) ** 2) / (r * r))), self.rng.uniform(0, 50), .16, 1.9, 0))
        for r in self.sp.get("rays", []):
            self.L.append((self.soft(r["poly"], r.get("soft", 8)), self.rng.uniform(0, 50), r.get("gain", .15), r.get("hz", .35), r.get("to", 0)))

    def light(self, t):
        if not self.L:
            return None
        g = np.ones((self.h, self.w), np.float32)
        for m, sd, a, hz, to in self.L:
            g += m * (a * noise1(t, sd, hz) + to * (t / self.T) ** 1.3)
        return g

    def _flow(self):
        self.F = []
        for c in self.sp.get("water", []):
            m = blur(self._behind(poly(c["poly"], CW, CH), 9), c.get("soft", 5))
            near = np.clip((self.FY / CH - .15) / .85, .25, 1)
            gl = None
            if c.get("glint"):
                g = cv2.cvtColor(self.im, cv2.COLOR_BGR2GRAY).astype(np.float32)
                gl = np.clip((g - blur(g, 18)) / 40, 0, 1.5) * m * c["glint"]
                gl = gl, [blur(self.rng.uniform(0, TAU, (CH // 6, CW // 6)).astype(np.float32), 1.2) for _ in range(1)][0]
            x0, y0, x1, y1 = self._box(m > .004)
            self.F.append((m[y0:y1, x0:x1, None], near[y0:y1, x0:x1], c.get("flow", [10, 3]), c.get("period", 2.4), gl, (x0, y0, x1, y1)))

    @staticmethod
    def _box(m, pad=2):
        ys, xs = np.where(m)
        return max(0, xs.min() - pad), max(0, ys.min() - pad), min(m.shape[1], xs.max() + pad), min(m.shape[0], ys.max() + pad)

    def _cut(self, pts, raw=False, feather=1.6):
        """قناع العنصر داخل المضلع: تنقيح بـGrabCut على حدوده، وما ينفصل عن أصله يُسقط."""
        m = poly(pts, CW, CH)
        if not raw:
            x0, y0, x1, y1 = self._box(m > 0, 30)
            sub, p = self.im[y0:y1, x0:x1], m[y0:y1, x0:x1]
            f = max(1, int(max(sub.shape[:2]) / 420))
            s2, p2 = cv2.resize(sub, None, fx=1 / f, fy=1 / f, interpolation=cv2.INTER_AREA), cv2.resize(p, None, fx=1 / f, fy=1 / f)
            e = max(3, int(min(s2.shape[:2]) * .05)) | 1
            g = np.full(p2.shape, cv2.GC_BGD, np.uint8)
            g[cv2.dilate(p2, np.ones((e, e))) > 127] = cv2.GC_PR_BGD
            g[p2 > 127] = cv2.GC_PR_FGD
            g[cv2.erode(p2, np.ones((e * 2 + 1, e * 2 + 1))) > 127] = cv2.GC_FGD
            try:
                cv2.setRNGSeed(3)
                cv2.grabCut(s2, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
                r = np.isin(g, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8)
                n, lab, st, _ = cv2.connectedComponentsWithStats(r)
                if n > 1:
                    r = (st[lab, cv2.CC_STAT_AREA] > .06 * st[1:, cv2.CC_STAT_AREA].max()).astype(np.uint8) * r
                r = cv2.resize(cv2.morphologyEx(r, cv2.MORPH_CLOSE, np.ones((3, 3))).astype(np.float32), (sub.shape[1], sub.shape[0]))
                m = np.zeros((CH, CW), np.uint8)
                m[y0:y1, x0:x1] = (r > .5) * 255
            except cv2.error:
                pass
        return blur(m.astype(np.float32) / 255, feather)

    def _fill(self, im, m, grow):
        """ترميم ما خلف العنصر على نصف القياس (يكفي لأن معظمه يبقى مستورًا به)."""
        k = cv2.dilate((m > .02).astype(np.uint8), np.ones((grow, grow)))
        sm, km = cv2.resize(im, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), cv2.resize(k, None, fx=.25, fy=.25, interpolation=cv2.INTER_NEAREST)
        f = cv2.resize(cv2.inpaint(sm, km, 5, cv2.INPAINT_TELEA), (CW, CH), interpolation=cv2.INTER_CUBIC).astype(np.float32)
        g = blur(self.rng.normal(0, 5, (CH, CW)).astype(np.float32), .8)[..., None] * 1.6      # حبيبات كحبيبات الصورة
        a = blur(k.astype(np.float32), 3)[..., None]
        return np.clip(im * (1 - a) + (f + g) * a, 0, 255).astype(np.uint8)

    def _sprites(self):
        self.M, self.tr = [], None
        t = self.sp.get("track")
        src = self.im
        if t:
            m = self._cut(t["poly"], t.get("raw"))
            bg = self._fill(src, m, 25)
            self.tr = (m, src.copy(), cv2.blur(bg, (int(t.get("blur", 21)), 1)), t["v"] * S, t.get("horizon", .45))
        for c in self.sp.get("movers", []):
            m = self._cut(c["poly"], c.get("raw"), c.get("feather", 1.6))
            for q in c.get("with", []):                                      # ظلّ العنصر يمشي معه
                m = np.maximum(m, blur(poly(q, CW, CH).astype(np.float32) / 255, 3))
            x0, y0, x1, y1 = self._box(m > .01, 6)
            self.M.append((src[y0:y1, x0:x1].copy(), m[y0:y1, x0:x1].copy(), (x0, y0), c))
            self.im = self._fill(self.im, m, c.get("grow", 9))

    def _place(self, out, spr, a, org, scale, ax, ay, dx, dy, rad):
        """يضع القصاصة بمقياس ودوران حول قدمها (ax، ay) وإزاحة."""
        c, s = math.cos(rad) * scale, math.sin(rad) * scale
        x0, y0 = org
        M = np.float32([[c, -s, ax + dx - c * (ax - x0) + s * (ay - y0)], [s, c, ay + dy - s * (ax - x0) - c * (ay - y0)]])
        hh, ww = a.shape
        cor = M @ np.float32([[0, ww, 0, ww], [0, 0, hh, hh], [1, 1, 1, 1]])
        bx0, by0 = max(0, int(cor[0].min()) - 2), max(0, int(cor[1].min()) - 2)
        bx1, by1 = min(CW, int(cor[0].max()) + 3), min(CH, int(cor[1].max()) + 3)
        if bx1 <= bx0 or by1 <= by0:
            return
        M[0, 2] -= bx0
        M[1, 2] -= by0
        sz = (bx1 - bx0, by1 - by0)
        im = cv2.warpAffine(spr, M, sz, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        al = cv2.warpAffine(a, M, sz, flags=cv2.INTER_LINEAR)[..., None]
        r = out[by0:by1, bx0:bx1]
        out[by0:by1, bx0:bx1] = (r * (1 - al) + im * al).astype(np.uint8)

    def _dust(self):
        self.D, self.P = [], []
        for c in self.sp.get("dust", []):
            n = np.zeros((256, 512), np.float32)
            for o, a in ((8, 1.0), (16, .6), (32, .35), (64, .2)):
                n += a * cv2.resize(self.rng.uniform(-1, 1, (o, o * 2)).astype(np.float32), (512, 256), interpolation=cv2.INTER_CUBIC)
            n = np.hstack([n * np.linspace(0, 1, 512)[None] + np.roll(n, 256, 1) * np.linspace(1, 0, 512)[None]])
            env = np.exp(-(((self.X / self.w - c["at"][0]) / c["r"][0]) ** 2 + ((self.Y / self.h - c["at"][1]) / c["r"][1]) ** 2) * 1.6)
            self.D.append((((n - n.min()) / (n.max() - n.min())).astype(np.float32), env.astype(np.float32), c))
        for c in self.sp.get("motes", []):
            m = poly(c["poly"], CW, CH)
            ys, xs = np.where(m)
            i = self.rng.integers(0, len(xs), c.get("n", 60))
            self.P.append((np.stack([xs[i], ys[i]], 1).astype(np.float32), self.rng.uniform(.4, 1, len(i)), self.rng.uniform(0, TAU, len(i)), blur(m.astype(np.float32) / 255, 12), c))

    # ─── الإطار ───
    def frame(self, t):
        im = self.im
        if self.tr:
            m, fg, bg, v, hz = self.tr
            near = np.clip((self.FY / CH - hz) / (1 - hz), 0, 1)
            sh = v * t * (.12 + .88 * near ** .8) - v * self.T * .25 * (.12 + .88 * near ** .8)
            im = cv2.remap(bg, (self.FX + sh).astype(np.float32), self.FY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        dx, dy = self.field(t)
        warp = bool(self.W_)
        if warp:
            bx, by = cv2.resize(dx, (CW, CH)), cv2.resize(dy, (CW, CH))
        if warp and not self.tr:
            im = cv2.remap(im, self.FX - bx, self.FY - by, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        elif not self.tr:
            im = im.copy()
        for m, near, (ux, uy), per, gl, (x0, y0, x1, y1) in self.F:
            acc = 0
            for p in (0, .5):
                f = (t / per + p) % 1
                mx, my = (self.FX[y0:y1, x0:x1] - ux * S * near * (f - .5)), (self.FY[y0:y1, x0:x1] - uy * S * near * (f - .5))
                acc = acc + cv2.remap(im, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32) * (1 - abs(2 * f - 1))
            r = im[y0:y1, x0:x1] * (1 - m) + acc * m
            if gl:
                g, ph = gl
                r = r * (1 + (g * cv2.resize(np.sin(TAU * .9 * t + ph * 9), (CW, CH)))[y0:y1, x0:x1, None])
            im[y0:y1, x0:x1] = np.clip(r, 0, 255).astype(np.uint8)
        if self.tr:
            m, fg = self.tr[0], self.tr[1]
            g = self.sp["track"]
            bob = g.get("bob", 7) * S * math.sin(TAU * g.get("hz", 1.7) * t)
            if warp:
                fg = cv2.remap(fg, self.FX - bx, self.FY - by, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
                m = cv2.remap(m, self.FX - bx, self.FY - by, cv2.INTER_LINEAR)
            piv = g.get("pivot", [.35, .6])
            self._place(im, fg, m, (0, 0), 1, piv[0] * CW, piv[1] * CH, g.get("dx", 0) * S * t / self.T, bob, math.radians(g.get("roll", 1.1)) * math.sin(TAU * g.get("hz", 1.7) * t + 1.2))
        for spr, a, (x0, y0), c in self.M:
            hh, ww = a.shape
            ax, ay = x0 + ww / 2, y0 + hh * c.get("foot", 1.0)
            if "path" in c:
                P = np.array(c["path"], np.float32)
                x, y, s = (np.interp(t, P[:, 0], P[:, i]) for i in (1, 2, 3))
                ay = y0 + hh / 2
                self._place(im, spr, a, (x0, y0), float(s), ax, ay, x * CW - ax, y * CH - ay, math.radians(c.get("spin", 0)) * t)
            else:
                k = 1 - (1 - c.get("k", .92)) * t / self.T
                vx, vy = c["toward"][0] * CW, c["toward"][1] * CH
                w = TAU * c.get("hz", 1.8) * t
                self._place(im, spr, a, (x0, y0), k, ax, ay, (vx - ax) * (1 - k), (vy - ay) * (1 - k) - abs(math.sin(w / 2)) * c.get("bob", 4) * S * k,
                            math.radians(c.get("roll", .6)) * math.sin(w / 2))
        g = self.light(t)
        out = None
        if g is not None:
            out = im.astype(np.float32) * cv2.resize(g, (CW, CH))[..., None]
        for n, env, c in self.D:
            sx, sy = c.get("v", [40, -8])
            nn = cv2.remap(n, ((self.X * 1.1 - sx * S / Q * t) % 511).astype(np.float32), ((self.Y * .8 - sy * S / Q * t) % 255).astype(np.float32),
                           cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
            al = cv2.resize(np.clip((nn - .38) * 2.0, 0, 1) * env * c.get("a", .3) * min(1, .35 + t), (CW, CH))[..., None]
            out = (im.astype(np.float32) if out is None else out) * (1 - al) + np.float32(c.get("rgb", [205, 170, 120])[::-1]) * al
        im = im if out is None else np.clip(out, 0, 255).astype(np.uint8)
        for p, sz, ph, m, c in self.P:
            vx, vy = c.get("v", [4, -8])
            lay = np.zeros((CH // 2, CW // 2), np.float32)
            for (x, y), s, f in zip(p, sz, ph):
                xx, yy = x + vx * S * t * s * 3 + 10 * math.sin(t * .8 + f), y + vy * S * t * s * 3 + 6 * math.sin(t * .6 + f * 2)
                cv2.circle(lay, (int(xx * 8), int(yy * 8)), int((c.get("size", 1.6) * s) * 8), .5 * (1 + math.sin(t * 2.2 + f)) * s, -1, cv2.LINE_AA, 4)
            lay = cv2.resize(blur(lay, .8), (CW, CH)) * m
            im = np.clip(im + lay[..., None] * np.float32(c.get("rgb", [255, 225, 170])[::-1]) * c.get("a", .55), 0, 255).astype(np.uint8)
        return self.camera(im, t)

    def camera(self, im, t):
        c = self.sp.get("camera", {})
        p = t / self.T
        p = c.get("ease", .35) * p * p * (3 - 2 * p) + (1 - c.get("ease", .35)) * p           # يبدأ متحركًا وينتهي متحركًا فلا يقف قبل القطع
        z0, z1 = c.get("zoom", [1.04, 1.12])
        z = z0 + (z1 - z0) * p
        ax, ay = c.get("at", [.5, .5])[0] * CW, c.get("at", [.5, .5])[1] * CH
        q = p - .5
        px, py = c.get("pan", [0, 0])
        par = c.get("par", 20) * S
        cx, cy = CW / 2 + (ax - CW / 2) * (1 - 1 / z), CH / 2 + (ay - CH / 2) * (1 - 1 / z)
        dirx, diry = c.get("dir", [1, .25])
        X, Y = cx + (self.OX - CW / 2) / z, cy + (self.OY - CH / 2) / z
        for i in range(6):                                                                    # العمق يُقرأ حيث ستُؤخذ النقطة من الصورة لا حيث تظهر
            d = cv2.remap(self.dn, (X / Q).astype(np.float32), (Y / Q).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            zz = z * (1 + (z1 - z0) * p * .55 * (d - .5))                                      # القريب يكبر أسرع من البعيد
            k = 1 if i == 0 else .5                                                            # نصف خطوة، وإلا تناوب الحل على الحواف فظهرت شظايا طائرة
            X += k * (cx + (self.OX - CW / 2) / zz + px * S * q + par * q * dirx * (d - .5) * 2 - X)
            Y += k * (cy + (self.OY - CH / 2) / zz + py * S * q + par * q * diry * (d - .5) * 2 - Y)
        sh = c.get("shake", 0) * S
        if sh:
            X, Y = X + sh * noise1(t, 3, 2.3), Y + sh * noise1(t, 9, 2.9)
        if c.get("gallop"):
            Y = Y + c["gallop"] * S * math.sin(TAU * 1.9 * t)
        return cv2.remap(im, cv2.resize(X.astype(np.float32), (W, H)), cv2.resize(Y.astype(np.float32), (W, H)), cv2.INTER_LINEAR if z > 1.3 else cv2.INTER_CUBIC,
                         borderMode=cv2.BORDER_REFLECT)


def render(name, spec, images, outdir, draft=False):
    src = os.path.join(images, name + ".jpg")
    img, dep = cv2.imread(src), cv2.imread(os.path.join(images, name + "_depth.png"), 0)
    if img is None or dep is None:
        raise FileNotFoundError("%s: الصورة أو خريطة عمقها غائبة" % name)
    sc = Scene(img, dep, spec, seed=int(name[1:]) if name[1:].isdigit() else 7)
    n = int(round(sc.T * FPS))
    if draft:                                                                                # صحيفة ستة إطارات للمراجعة السريعة قبل التصيير
        fr = [cv2.resize(sc.frame(i / FPS), (W // 3, H // 3), interpolation=cv2.INTER_AREA) for i in np.linspace(0, n - 1, 6).astype(int)]
        cv2.putText(fr[0], name, (8, 30), 0, 1, (0, 255, 255), 2)
        cv2.imwrite(os.path.join(outdir, name + ".draft.jpg"), np.vstack([np.hstack(fr[:3]), np.hstack(fr[3:])]))
        return name
    out = os.path.join(outdir, name + ".mp4")
    p = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-", "-an",
                  "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".part.mp4"], stdin=sp.PIPE)
    for i in range(n):
        p.stdin.write(cv2.cvtColor(sc.frame(i / FPS), cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError("%s: فشل الترميز" % name)
    os.replace(out + ".part.mp4", out)
    return name


def main(argv):
    a = argparse.ArgumentParser()
    a.add_argument("specs"), a.add_argument("images"), a.add_argument("out")
    a.add_argument("--only"), a.add_argument("--jobs", type=int, default=2), a.add_argument("--draft", action="store_true"), a.add_argument("--portrait", action="store_true")
    o = a.parse_args(argv)
    if o.portrait:
        portrait()
    with open(o.specs, encoding="utf-8") as f:
        specs = json.load(f)
    names = o.only.split(",") if o.only else list(specs)
    os.makedirs(o.out, exist_ok=True)
    cv2.setNumThreads(1)
    from concurrent.futures import ProcessPoolExecutor, as_completed
    bad = 0
    with ProcessPoolExecutor(o.jobs, initializer=portrait if o.portrait else None) as ex:
        fs = {ex.submit(render, n, specs[n], o.images, o.out, o.draft): n for n in names}
        for f in as_completed(fs):
            try:
                print("✅", f.result(), flush=True)
            except Exception as e:  # noqa: BLE001 — تُسمّى الصورة ويكمل غيرها
                bad += 1
                print("⛔ %s: %s" % (fs[f], e), flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
