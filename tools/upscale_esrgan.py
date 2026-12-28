"""التكبير الذكي ×2 منفصلاً عن توليد الصور (أمر المالك 2026-12-19: «افصل التكبير عن توليد الصور»).

كوديكس يولّد الصورة بمقاس أداته الأصلي (1672×941) ويرفعها إلى `raw/<الاسم>` في مجلد الفيلم بمستودع الصور،
مع سجل مراجعتها في image_review.json. ثم تكبّرها هذه الأداة بنموذج RealESRGAN_x2plus وحده (لا تمطيط) إلى
`images/<الاسم>` بالمقاس النهائي، وتكتب سجل `upscale` و`size`، وتحذف الأصل بعد التحقق.

    python3 tools/upscale_esrgan.py process <مستودع_الصور>/<المجلد> [--weights ملف] [--watch دقائق]

يعمل على المعالج (نحو 45 ث للصورة على 4 أنوية). يحتاج torch وأوزان RealESRGAN_x2plus الرسمية
(تُنزَّل من إصدار Real-ESRGAN v0.2.1 ويُتحقق من بصمتها). لا يدفع إلى git: الإيداع والدفع على الجلسة.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

from PIL import Image

TOOL = "RealESRGAN_x2plus"
WEIGHTS_URL = "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.1/RealESRGAN_x2plus.pth"
WEIGHTS_SHA256 = "49fafd45f8fd7aa8d31ab2a22d14d91b536c34494a5cfe31eb5d89c2fa266abb"
MAX_BYTES = 1_500_000      # حدّ الصورة المكبّرة في مستودع الصور (أمر المالك 2026-12-19)
EXTS = (".jpg", ".jpeg", ".png")


def weights(path: Path) -> Path:
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(WEIGHTS_URL, path)
    h = hashlib.sha256(path.read_bytes()).hexdigest()
    if h != WEIGHTS_SHA256:
        raise SystemExit(f"⛔ بصمة الأوزان {h} لا تطابق الرسمية")
    return path


def load_model(path: Path):
    """RRDBNet بمعاملات RealESRGAN_x2plus (23 كتلة، 64 قناة، إدخال مفكوك ×2)."""
    import torch
    import torch.nn as nn
    import torch.nn.functional as F

    class RDB(nn.Module):
        def __init__(s, nf=64, gc=32):
            super().__init__()
            s.conv1 = nn.Conv2d(nf, gc, 3, 1, 1); s.conv2 = nn.Conv2d(nf + gc, gc, 3, 1, 1)
            s.conv3 = nn.Conv2d(nf + 2 * gc, gc, 3, 1, 1); s.conv4 = nn.Conv2d(nf + 3 * gc, gc, 3, 1, 1)
            s.conv5 = nn.Conv2d(nf + 4 * gc, nf, 3, 1, 1); s.l = nn.LeakyReLU(0.2, True)

        def forward(s, x):
            x1 = s.l(s.conv1(x)); x2 = s.l(s.conv2(torch.cat((x, x1), 1)))
            x3 = s.l(s.conv3(torch.cat((x, x1, x2), 1))); x4 = s.l(s.conv4(torch.cat((x, x1, x2, x3), 1)))
            return s.conv5(torch.cat((x, x1, x2, x3, x4), 1)) * 0.2 + x

    class RRDB(nn.Module):
        def __init__(s):
            super().__init__(); s.rdb1 = RDB(); s.rdb2 = RDB(); s.rdb3 = RDB()

        def forward(s, x):
            return s.rdb3(s.rdb2(s.rdb1(x))) * 0.2 + x

    class Net(nn.Module):
        def __init__(s, nf=64):
            super().__init__()
            s.conv_first = nn.Conv2d(12, nf, 3, 1, 1); s.body = nn.Sequential(*[RRDB() for _ in range(23)])
            s.conv_body = nn.Conv2d(nf, nf, 3, 1, 1); s.conv_up1 = nn.Conv2d(nf, nf, 3, 1, 1)
            s.conv_up2 = nn.Conv2d(nf, nf, 3, 1, 1); s.conv_hr = nn.Conv2d(nf, nf, 3, 1, 1)
            s.conv_last = nn.Conv2d(nf, 3, 3, 1, 1); s.l = nn.LeakyReLU(0.2, True)

        def forward(s, x):
            f = s.conv_first(F.pixel_unshuffle(x, 2)); f = f + s.conv_body(s.body(f))
            f = s.l(s.conv_up1(F.interpolate(f, scale_factor=2, mode="nearest")))
            f = s.l(s.conv_up2(F.interpolate(f, scale_factor=2, mode="nearest")))
            return s.conv_last(s.l(s.conv_hr(f)))

    m = Net()
    sd = torch.load(path, map_location="cpu")
    m.load_state_dict(sd.get("params_ema", sd.get("params", sd)), strict=True)
    return m.eval().to(memory_format=torch.channels_last)     # أسرع 14٪ على المعالج بالناتج نفسه


def openvino_model(model, n=276):
    """النموذج نفسه بأوزانه نفسها على OpenVINO بنصف الدقة، للمعالج ذي وحدة المصفوفات (amx_bf16): نحو سبعة أضعاف السرعة،
    والفرق عن الأصل نحو ثلث درجة من 255 في المتوسط (قيس 2026-12-28). يعيد None إن غاب المعالج أو المكتبة فيبقى torch."""
    try:
        if "amx_bf16" not in Path("/proc/cpuinfo").read_text(encoding="utf-8"):
            return None
        import openvino as ov
        from openvino import opset13 as o
    except (OSError, ImportError):
        return None
    import numpy as np
    import torch
    w = {k: v.contiguous(memory_format=torch.contiguous_format).numpy() if v.ndim == 4 else v.numpy() for k, v in model.state_dict().items()}
    k = lambda a, t=np.float32: o.constant(np.array(a, t))

    def conv(x, name):
        y = o.convolution(x, o.constant(w[name + ".weight"]), [1, 1], [1, 1], [1, 1], [1, 1])
        return o.add(y, o.constant(w[name + ".bias"].reshape(1, -1, 1, 1)))

    lrelu = lambda x: o.prelu(x, k([.2]))
    residual = lambda y, x: o.add(o.multiply(y, k(.2)), x)
    double = lambda x: o.interpolate(x, k([2, 2]), "nearest", "scales", [0] * 4, [0] * 4, "asymmetric", "floor", axes=k([2, 3], np.int64))

    def rdb(x, name):
        c = [x]
        for i in range(1, 5):
            c.append(lrelu(conv(o.concat(c, 1) if i > 1 else x, "%s.conv%d" % (name, i))))
        return residual(conv(o.concat(c, 1), name + ".conv5"), x)

    inp = o.parameter([1, 3, n, n], np.float32)
    f = f0 = conv(o.space_to_depth(inp, "depth_first", 2), "conv_first")
    for b in range(23):
        g = f
        for r in (1, 2, 3):
            g = rdb(g, "body.%d.rdb%d" % (b, r))
        f = residual(g, f)
    f = o.add(f0, conv(f, "conv_body"))
    f = lrelu(conv(double(f), "conv_up1"))
    f = lrelu(conv(double(f), "conv_up2"))
    net = ov.Model([conv(lrelu(conv(f, "conv_hr")), "conv_last")], [inp])
    run = ov.Core().compile_model(net, "CPU", {"INFERENCE_PRECISION_HINT": "bf16", "PERFORMANCE_HINT": "LATENCY"})

    def call(t):
        h, v = t.shape[2], t.shape[3]                          # بلاطة الحافة تُكمل بمرآتها ثم يُقصّ الزائد
        q = torch.nn.functional.pad(t, (0, n - v, 0, n - h), mode="reflect") if (h, v) != (n, n) else t
        return torch.from_numpy(run(q.contiguous().numpy())[0].copy())[:, :, :h * 2, :v * 2]
    return call


def esrgan_x2(model):
    """دالة تكبير ×2 ببلاطات 256 وحشوة 10 (لا خياطة ظاهرة)."""
    import numpy as np
    import torch
    import torch.nn.functional as F
    fast = openvino_model(model)

    @torch.inference_mode()
    def up(img: Image.Image, tile=256, pad=10) -> Image.Image:
        x = torch.from_numpy(np.asarray(img.convert("RGB"), dtype=np.float32) / 255.0).permute(2, 0, 1)[None]
        _, _, H, W = x.shape
        out = torch.zeros(1, 3, H * 2, W * 2)
        for y in range(0, H, tile):
            for x0 in range(0, W, tile):
                ys, xs = max(y - pad, 0), max(x0 - pad, 0)
                t = x[:, :, ys:min(y + tile + pad, H), xs:min(x0 + tile + pad, W)]
                ph, pw = t.shape[2] % 2, t.shape[3] % 2
                if ph or pw:
                    t = F.pad(t, (0, pw, 0, ph), mode="reflect")
                o = fast(t) if fast and min(t.shape[2:]) > 138 else model(t.contiguous(memory_format=torch.channels_last))
                th, tw = min(tile, H - y), min(tile, W - x0)
                ty, tx = y - ys, x0 - xs
                out[:, :, y * 2:(y + th) * 2, x0 * 2:(x0 + tw) * 2] = o[:, :, ty * 2:(ty + th) * 2, tx * 2:(tx + tw) * 2]
        a = (out[0].clamp(0, 1).permute(1, 2, 0).numpy() * 255).round().astype("uint8")
        return Image.fromarray(a)
    return up


def process(folder: Path, upscale) -> list[str]:
    """يكبّر كل ما في raw/ إلى images/ ويسجّله. يعيد أسماء ما أُنجز. لا يمسّ ما في images/ من قبل."""
    raw = folder / "raw"
    files = sorted(p for p in raw.iterdir() if p.suffix.lower() in EXTS) if raw.is_dir() else []
    if not files:
        return []
    rev_p = folder / "image_review.json"
    review = json.loads(rev_p.read_text(encoding="utf-8")) if rev_p.exists() else {}
    done = []
    for src in files:
        with Image.open(src) as im:
            im.load(); native = im.size; out = upscale(im)
        if out.size != (native[0] * 2, native[1] * 2):
            raise SystemExit(f"⛔ {src.name}: الناتج {out.size} ليس ضعف الأصل {native}")
        dst = folder / "images" / src.name
        dst.parent.mkdir(parents=True, exist_ok=True)
        tmp = dst.with_name(dst.name + ".tmp")
        out.save(tmp, format="PNG" if dst.suffix.lower() == ".png" else "JPEG", quality=85)
        for q in (80, 75):     # حدّ 1.5 م.ب للمكبّرة
            if os.path.getsize(tmp) <= MAX_BYTES or dst.suffix.lower() == ".png":
                break
            out.save(tmp, format="JPEG", quality=q)
        if os.path.getsize(tmp) > MAX_BYTES:
            tmp.unlink(); raise SystemExit(f"⛔ {src.name}: أكبر من 1.5 م.ب بعد التكبير")
        with Image.open(tmp) as chk:
            chk.load(); final = chk.size
        os.replace(tmp, dst)
        e = review.setdefault(src.name, {})
        e["upscale"] = {"tool": TOOL, "from": list(native)}
        e["size"] = list(final)
        # السجل يُكتب بعد كل صورة لا آخر الدفعة: إيقاف الأداة في منتصفها (مهلة الجلسة) كان يُضيع سجلات ما حُذف أصله
        rev_p.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        src.unlink()
        done.append(src.name)
        print("✓", src.name, native, "→", final, flush=True)
    return done


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("process")
    p.add_argument("folder", type=Path)
    p.add_argument("--weights", type=Path, default=Path.home() / ".cache/esrgan/RealESRGAN_x2plus.pth")
    p.add_argument("--watch", type=float, default=0, help="راقب raw/ حتى تمضي هذه الدقائق بلا جديد")
    a = ap.parse_args(argv)
    up = esrgan_x2(load_model(weights(a.weights)))
    idle_since = time.monotonic()
    while True:
        if process(a.folder, up):
            idle_since = time.monotonic()
        if not a.watch or time.monotonic() - idle_since > a.watch * 60:
            return 0
        time.sleep(60)


if __name__ == "__main__":
    sys.exit(main())
