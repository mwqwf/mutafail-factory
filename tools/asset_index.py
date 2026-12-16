# -*- coding: utf-8 -*-
"""فهرس الأصول المنشورة لحارس عدم تكرار الصور والأوصاف والصوت (أمر المالك 2026-12-16).

الفهرس في ops/asset_index/:
  films.json            قائمة الأفلام المفهرسة (ومنها الأفلام المحذوفة من القناة، وتبقى في الفهرس)
  frames.jsonl          إطار كل ثانيتين من كل فلم منشور: الفلم، الثانية، البصمتان، وهل هو بطاقة رقّ، ومسارات اللقطات
  frames/<الفلم>.webp   صور تلك الإطارات 320×180 مجمّعة في ملف واحد لكل فلم (للتحقق الهندسي)
  prompts.jsonl         أوصاف الصور المحفوظة لكل فلم
  audio/<الفلم>.npz     طيف لوغاريتمي (48 نطاقًا، خطوة 0.1 ث) بعد طرح متوسط كل نطاق عبر الزمن
  boilerplate.json      جمل القوالب المتكررة في الأوصاف، تُطرح قبل المقارنة

الاستعمال:
  python tools/asset_index.py add --video-id ID --media film.mp4 --title "..." --channel history [--prompts prompts.json] [--deleted]
  python tools/asset_index.py add-prompts --video-id ID --prompts queue_items.json
  python tools/asset_index.py status
"""
import io, json, os, subprocess, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
INDEX = Path(os.environ.get("MUTAFAIL_ASSET_INDEX") or (ROOT / "ops" / "asset_index"))
STEP = 2.0          # ثانية بين إطارين
FW, FH = 320, 180

# ---------------------------------------------------------------- البصمات الصورية
def _gray(im, w, h):
    from PIL import Image
    return np.asarray(im.convert("L").resize((w, h), Image.LANCZOS), dtype=np.float64)

def dhash(im):
    g = _gray(im, 9, 8)
    bits = (g[:, 1:] > g[:, :-1]).flatten()
    return int("".join("1" if b else "0" for b in bits), 2)

_D = None
def phash(im):
    global _D
    if _D is None:
        n = 32
        k = np.arange(n)
        _D = np.cos(np.pi * (2 * k[None, :] + 1) * k[:, None] / (2 * n))
    g = _gray(im, 32, 32)
    dct = _D @ g @ _D.T
    low = dct[:8, :8].flatten()
    bits = low > np.median(low[1:])
    return int("".join("1" if b else "0" for b in bits), 2)

def ham(a, b):
    return bin(int(a) ^ int(b)).count("1")

def h2s(x):
    return "%016x" % int(x)

def s2h(s):
    return int(s, 16)

# ---------------------------------------------------------------- استخراج الإطارات
def sample_frames(media, step=STEP):
    """يعيد [(الثانية، صورة PIL)] بإطار كل step ثانية، بمقاس 320×180."""
    from PIL import Image
    cmd = ["ffmpeg", "-v", "error", "-i", str(media), "-vf", "fps=1/%g,scale=%d:%d" % (step, FW, FH),
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, check=True, stdout=subprocess.PIPE).stdout
    n = len(raw) // (FW * FH * 3)
    arr = np.frombuffer(raw[: n * FW * FH * 3], np.uint8).reshape(n, FH, FW, 3)
    return [(round(i * step, 2), Image.fromarray(arr[i])) for i in range(n)]

def frame_stats(im):
    g = np.asarray(im.convert("L").resize((160, 90)), dtype=np.float64)
    return float(g.mean()), float(g.std())

def is_blank(im):
    """إطار أسود أو انتقالي لا يُعدّ صورة."""
    m, s = frame_stats(im)
    return m < 18 or s < 9

# ---------------------------------------------------------------- حزم الصور
def pack_write(path, images):
    """يحفظ قائمة صور PIL في ملف واحد: ترويسة JSON بأطوال صور webp ثم البيانات."""
    blobs = []
    for im in images:
        b = io.BytesIO()
        im.convert("RGB").save(b, "WEBP", quality=70)
        blobs.append(b.getvalue())
    head = json.dumps([len(b) for b in blobs]).encode()
    with open(path, "wb") as f:
        f.write(b"AIDX1\n")
        f.write(("%d\n" % len(head)).encode())
        f.write(head)
        for b in blobs:
            f.write(b)

def pack_read(path):
    from PIL import Image
    data = Path(path).read_bytes()
    assert data.startswith(b"AIDX1\n"), path
    p = 6
    q = data.index(b"\n", p)
    n = int(data[p:q])
    lens = json.loads(data[q + 1: q + 1 + n])
    pos = q + 1 + n
    out = []
    for L in lens:
        out.append(Image.open(io.BytesIO(data[pos:pos + L])).convert("RGB"))
        pos += L
    return out

