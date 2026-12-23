# -*- coding: utf-8 -*-
"""إصلاح موضع قصير في فيلم مكتمل دون إعادة المونتاج (خيبر 2026-12-22).

ثلاث قفزات ظهرت في مشاهدة الفيلم الكامل: لقطتان متتابعتان من صورة واحدة وصلت بينهما خطفة كاميرا، ولقطة وقفة أعادت المشهد إلى
أوله. إعادة المونتاج كله نحو ساعتين ونصف، والموضع كله ثانيتان. هنا تُستبدل إطارات الانتقال وحدها: اللقطة السابقة تتباطأ حتى
تغطي الموضع، واللاحقة تبدأ أبكر، وبينهما ذوبان. ما خرج عن المقاطع المفتاحية المحيطة يُنسخ كما هو بلا ترميز، والصوت لا يُمس.

  python tools/film_patch.py IN.mp4 PATCH.json OUT.mp4 [--review]     # --review لنسخة 1080

PATCH.json: {"patches": [{"id", "from": أول إطار يُستبدل, "to": أول إطار سليم بعده, "dissolve": إطارات الذوبان,
             "pre": إطارات تتباطأ قبله, "post": إطارات تتباطأ بعده, "why"}]}
"""
from __future__ import annotations

import json
import subprocess as sp
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from envpaths import FF, FP  # noqa: E402

FPS = 25


def stretch(n_src: int, n_out: int, hidden: int = 0) -> list:
    """مواضع المصدر (كسرية) لكل إطار مخرج: يبدأ بسرعته الطبيعية ويتباطأ حتى يغطي n_out إطارًا بلا توقف مفاجئ.
    hidden: إطارات من آخره يخفيها الذوبان، فيجوز أن يثبت فيها المشهد بعد أن تباطأ (لقطات أقصر من ثانية ونصف)."""
    if n_out < n_src or n_src < (n_out - hidden) / 2:
        raise ValueError("المصدر %d إطارًا لا يغطي %d: زد pre أو post" % (n_src, n_out))
    last = n_src - 1
    span = min(n_out - 1, 2 * last)
    c = (span - last) / span ** 2 if span else 0
    return [min(last, t - c * t * t) if t < span else last for t in range(n_out)]


def check(patches: list, frames: int) -> None:
    end = 0
    for p in sorted(patches, key=lambda x: x["from"]):
        a, b, d = p["from"], p["to"], p["dissolve"]
        if not (p["pre"] > 0 and p["post"] > 0 and 0 < d <= b - a):
            raise ValueError("%s: قيم غير صالحة" % p["id"])
        if a - p["pre"] < end or b + p["post"] > frames:
            raise ValueError("%s: يتجاوز الفيلم أو يتداخل مع سابقه" % p["id"])
        end = b + p["post"]


def keyframes(film: str) -> tuple:
    """(أرقام الإطارات المفتاحية، عدد الإطارات)."""
    o = sp.run([FP, "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time,flags", "-of", "csv=p=0", film],
               check=True, capture_output=True, text=True).stdout.split()
    rows = sorted((float(x.split(",")[0]), "K" in x.split(",")[1]) for x in o)
    t0 = rows[0][0]
    return [round((t - t0) * FPS) for t, k in rows if k], len(rows)


