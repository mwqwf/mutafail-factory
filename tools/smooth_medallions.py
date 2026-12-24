# -*- coding: utf-8 -*-
"""يطمس نقش الأقراص المعدنية الذهبية في مقطع (نقش مولَّد قد يُقرأ صليباً أو كتابة) ويبقي القرص أملس.

الاستعمال: python3 tools/smooth_medallions.py IN.mp4 OUT.mp4 أعلى أسفل  (نسبتا الشريط الذي فيه الأقراص من ارتفاع الإطار)
"""
import subprocess as sp
import sys

import cv2
import numpy as np


def gold(z, dark):
    """قناع اللون الذهبي المشبع؛ dark أدنى سطوع."""
    h, s, v = cv2.split(cv2.cvtColor(z, cv2.COLOR_RGB2HSV))
    m = ((h > 9) & (h < 30) & (s > 165) & (v > dark)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((13, 13), np.uint8))
    return cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))


def discs(z):
    """الأقراص المستديرة في الشريط: (س، ص، عرض، ارتفاع)."""
    n, _, st, c = cv2.connectedComponentsWithStats(gold(z, 75))
    return [(c[i][0], c[i][1], st[i][2], st[i][3]) for i in range(1, n)
            if 1800 < st[i][4] < 12000 and 0.6 < st[i][2] / st[i][3] < 1.4 and st[i][4] / (st[i][2] * st[i][3]) > 0.6]


def tracks(frames_discs, gap=90, least=0.8):
    """يصل الأقراص عبر الإطارات، ويملأ ما فات بالاستيفاء، فلا يومض الطمس."""
    out = []
    for k, ds in enumerate(frames_discs):
        for d in ds:
            near = [t for t in out if np.hypot(t[-1][1][0] - d[0], t[-1][1][1] - d[1]) < gap and t[-1][0] < k]
            if near:
                min(near, key=lambda t: np.hypot(t[-1][1][0] - d[0], t[-1][1][1] - d[1])).append((k, d))
            else:
                out.append([(k, d)])
    n, full = len(frames_discs), []
    for t in out:
        if len(t) >= least * n:        # قرص متقطع الظهور يُترك كما هو كله، لا يُطمس بعضه
            ks, v = [k for k, _ in t], np.array([d for _, d in t], float)
            v[:, 2:] = np.median(v[:, 2:], axis=0) if len(t) < 30 else v[:, 2:]
            full.append(np.stack([np.interp(range(n), ks, v[:, i]) for i in range(4)], 1))
    return full


def main(src, dst, top, bottom):
    cap = cv2.VideoCapture(src)
    w, h, fps = int(cap.get(3)), int(cap.get(4)), cap.get(5)
    y0, y1, frames = int(h * float(top)), int(h * float(bottom)), []
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        frames.append(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
    paths = tracks([discs(f[y0:y1]) for f in frames])
    enc = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
                    "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p", dst], stdin=sp.PIPE)
    for k, fr in enumerate(frames):
        z = fr[y0:y1]
        mask = np.zeros(z.shape[:2], np.float32)
        for p in paths:
            cv2.ellipse(mask, (int(p[k][0]), int(p[k][1])), (int(p[k][2] * .44), int(p[k][3] * .44)), 0, 0, 360, 1, -1)
        skin = cv2.GaussianBlur((1 - cv2.dilate(gold(z, 28), np.ones((9, 9), np.uint8))).astype(np.float32), (0, 0), 3)
        mask = (cv2.GaussianBlur(mask, (0, 0), 3) * (1 - skin))[..., None]     # إصبع يمر فوق القرص لا يُطمس
        fr[y0:y1] = (z * (1 - mask) + cv2.GaussianBlur(z, (0, 0), 14) * mask).astype(np.uint8)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait()
    print(len(frames), "إطاراً،", len(paths), "أقراص:", [tuple(int(x) for x in p[0]) for p in paths])


if __name__ == "__main__":
    main(*sys.argv[1:5])