# ---------------------------------------------------------------- الصوت
SR = 16000
WIN = 1024
HOP = 1600  # 0.1 s

def load_audio(media):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(media), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, stdout=subprocess.PIPE).stdout
    return np.frombuffer(raw, np.float32)

def logspec(x, bands=48, fmin=60, fmax=7600):
    if len(x) < WIN:
        return np.zeros((0, bands), np.float32)
    n = 1 + (len(x) - WIN) // HOP
    idx = np.arange(WIN)[None, :] + HOP * np.arange(n)[:, None]
    frames = x[idx] * np.hanning(WIN)[None, :]
    S = np.abs(np.fft.rfft(frames, axis=1)) ** 2
    freqs = np.fft.rfftfreq(WIN, 1 / SR)
    edges = np.geomspace(fmin, fmax, bands + 1)
    B = np.zeros((n, bands), dtype=np.float32)
    for b in range(bands):
        m = (freqs >= edges[b]) & (freqs < edges[b + 1])
        if m.any():
            B[:, b] = S[:, m].mean(axis=1)
    return np.log(B + 1e-10)

def audio_features(x):
    """الطيف اللوغاريتمي بعد طرح متوسط كل نطاق عبر الزمن (CMN)، ومستوى الصوت لكل إطار بالديسيبل."""
    s = logspec(x)
    if len(s) == 0:
        return s, np.zeros(0, np.float32)
    cmn = s - s.mean(axis=0, keepdims=True)
    n = len(s)
    lv = np.array([20 * np.log10(np.sqrt(np.mean(x[i * HOP: i * HOP + WIN] ** 2)) + 1e-9) for i in range(n)], np.float32)
    return cmn.astype(np.float32), lv

def audio_save(path, cmn, lv):
    q = np.clip(np.round(cmn * 8), -127, 127).astype(np.int8)
    np.savez_compressed(path, s=q, lv=lv.astype(np.float16))

def audio_load(path):
    z = np.load(path)
    return z["s"].astype(np.float32) / 8.0, z["lv"].astype(np.float32)

# ---------------------------------------------------------------- قراءة الفهرس
def read_jsonl(p):
    p = Path(p)
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]

def write_jsonl(p, rows):
    Path(p).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")

def films(index=INDEX):
    p = Path(index) / "films.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}

def load_frames(index=INDEX, with_images=True):
    rows = read_jsonl(Path(index) / "frames.jsonl")
    images = {}
    if with_images:
        for vid in sorted({r["film"] for r in rows}):
            images[vid] = pack_read(Path(index) / "frames" / (vid + ".webp"))
    return rows, images

def load_prompts(index=INDEX):
    return read_jsonl(Path(index) / "prompts.jsonl")

# ---------------------------------------------------------------- البطاقات (رقّ مكتوب)
def _cv():
    import cv2
    return cv2

def card_feats(im_bgr):
    cv2 = _cv()
    p, f = _paper_mask(im_bgr)
    if p is None or f < 0.12:
        return None
    ys, xs = np.nonzero(p)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    h, w = im_bgr.shape[:2]
    rect = p[y0:y1 + 1, x0:x1 + 1].mean()
    g = cv2.cvtColor(im_bgr, cv2.COLOR_BGR2GRAY)
    outside = ~p
    dark_out = float((g[outside] < 70).mean()) if outside.any() else 0.0
    aspect = (x1 - x0 + 1) / max(1, (y1 - y0 + 1))
    return dict(f=float(f), aspect=float(aspect), rect=float(rect), dark_out=dark_out)

def is_card(im_bgr):
    c = card_feats(im_bgr)
    return bool(c and c["rect"] >= 0.70 and c["dark_out"] >= 0.45 and c["aspect"] >= 2.3 and 0.15 <= c["f"] <= 0.45)

