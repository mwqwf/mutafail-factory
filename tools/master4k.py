# -*- coding: utf-8 -*-
"""الإخراج النهائي بترميز يوتيوب 3840×2160 الذي يفرضه حارس 4K، ومعه نسخة 1080 للمراجعة وفيسبوك.

كان المونتاج يخرج 1920×1080 بفاصل مفتاحي 250 إطاراً، فيرفضه حارس الرفع دائماً (خيبر 2026-12-22؛ وعمّورية رُفع بتجاوز).
قيم الترميز من tools/data/media4k_rules.json نفسها (export_preset)، فلا نسختان من القاعدة.
الصورة تُصيَّر بـ1080 ثم تُكبَّر ×2 (Lanczos)، والشعار يُركَّب بعد التكبير بدقته الكاملة.
"""
from __future__ import annotations

import subprocess as sp

import film_checks
import media4k_guard
from envpaths import FF


def cmd(silent: str, audio: str, logo: str, out: str, review: str, fps: int = 25) -> list:
    x, y, d = film_checks.LOGO
    preset = media4k_guard.preset(fps).split()
    i = preset.index("-c:a")
    vid, aud = preset[:i], preset[i:]
    g = ("[0:v]split=2[a][b];"
         "[a]scale=3840:2160:flags=lanczos[u];[2:v]scale=%d:%d[l4];[u][l4]overlay=%d:%d:format=auto[v4];"
         "[2:v]scale=%d:%d[l1];[b][l1]overlay=%d:%d:format=auto[v1]" % (2 * d, 2 * d, 2 * x, 2 * y, d, d, x, y))
    return ([FF, "-v", "error", "-y", "-i", silent, "-i", audio, "-i", logo, "-filter_complex", g,
             "-map", "[v4]", "-map", "1:a", "-preset", "veryfast"] + vid + aud + ["-shortest", out,
             "-map", "[v1]", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", review])


def render(silent, audio, logo, out, review, fps=25) -> None:
    sp.run(cmd(silent, audio, logo, out, review, fps), check=True)