def _between(x, y, f, cv2, np):
    """إطار بين إطارين (yuv420p مسطّح) بتدفق بصري، فلا يظهر خيال مزدوج في الحركة."""
    if f < 0.02:
        return x
    h = x.shape[0] * 2 // 3
    w = x.shape[1]
    k = max(1, w // 960)
    sm = [cv2.resize(z[:h], (w // k, h // k), interpolation=cv2.INTER_AREA) for z in (x, y)]
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    fl = dis.calc(sm[0], sm[1], None)

    def warp(px, py, W, H, scale):
        g = cv2.resize(fl, (W, H), interpolation=cv2.INTER_LINEAR) * scale
        gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
        a = cv2.remap(px, gx - f * g[..., 0], gy - f * g[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        b = cv2.remap(py, gx + (1 - f) * g[..., 0], gy + (1 - f) * g[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return cv2.addWeighted(a, 1 - f, b, f, 0)

    out = np.empty_like(x)
    out[:h] = warp(x[:h], y[:h], w, h, k)
    cx, cy = x[h:].reshape(2, h // 2, w // 2), y[h:].reshape(2, h // 2, w // 2)
    out[h:] = np.stack([warp(cx[i], cy[i], w // 2, h // 2, k / 2) for i in (0, 1)]).reshape(h // 2, w)
    return out


def _sample(src, pos, cv2, np):
    i = min(int(pos), len(src) - 1)
    return _between(src[i], src[min(i + 1, len(src) - 1)], pos - i, cv2, np)


def repaired(fr: list, a: int, b: int, d: int, pre: int, post: int):
    """يولّد إطارات القطعة بعد الإصلاح؛ a وb داخل القطعة."""
    import cv2
    import numpy as np
    A, B = fr[a - pre:a], fr[b:b + post][::-1]
    pa = stretch(pre, b - a + pre, d // 2)                      # السابقة تتباطأ حتى b
    pb = stretch(post, post + d, d // 2)[::-1]                  # اللاحقة: المرآة، فتبلغ سرعتها الطبيعية عند b+post
    for t in range(len(fr)):
        if t < a - pre or t >= b + post:
            yield fr[t]
            continue
        x = _sample(A, pa[t - a + pre], cv2, np) if t < b else None
        y = _sample(B, pb[t - b + d], cv2, np) if t >= b - d else None
        if x is None or y is None:
            yield y if x is None else x
            continue
        e = (t - (b - d) + 0.5) / d
        yield cv2.addWeighted(x, 1 - e, y, e, 0)


def size(film: str) -> tuple:
    return tuple(int(v) for v in sp.run([FP, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of",
                 "csv=p=0", film], check=True, capture_output=True, text=True).stdout.strip().split(",")[:2])


def encoder(review: bool) -> list:
    """ترميز المونتاج نفسه (master4k)، فتتطابق ترويسة القطعة المستبدلة مع ما حولها."""
    if review:
        return ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p"]
    import media4k_guard
    p = media4k_guard.preset(FPS).split()
    return ["-preset", "veryfast"] + p[:p.index("-c:a")]


def run(film: str, patches: list, out: str, review: bool = False) -> None:
    import numpy as np
    keys, total = keyframes(film)
    check(patches, total)
    w, h = size(film)
    cuts, spans = set(), []
    for p in sorted(patches, key=lambda x: x["from"]):
        k0 = max(k for k in keys if k <= p["from"] - p["pre"])
        k1 = min([k for k in keys if k >= p["to"] + p["post"]] + [total])
        if spans and k0 < spans[-1][1]:                 # موضعان في قطعة واحدة: تُصلح القطعة مرة واحدة
            k0, _, ps = spans.pop()
            spans.append((k0, k1, ps + [p]))
        else:
            spans.append((k0, k1, [p]))
    for k0, k1, _ in spans:
        cuts |= {k0, k1}
    cuts = sorted(c for c in cuts if 0 < c < total)
    with tempfile.TemporaryDirectory(dir=str(Path(out).resolve().parent)) as tmp:
        tmp = Path(tmp)
        sp.run([FF, "-v", "error", "-y", "-i", film, "-map", "0:v", "-c", "copy", "-bsf:v", "h264_mp4toannexb", "-f", "segment",
                "-segment_format", "mpegts", "-segment_frames", ",".join(map(str, cuts)), "-reset_timestamps", "1",
                str(tmp / "s%02d.ts")], check=True)
        edges, lst = [0] + cuts + [total], []
        for i, (x, y) in enumerate(zip(edges, edges[1:])):
            seg = tmp / ("s%02d.ts" % i)
            ps = next((q for k0, k1, q in spans if k0 == x and k1 == y), None)
            if ps:
                ids = "، ".join(p["id"] for p in ps)
                raw = sp.run([FF, "-v", "error", "-i", str(seg), "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"], check=True,
                             capture_output=True).stdout
                fr = list(np.frombuffer(raw, np.uint8).reshape(-1, h * 3 // 2, w))
                if len(fr) != y - x:
                    raise SystemExit("⛔ %s: قُرئ %d إطارًا من %d" % (ids, len(fr), y - x))
                new = tmp / ("n%02d.ts" % i)
                enc = sp.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", "%dx%d" % (w, h), "-r", str(FPS),
                                "-i", "-"] + encoder(review) + ["-an", "-f", "mpegts", str(new)], stdin=sp.PIPE)
                for p in ps:
                    lo, hi = p["from"] - x - p["pre"], p["to"] - x + p["post"]
                    fr[lo:hi] = repaired(fr[lo:hi], p["pre"], p["pre"] + p["to"] - p["from"], p["dissolve"], p["pre"], p["post"])
                for f in fr:
                    enc.stdin.write(f.tobytes())
                enc.stdin.close()
                if enc.wait():
                    raise SystemExit("⛔ تعذّر ترميز %s" % ids)
                seg = new
                for p in ps:
                    print("🩹 %s: الإطارات %d–%d (%s)" % (p["id"], p["from"], p["to"], p.get("why", "")), flush=True)
            lst.append("file '%s'\nduration %.3f\n" % (seg, (y - x) / FPS))
        (tmp / "l.txt").write_text("".join(lst), "utf-8")
        sp.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "l.txt"), "-i", film, "-map", "0:v", "-map", "1:a",
                "-c", "copy", "-movflags", "+faststart", out], check=True)
    verify(film, out, total)


def verify(film: str, out: str, total: int) -> None:
    """العدد والتتابع نفسهما، والملف يُفك كاملًا بلا خطأ، والصوت بصمته كما كانت."""
    o = sp.run([FP, "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time", "-of", "csv=p=0", out], check=True,
               capture_output=True, text=True).stdout.split()
    ts = sorted(float(x.strip(",")) for x in o)
    if len(ts) != total or any(abs(b - a - 1 / FPS) > 0.002 for a, b in zip(ts, ts[1:])):
        raise SystemExit("⛔ تتابع الإطارات اختلّ بعد الإصلاح (%d من %d)" % (len(ts), total))
    e = sp.run([FF, "-v", "error", "-i", out, "-map", "0:v", "-f", "null", "-"], capture_output=True, text=True).stderr.strip()
    if e:
        raise SystemExit("⛔ الفيلم بعد الإصلاح لا يُفك سليمًا: " + e[:300])
    md5 = [sp.run([FF, "-v", "error", "-i", f, "-map", "0:a", "-c", "copy", "-f", "md5", "-"], check=True, capture_output=True,
                  text=True).stdout for f in (film, out)]
    if md5[0] != md5[1]:
        raise SystemExit("⛔ الصوت تغيّر بعد الإصلاح")
    print("✅ الفيلم بعد الإصلاح: %d إطارًا متتابعًا، والصوت كما هو" % total)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--review"]
    run(a[0], json.loads(Path(a[1]).read_text("utf-8"))["patches"], a[2], "--review" in sys.argv)