def _paper_mask(im):
    cv2 = _cv()
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB)
    L = lab[..., 0]; b = lab[..., 2]
    m = ((L > 140) & (b > 140)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab_, st, _ = cv2.connectedComponentsWithStats(m)
    if n <= 1:
        return None, 0.0
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    p = (lab_ == i).astype(np.uint8)
    cnts, _ = cv2.findContours(p, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    q = np.zeros_like(p)
    cv2.drawContours(q, cnts, -1, 1, -1)
    return q > 0, float(q.mean())

# ---------------------------------------------------------------- الإضافة
def _prompts_from(path):
    path = Path(path)
    out = []
    if path.is_dir():
        for f in sorted(path.glob("*.txt")):
            out.append((f.stem, f.read_text(encoding="utf-8")))
        return out
    d = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(d, dict):
        for k in ("items", "prompts", "queue", "images"):
            if isinstance(d.get(k), list):
                d = d[k]
                break
        else:
            d = [dict(v, id=k) if isinstance(v, dict) else {"id": k, "prompt": v} for k, v in d.items()]
    for i, it in enumerate(d):
        if isinstance(it, str):
            out.append((str(i), it))
        elif isinstance(it, dict):
            t = it.get("prompt") or it.get("image_prompt") or it.get("text")
            if t:
                out.append((str(it.get("id") or it.get("shot") or it.get("file") or i), t))
    return out

def add_prompts(vid, path, index=INDEX, replace=True):
    rows = load_prompts(index)
    if replace:
        rows = [r for r in rows if r["film"] != vid]
    have = {(r["film"], r["id"]) for r in rows}
    n = 0
    for pid, t in _prompts_from(path):
        if (vid, pid) in have:
            continue
        rows.append({"film": vid, "id": pid, "text": t})
        n += 1
    write_jsonl(Path(index) / "prompts.jsonl", rows)
    return n

def add_film(vid, media, title="", channel="", deleted=False, prompts=None, index=INDEX):
    index = Path(index)
    (index / "frames").mkdir(parents=True, exist_ok=True)
    (index / "audio").mkdir(parents=True, exist_ok=True)
    import cv2
    fr = sample_frames(media)
    rows = [r for r in read_jsonl(index / "frames.jsonl") if r["film"] != vid]
    new = []
    for k, (t, im) in enumerate(fr):
        bgr = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
        m, s = frame_stats(im)
        new.append({"film": vid, "k": k, "t": t, "p": h2s(phash(im)), "d": h2s(dhash(im)),
                    "blank": bool(is_blank(im)), "card": bool(is_card(bgr)), "mean": round(m, 1)})
    pack_write(index / "frames" / (vid + ".webp"), [im for _, im in fr])
    write_jsonl(index / "frames.jsonl", rows + new)
    cmn, lv = audio_features(load_audio(media))
    audio_save(index / "audio" / (vid + ".npz"), cmn, lv)
    F = films(index)
    F[vid] = {"title": title, "channel": channel, "deleted_from_channel": bool(deleted), "frames": len(new),
              "audio_seconds": round(len(cmn) / 10.0, 1)}
    (index / "films.json").write_text(json.dumps(F, ensure_ascii=False, indent=1), encoding="utf-8")
    if prompts:
        add_prompts(vid, prompts, index)
    rebuild_boilerplate(index)
    return len(new)

def rebuild_boilerplate(index=INDEX):
    import collections, re
    rows = load_prompts(index)
    df = collections.Counter()
    for r in rows:
        df.update({s.strip().lower() for s in re.split(r"(?<=[.;:])\s+", r["text"] or "") if s.strip()})
    boiler = sorted(s for s, c in df.items() if c >= 4)
    (Path(index) / "boilerplate.json").write_text(json.dumps(boiler, ensure_ascii=False, indent=0), encoding="utf-8")

def status(index=INDEX):
    index = Path(index)
    F = films(index)
    fr = read_jsonl(index / "frames.jsonl")
    pr = load_prompts(index)
    au = sorted((index / "audio").glob("*.npz")) if (index / "audio").exists() else []
    size = sum(p.stat().st_size for p in index.rglob("*") if p.is_file()) if index.exists() else 0
    return {"films": len(F), "deleted_kept": sum(1 for v in F.values() if v.get("deleted_from_channel")),
            "frames": len(fr), "frames_used": sum(1 for r in fr if not r["blank"]), "prompts": len(pr),
            "audio_films": len(au), "audio_seconds": round(sum(v.get("audio_seconds", 0) for v in F.values()), 1),
            "size_mb": round(size / 1e6, 1)}

def main(argv=None):
    import argparse
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = a.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add")
    p.add_argument("--video-id", required=True)
    p.add_argument("--media", required=True)
    p.add_argument("--title", default="")
    p.add_argument("--channel", default="")
    p.add_argument("--prompts")
    p.add_argument("--deleted", action="store_true")
    p = sub.add_parser("add-prompts")
    p.add_argument("--video-id", required=True)
    p.add_argument("--prompts", required=True)
    sub.add_parser("status")
    ns = a.parse_args(argv)
    if ns.cmd == "add":
        n = add_film(ns.video_id, ns.media, ns.title, ns.channel, ns.deleted, ns.prompts)
        print("أُضيف %s: %d إطارًا" % (ns.video_id, n))
    elif ns.cmd == "add-prompts":
        print("أُضيف %d وصفًا" % add_prompts(ns.video_id, ns.prompts))
    print(json.dumps(status(), ensure_ascii=False))
    return 0

if __name__ == "__main__":
    sys.exit(main())
