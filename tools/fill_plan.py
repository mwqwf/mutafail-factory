# -*- coding: utf-8 -*-
"""خطة تكملة اللقطات التي يقصر مقطعها الحيّ عن كلامها (مراجعة خيبر 2026-12-22).

كان المونتاج يكمل النقص بحركة عمق على الصورة الأصلية، فيقفز المشهد إلى أوّله: فارسٌ اقترب ثم عاد بعيداً فجأة.
الآن: يُؤخذ أوّلاً ما لم يُعرض من مقاطع الصورة نفسها في لقطات أخرى (قطعٌ بين زاويتين حيّتين بلا تكرار)، ثم يكمَّل
الباقي بدفعة كاميرا هادئة تبدأ من آخر إطار معروض، فلا قفزة. ولا تُستعار صورة لقطة أخرى (أمر المالك 2026-11-27).

الدالة plan حساب خالص يستعمله المونتاج وحارس التزامن المبكر معاً، فيُعرف النقص بعد الصوت لا بعد المونتاج.
"""
from __future__ import annotations

SLOW_MAX = 1.15     # لا إبطاء فوقه (أمر المالك 2026-10-03)
MIN_PIECE = 1.5     # أقصر قطعة حيّة تستحق قطعاً
GUARD = 0.12        # هامش عند طرفَي الجزء غير المعروض


def plan(shots: list, need: dict, have: dict) -> dict:
    """shots: لقطات بحقلي id وfile · need: طول كل لقطة بمقبضيها · have: مدة مقطعها الحيّ (الغائب بلا مقطع).
    يعيد {id: [(النوع، معرّف المقطع، البداية فيه، المدة على الشاشة، معامل الإبطاء)]}، والنوع clip أو tail."""
    used, out = {}, {}
    for s in shots:
        i = s["id"]
        if i in have and i in need:
            used[i] = min(have[i], need[i])
    files = {}
    for s in shots:
        if s["id"] in have:
            files.setdefault(s.get("file"), []).append(s["id"])
    for s in shots:
        i = s["id"]
        if i not in used:
            continue
        k = min(SLOW_MAX, max(1.0, need[i] / have[i]))
        first = min(need[i], have[i] * k)
        parts, rest = [("clip", i, 0.0, first, k)], need[i] - first
        last = i
        while rest >= MIN_PIECE:
            free = [(have[j] - used[j] - 2 * GUARD, j) for j in files.get(s.get("file"), [])
                    if j != i and j != last and have[j] - used[j] - 2 * GUARD >= MIN_PIECE]
            if not free:
                break
            left, j = max(free)
            k2 = min(SLOW_MAX, max(1.0, rest / left))
            d = min(rest, left * k2)
            parts.append(("clip", j, used[j] + GUARD, d, k2))
            used[j] += d / k2 + GUARD
            rest -= d
            last = j
        if rest > 1e-3:
            parts.append(("tail", last, 0.0, rest, 1.0))
        out[i] = parts
    return out


def tail_seconds(parts: list) -> float:
    return sum(p[3] for p in parts if p[0] == "tail")
