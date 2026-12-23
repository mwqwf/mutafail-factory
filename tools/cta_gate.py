# -*- coding: utf-8 -*-
"""بوّابة نداء الاشتراك في وسط الفيلم — أمر المالك 2026-11-23.

كل فيلم جملةٌ منطوقة قصيرة فيها اشتراك وتفعيل الجرس، عند وقفة طبيعية بعد
الدقيقة الرابعة ونحو وسط الفيلم. وتُمنع في أول أربع دقائق (قاعدة الافتتاح باقية).

ومن تشخيص 2026-11-27: تفشل البوّابة إن وعد السيناريو بفيلم مقبل، أو وُضع جسر
الحلقة التالية في آخر 15٪ فقط (موضعه بين 40٪ و55٪).

ثوابت التشويق لا تُخفَّف (أمر المالك 2026-12-17): النداء بعد الدقيقة
الرابعة وفي نافذة 45–65٪ من الفيلم، والجسر في 40–55٪. المتغير هو الموضع
داخل النافذة من فيلم إلى فيلم (تناوبه ضد آخر فيلمين في حارس التمايز).
إن وُجد film_plan.json وجب أن يحمل cta_position_pct وbridge_position_pct
داخل نافذتيهما، وأن يقع الموضع الفعلي في النص داخل النافذة أيضًا.

الاستعمال: python tools/cta_gate.py <مجلد_المشروع>
الخروج 1 عند المانع. إن قصر تقدير المدّة عن أربع دقائق فلا يُطلب الحضور.
"""
from __future__ import annotations

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HARAKAT = re.compile(r"[\u064B-\u0652ٰـ]")
SEC_PER_WORD = 0.60  # يطابق tools/thrill_gate.py (قياس خيبر الفعلي؛ كان 0.46 تقديراً يقصّر الفيلم)


def plain(t: str) -> str:
    return HARAKAT.sub("", t or "").strip()


def words(t: str) -> int:
    return len(plain(t).split())

NO_ASK_BEFORE = 240.0
CTA_MAX_WORDS = 20
# نداء مكتمل: اشترك/اشتركوا + الجرس في الكتلة نفسها
SUB = re.compile(r"اشترك(?:وا|ي)?")
BELL = re.compile(r"الجرس|فع[ِّّ]*ل(?:وا|ي)?(?:\s+ال)?جرس")

# تشخيص 2026-11-27: لا وعد بفيلم مقبل، ولا جسر في الخاتمة وحدها
FUTURE_PROMISE = re.compile(
    r"(الحلقة القادمة|الحلقة التالية|الحلقة المقبلة|"
    r"الفيلم القادم|الفلم القادم|الفيلم التالي|الفلم التالي|"
    r"وعدنا ب|سنرويها? (?:مختصرة )?(?:ضمن|في) حلقة|حلقة قادمة|في حلقة قادمة|"
    r"قادمة قريباً|يُضاف عند نشرها)"
)
BRIDGE = re.compile(
    r"(الحلقة القادمة|الحلقة التالية|الحلقة المقبلة|"
    r"شاهد(?:وا|ي)?(?:\s+أيضا)|انظر(?:وا|ي)? أيضا|"
    r"بقية السلسلة|قائمة (?:التشغيل|السلسلة))"
)
BRIDGE_TAIL = 0.15
# نافذتا الموضع (٪ من مدة الفيلم): ثابتان، والموضع داخلهما هو المتغير
CTA_WINDOW_PCT = (45.0, 65.0)
BRIDGE_WINDOW_PCT = (40.0, 55.0)


def is_cta(text: str) -> bool:
    t = plain(text)
    return bool(SUB.search(t) and BELL.search(t))


def film_blocks(blocks: list[dict]) -> list[dict]:
    return [b for b in blocks if not b.get("reel_only")]


def texts_key(blocks: list[dict]) -> str:
    import hashlib
    return hashlib.sha256("\n".join(b["id"] + "|" + (b.get("text") or "") for b in blocks).encode()).hexdigest()


