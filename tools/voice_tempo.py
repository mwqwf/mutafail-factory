# -*- coding: utf-8 -*-
"""سرعة صوت الفيلم من مصدر واحد: publish.json ← "voice_tempo". أمر المالك 2026-12-29 بعد صدى بابليون.

1.0 تعني التسجيل كما خرج من المولّد، بلا أي مدّ أو ضغط (وهو المطلوب لكل فيلم جديد). والغائب 1.05 كما صُنعت الأفلام السابقة، فلا يتغير توقيتها.
⛔ لا إبطاء البتة (أقل من 1): أدوات المدّ (rubberband وphase vocoder) تلطّخ الحروف فتُسمع صدى. قيس في بابليون: 0.77 ← 0.36.
الإيقاع يُضبط بالوقفات وبتوجيه الأداء، لا بمدّ الصوت. الحارس tools/voice_first.py يقيس اللطخة على ملفات الكتل.
"""
import json
import os

OLD, FASTEST = 1.05, 1.08


def of(proj) -> float:
    try:
        with open(os.path.join(str(proj), "publish.json"), encoding="utf-8") as f:
            t = float(json.load(f).get("voice_tempo") or OLD)
    except (OSError, ValueError, AttributeError):
        return OLD
    if not 1.0 <= t <= FASTEST:
        raise SystemExit("⛔ voice_tempo=%s خارج 1.0–%s: الإبطاء يصنع صدى، والإيقاع بالوقفات" % (t, FASTEST))
    return t


def chain(proj, custom: str | None = None) -> str:
    """سلسلة معالجة صوت الراوي. custom (publish.json: voice_filter) يبقى له ما بعد atempo."""
    t = of(proj)
    rest = (custom or "adeclick,dynaudnorm")
    if rest.startswith("atempo="):
        rest = rest.split(",", 1)[1] if "," in rest else "adeclick"
    if not rest.startswith("adeclick"):
        raise SystemExit("⛔ سلسلة الصوت يجب أن تبدأ بـadeclick بعد السرعة (درس الطقطقة)")
    bad = [w for w in ("aecho", "rubberband", "areverse", "chorus", "flanger", "afir", "atempo") if w in rest]
    if bad:
        raise SystemExit("⛔ مرشّح يصنع صدى أو يلطّخ الكلام في voice_filter: " + "، ".join(bad))
    return rest if t == 1.0 else "atempo=%g,%s" % (t, rest)
