# -*- coding: utf-8 -*-
"""الإخراج النهائي بترميز يوتيوب 3840×2160 الذي يفرضه حارس 4K، ومعه نسخة 1080 للمراجعة وفيسبوك.

كان المونتاج يخرج 1920×1080 بفاصل مفتاحي 250 إطاراً، فيرفضه حارس الرفع دائماً (خيبر 2026-12-22؛ وعمّورية رُفع بتجاوز).
قيم الترميز من tools/data/media4k_rules.json نفسها (export_preset)، فلا نسختان من القاعدة.
الصورة تُصيَّر بـ1080 ثم تُكبَّر ×2 (Lanczos)، والشعار يُركَّب بعد التكبير بدقته الكاملة.
"""
from __future__ import annotations

import hashlib
import json
import subprocess as sp
import sys
from pathlib import Path

import film_checks
import media4k_guard
from envpaths import FF


def lift(film: str) -> float:
    """أصغر رفع إضاءة (gamma) يبلغ حدّ حارس التلفاز بهامش. خيبر 2026-12-22: ليل الفيلم 0.296 والحد 0.30، فرُفض بعد اكتماله؛
    فصار يُقاس ويُعالج في الإخراج نفسه. يعيد 1.0 إن كان الفيلم مضيئًا، والحارس يحكم على الناتج بحدوده كما هي."""
    import numpy as np
    r = media4k_guard.rules()["tv"]
    need, cap, dark = r["median_luma"]["value"] + 0.035, r["max_dark_share"]["value"] * 0.75, r["max_dark_share"]["dark_luma"]
    raw = sp.run([FF, "-v", "error", "-i", str(film), "-an", "-vf", "select='not(mod(n\\,104))',scale=480:270,format=gray",
                  "-vsync", "vfr", "-f", "rawvideo", "-"], check=True, capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 270, 480) / 255.0
    g = 1.0
    while g < 1.25:
        m = np.sort((a ** (1 / g)).mean(axis=(1, 2)))
        if m[len(m) // 2] >= need and (m < dark).mean() <= cap:
            break
        g = round(g + 0.02, 2)
    print("💡 رفع الإضاءة:", g, flush=True)
    return g


def lut(g: float) -> str:
    """على مدى الفيديو المحدود (16–235)، فيبقى الأسود أسود والأبيض أبيض."""
    return "" if g == 1.0 else "format=yuv420p,lutyuv=y='clip(16+219*pow(max(val-16,0)/219,1/%.2f),16,235)'," % g


def cmd(silent: str, audio: str, logo: str, out: str, review: str, fps: int = 25, g: float = 1.0) -> list:
    x, y, d = film_checks.LOGO
    preset = media4k_guard.preset(fps).split()
    i = preset.index("-c:a")
    vid, aud = preset[:i], preset[i:]
    fc = ("[0:v]%ssplit=2[a][b];" % lut(g) +
         "[a]scale=3840:2160:flags=lanczos[u];[2:v]scale=%d:%d[l4];[u][l4]overlay=%d:%d:format=auto[v4];"
         "[2:v]scale=%d:%d[l1];[b][l1]overlay=%d:%d:format=auto[v1]" % (2 * d, 2 * d, 2 * x, 2 * y, d, d, x, y))
    return ([FF, "-v", "error", "-y", "-i", silent, "-i", audio, "-i", logo, "-filter_complex", fc,
             "-map", "[v4]", "-map", "1:a", "-preset", "veryfast"] + vid + aud + ["-shortest", out,
             "-map", "[v1]", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", review])


def render(silent, audio, logo, out, review, fps=25) -> None:
    sp.run(cmd(silent, audio, logo, out, review, fps, lift(silent)), check=True)


def upscale_cmd(review: str, out: str, fps: int = 25, g: float = 1.0) -> list:
    """نسخة المراجعة 1080 إلى أصل 4K بالترميز نفسه (الشعار فيها)."""
    preset = media4k_guard.preset(fps).split()
    i = preset.index("-c:a")
    return ([FF, "-v", "error", "-y", "-i", review, "-map", "0:v", "-map", "0:a", "-vf", lut(g) + "scale=3840:2160:flags=lanczos",
             "-preset", "veryfast"] + preset[:i] + preset[i:] + [out])


def _sha(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def from_review(review: Path, proj: Path) -> None:
    """يعيد أصل 4K من نسخة المراجعة التي عوينت حين لا أصل محفوظ، بعد إصلاح مواضعها (film_patch.json).

    خيبر 2026-12-22: خُتم الشوط بلا حمولة لأن اسم المصغّرة لم يُعرف، فضاع أصل 4K مع العدّاء. والصورة تُصيَّر أصلًا بـ1080 ثم تُكبَّر،
    فالفرق جيل ترميز واحد عالي الجودة."""
    import film_patch
    spec = proj / "film_patch.json"
    cfg = json.loads(spec.read_text("utf-8"))
    src = _sha(review)
    if src != cfg["film_sha256"]:
        raise SystemExit("⛔ نسخة المراجعة ليست المسمّاة في film_patch.json: " + src)
    fixed = proj / "film_1080.mp4"
    film_patch.run(str(review), cfg["patches"], str(fixed), review=True)
    sp.run(upscale_cmd(str(fixed), str(proj / "film.mp4"), g=lift(str(fixed))), check=True)
    (proj / "master_source.json").write_text(json.dumps({"source_sha256": src, "patch_sha256": _sha(spec)}), "utf-8")


def patch_master(proj: Path) -> bool:
    """يصلح مواضع film_patch.json في أصل 4K المحفوظ نفسه (الهرمزان 2026-12-23): لا تكبير ثانٍ ولا إعادة مونتاج.

    يعيد False إن كان الأصل مصلحًا من قبل أو لا يخصه الإصلاح."""
    import film_patch
    spec, film = proj / "film_patch.json", proj / "film.mp4"
    cfg, src = json.loads(spec.read_text("utf-8")), _sha(film)
    if src != cfg["film_sha256"]:
        print("↻ الأصل ليس المسمّى في film_patch.json، فلا إصلاح: " + src)
        return False
    tmp = proj / "film_patched.mp4"
    film_patch.run(str(film), cfg["patches"], str(tmp))
    tmp.replace(film)
    sp.run([FF, "-v", "error", "-y", "-i", str(film), "-vf", "scale=1920:1080:flags=lanczos", "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(proj / "film_1080.mp4")],
           check=True)
    (proj / "master_source.json").write_text(json.dumps({"source_sha256": src, "patch_sha256": _sha(spec)}), "utf-8")
    return True


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "from-review":
        from_review(Path(sys.argv[2]), Path(sys.argv[3]).resolve())
    elif len(sys.argv) == 3 and sys.argv[1] == "patch":
        raise SystemExit(0 if patch_master(Path(sys.argv[2]).resolve()) else 3)
    else:
        raise SystemExit("الاستعمال: master4k.py from-review REVIEW_1080.mp4 PROJECT | master4k.py patch PROJECT")