def write_measured(proj, blocks: list[dict], bt: dict) -> None:
    """أزمنة الكتل على الصوت الفعلي (tools/film_checks.py) مربوطة بنص الكتل وترتيبها، فتُبطل عند أي تغيير."""
    b = film_blocks(blocks)
    with open(os.path.join(str(proj), "block_times.json"), "w", encoding="utf-8") as f:
        json.dump({"texts": texts_key(b), "times": {x["id"]: [round(float(v), 3) for v in bt[x["id"]][:2]] for x in b}}, f, indent=1)


def attach_measured(proj, blocks: list[dict]) -> list[dict]:
    """يضع _t و_end من القياس إن طابق النص؛ وإلا بقي تقدير الكلمات. (خيبر: التقدير 233 ث والفعلي 338 ث للنداء نفسه)"""
    p = os.path.join(str(proj), "block_times.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        if d.get("texts") == texts_key(film_blocks(blocks)):
            for b in blocks:
                if b["id"] in d["times"]:
                    b["_t"], b["_end"] = d["times"][b["id"]]
    return blocks


def starts_of(film: list[dict]) -> tuple[dict, float]:
    if film and all("_t" in b for b in film):
        return {b["id"]: b["_t"] for b in film}, film[-1]["_end"]
    start, t = {}, 0.0
    for b in film:
        start[b["id"]] = t
        t += words(b.get("text") or "") * SEC_PER_WORD
    return start, t


def check_plan_positions(plan: dict | None) -> list[str]:
    """موضعا النداء والجسر المخططان في film_plan.json داخل نافذتيهما.

    plan=None (لا ملف خطة) لا يفرض شيئًا هنا؛ وُجدت خطة وجب الحقلان.
    """
    if plan is None:
        return []
    if not isinstance(plan, dict):
        return ["film_plan.json تالف: ليس كائنًا"]
    errs = []
    for key, (lo, hi), label in (
        ("cta_position_pct", CTA_WINDOW_PCT, "النداء"),
        ("bridge_position_pct", BRIDGE_WINDOW_PCT, "الجسر"),
    ):
        if key not in plan:
            errs.append("film_plan.json بلا %s: موضع %s المخطط يجب أن يكون بين %.0f٪ و%.0f٪" % (key, label, lo, hi))
            continue
        try:
            value = float(plan[key])
        except (TypeError, ValueError):
            errs.append("%s في film_plan.json ليس رقمًا: %r" % (key, plan[key]))
            continue
        if isinstance(plan[key], bool) or not lo <= value <= hi:
            errs.append(
                "موضع %s المخطط %.1f٪ خارج نافذته %.0f–%.0f٪ (ثابت تشويق لا يُخفَّف)"
                % (label, value, lo, hi)
            )
    return errs


def check_blocks(blocks: list[dict], plan: dict | None = None) -> tuple[list[str], list[str]]:
    """وجود النداء بعد الدقيقة الرابعة وغيابه قبلها. الزمن تقديرٌ من الكلمات."""
    errs, warns = check_plan_positions(plan), []
    film = film_blocks(blocks)
    if not film:
        return errs, warns
    start, total = starts_of(film)
    e2, w2 = check_promise_and_bridge(blocks)
    errs.extend(e2)
    warns.extend(w2)

    early = [b["id"] for b in film if start[b["id"]] < NO_ASK_BEFORE and is_cta(b.get("text") or "")]
    if early:
        errs.append(
            "نداء اشتراك أو جرس قبل الدقيقة الرابعة في %s (أمر المالك 2026-11-23): "
            "يُنقل إلى وقفة بعد الدقيقة الرابعة" % ", ".join(early[:5])
        )

    if total <= NO_ASK_BEFORE:
        return errs, warns

    late = [b for b in film if start[b["id"]] >= NO_ASK_BEFORE and is_cta(b.get("text") or "")]
    if not late:
        errs.append(
            "لا نداء اشتراكٍ وتفعيلِ جرس بعد الدقيقة الرابعة (أمر المالك 2026-11-23): "
            "جملة قصيرة نحو «اشترك وفعِّل الجرس» عند وقفة في وسط الفيلم"
        )
        return errs, warns

    for b in late:
        n = words(b.get("text") or "")
        if n > CTA_MAX_WORDS:
            warns.append(
                "نداء الاشتراك في %s طويل (%d كلمة، ≤ %d): يُجعل جملةً قصيرة في وقفة مستقلة"
                % (b["id"], n, CTA_MAX_WORDS)
            )

    lo_pct, hi_pct = CTA_WINDOW_PCT
    if not any(lo_pct <= 100.0 * start[b["id"]] / total <= hi_pct for b in late):
        pct = 100.0 * start[late[0]["id"]] / total
        errs.append(
            "نداء الاشتراك عند ≈%.0f٪ من الفيلم، خارج نافذته %.0f–%.0f٪ بعد الدقيقة الرابعة (ثابت تشويق لا يُخفَّف)"
            % (pct, lo_pct, hi_pct)
        )
    return errs, warns



def check_promise_and_bridge(blocks: list[dict]) -> tuple[list[str], list[str]]:
    """وعد بفيلم مقبل، أو جسر الحلقة في آخر 15٪ فقط (تشخيص 2026-11-27)."""
    errs, warns = [], []
    film = film_blocks(blocks)
    if not film:
        return errs, warns
    start, total = starts_of(film)
    promised = [
        b["id"] for b in film if FUTURE_PROMISE.search(plain(b.get("text") or ""))
    ]
    if promised:
        errs.append(
            "وعد بفيلم أو حلقة قادمة في %s (أمر المالك 2026-11-27): "
            "لا يُوعَد بفيلم مقبل إلا إن استوفى شروط النجاح وأذن المالك به صراحة"
            % ", ".join(promised[:5])
        )
    if total <= 0:
        return errs, warns
    bridges = [b for b in film if BRIDGE.search(plain(b.get("text") or ""))]
    if bridges:
        cutoff = total * (1.0 - BRIDGE_TAIL)
        if not any(start[b["id"]] < cutoff for b in bridges):
            errs.append(
                "جسر الحلقة التالية في آخر 15٪ فقط (تشخيص 2026-11-27): "
                "يُنقل الجسر والبطاقة إلى ما بين 40٪ و55٪ من الفيلم"
            )
        elif not any(
            BRIDGE_WINDOW_PCT[0] / 100.0 * total <= start[b["id"]] <= BRIDGE_WINDOW_PCT[1] / 100.0 * total
            for b in bridges
        ):
            errs.append(
                "جسر الحلقة خارج النطاق 40٪–55٪: الموضع الفعلي يجب أن يقع داخل نافذته (ثابت تشويق لا يُخفَّف)"
            )
    return errs, warns


def load_blocks(proj: str) -> list[dict]:
    p = os.path.join(proj, "blocks.json")
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        return attach_measured(proj, json.load(f))


def load_plan(proj: str) -> tuple[dict | None, str | None]:
    p = os.path.join(proj, "film_plan.json")
    if not os.path.exists(p):
        return None, None
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f), None
    except (OSError, json.JSONDecodeError) as e:
        return None, "film_plan.json تالف: %s" % e


def check_proj(proj: str) -> tuple[list[str], list[str]]:
    plan, plan_err = load_plan(proj)
    errs, warns = check_blocks(load_blocks(proj), plan)
    if plan_err:
        errs.insert(0, plan_err)
    return errs, warns


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print(__doc__)
        return 2
    errs, warns = check_proj(argv[0])
    for w in warns:
        print("⚠️", w)
    for e in errs:
        print("✗", e)
    if errs:
        print("⛔ بوّابة نداء الاشتراك: %d مانع" % len(errs))
        return 1
    print("✅ بوّابة نداء الاشتراك: تجتاز (الحضور والموضع، وبلا وعد بفيلم في الخاتمة)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
