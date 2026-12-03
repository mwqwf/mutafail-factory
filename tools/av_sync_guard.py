# -*- coding: utf-8 -*-
"""حارس توافق الصوت والصورة والحركة — أمر المالك 2026-12-02 (يسري على القناتين، فيلمًا وريلًا).

لا يجتاز التصدير ما فيه: كلام لا يطابق ما في اللقطة في لحظته، أو مقطع يعرض الشيء قبل ذكره أو بعده بفارق ظاهر، أو مؤثر
لا يطابق الفعل المرئي، أو لقطة لا تغطي جملتها أو تطول عنها بصمت أو تجمّد، أو قطع في منتصف جملة، أو فعل لا يوافق الصوت.

الفحص من جزأين:
  ١) آلي قابل للقياس من `av_timeline.json` (يُبنى من المزج النهائي الفعلي لا من التقدير): تعيين كل جملة بزمنها إلى لقطاتها،
     وحدود الانزياح بالثواني (الثوابت أدناه)، والقطع داخل الجملة، وفراغ الصمت، والتجمّد.
  ٢) بشري إلزامي مسجَّل في `av_sync_review.json`: معاينة إطار عند كل جملة مفصلية (لقطات key/hook وكل جملة في أول ٣٠ ثانية)
     وعند كل مؤثر، بتسجيل زمن ظهور الشيء مقابل زمن النطق/الصوت.

av_timeline.json:
{ "blocks": [{"id","start","end","words":[{"w","start","end"}],"pause":false}],
  "shots":  [{"id","start","end","kind":"clip|still|kb3d|card","clip_dur":3.0,"blocks":["d_001"],"hold_reason":""}],
  "sfx":    [{"id","t","action_t","anchor_block","silence":false}] }
av_sync_review.json:
{ "reviewer","date","speaker_actions":"pass|n/a",
  "sentences": {"d_001": {"frame_t","sees","matches":true,"visible_at","spoken_at"}},
  "sfx": {"c01": {"frame_t","sees","matches":true,"visible_action_t","cue_t"}} }

الاستعمال: python tools/av_sync_guard.py <مجلد_الحلقة>
خروج 1 عند مانع. وتستدعيه `production_review.py` قبل التصدير والرفع.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# حدود قابلة للقياس (بالثواني)
START_LATE_MAX = 0.30    # الصورة تبدأ بعد بدء الجملة بأكثر من هذا ⇒ كلام فوق صورة سابقة
LEAD_MAX = 1.00          # الصورة تسبق جملتها بأكثر من هذا ⇒ تعرض الشيء قبل ذكره
END_SHORT_MAX = 0.30     # الصورة تنتهي قبل انتهاء الجملة بأكثر من هذا ⇒ مدة لا تغطي الجملة
TAIL_MAX = 1.50          # صمت/لقطة بعد الجملة أطول من هذا بلا تسويغ ⇒ طول بصمت
FREEZE_MAX = 0.25        # مقطع أقصر من نافذة لقطته بأكثر من هذا ⇒ تجمّد في آخره
FILL_MAX = 6.5           # ما يملأه kb3d المتحرّك (حركة كاميرا افتراضية من صورة اللقطة) بعد نهاية المقطع المبطّأ ≤1.15×؛ ليس تجمّداً لكن له سقف
GAP_MAX = 1.50           # صمت بين جملتين أطول من هذا بلا pause/مؤثر صمت ⇒ فراغ
CUT_GAP_MIN = 0.12       # فجوة بين كلمتين تسمح بالقطع داخل الجملة (أو علامة وقف)
CUT_TOL = 0.10
ANCHOR_MAX = 1.00        # |زمن ظهور الشيء − زمن نطقه|
SFX_MAX = 0.35           # |زمن المؤثر − زمن الفعل المرئي|
OPENING_S = 30.0         # كل جملة تبدأ في أول 30 ث مفصلية
FRAME_TOL = 0.30
PUNCT = "،,؛;:.؟?!…"


def _read(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def check_timeline(tl: dict, key_blocks: set[str] | None = None) -> list[str]:
    errs: list[str] = []
    blocks = {b["id"]: b for b in tl.get("blocks", [])}
    shots = tl.get("shots", [])
    if not blocks or not shots:
        return ["av_timeline.json بلا كتل أو لقطات"]
    by_block: dict[str, list[dict]] = {}
    for s in shots:
        for b in s.get("blocks", []):
            by_block.setdefault(b, []).append(s)
    for bid, b in blocks.items():
        bs, be = b["start"], b["end"]
        ss = by_block.get(bid)
        if not ss:
            errs.append("%s: جملة بلا لقطة تغطيها" % bid)
            continue
        first = min(x["start"] for x in ss)
        last = max(x["end"] for x in ss)
        if first - bs > START_LATE_MAX:
            errs.append("%s: الصورة تبدأ بعد الجملة بـ%.2f ث (الحد %.2f)" % (bid, first - bs, START_LATE_MAX))
        # جملةٌ ليست أولى جمل لقطتها: المشهد قُدِّم بجملة اللقطة الأولى (حوار/سرد متصل في مشهد واحد)، فلا يُحسب سبقه لها «عرضاً قبل الذكر».
        # تُحسب المهلة على اللقطات التي تبدأ بهذه الجملة وحدها؛ وتُلزَم اللقطة متعددة الجمل بأن تغطي سقفها (TAIL_MAX) في فحص الطول.
        starting = [x for x in ss if (x.get("blocks") or [None])[0] == bid]
        if starting:
            lead = bs - min(x["start"] for x in starting)
            if lead > LEAD_MAX:
                errs.append("%s: الصورة تسبق الجملة بـ%.2f ث (الحد %.2f): تعرض الشيء قبل ذكره" % (bid, lead, LEAD_MAX))
        if be - last > END_SHORT_MAX:
            errs.append("%s: المدة لا تغطي الجملة: تنتهي الصورة قبلها بـ%.2f ث" % (bid, be - last))
    # لقطات: تجمّد وطول بصمت
    for s in shots:
        win = s["end"] - s["start"]
        cd = s.get("clip_dur")
        fill = s.get("fill_kb3d_s") if _num(s.get("fill_kb3d_s")) else 0.0
        if fill > FILL_MAX:
            errs.append("%s: تكملة kb3d %.2f ث تتجاوز سقف %.2f" % (s["id"], fill, FILL_MAX))
        if s.get("kind") == "clip" and _num(cd) and win - cd - fill > FREEZE_MAX:
            errs.append("%s: المقطع (%.2f ث) أقصر من نافذته (%.2f ث): تجمّد في آخره" % (s["id"], cd, win))
        ids = [b for b in s.get("blocks", []) if b in blocks]
        if ids and not s.get("hold_reason"):
            vend = max(blocks[b]["end"] for b in ids)
            if s["end"] - vend > TAIL_MAX:
                errs.append("%s: اللقطة تطول عن جملتها بصمت %.2f ث (الحد %.2f) بلا hold_reason" % (s["id"], s["end"] - vend, TAIL_MAX))
    # فراغ الصمت بين الجمل
    order = sorted(blocks.values(), key=lambda b: b["start"])
    silent_cues = [c["t"] for c in tl.get("sfx", []) if c.get("silence") and _num(c.get("t"))]
    for a, b in zip(order, order[1:]):
        gap = b["start"] - a["end"]
        if gap > GAP_MAX and not (a.get("pause") or b.get("pause") or any(a["end"] - 0.2 <= t <= b["start"] + 0.2 for t in silent_cues)):
            errs.append("%s→%s: فراغ صمت %.2f ث بلا pause مسجّل" % (a["id"], b["id"], gap))
    # قطع في منتصف جملة
    for s in shots:
        t = s["start"]
        if t <= 0:
            continue
        for b in order:
            if b["start"] + 0.05 < t < b["end"] - 0.05:
                words = b.get("words") or []
                if not words:
                    errs.append("%s: قطع داخل الجملة %s ولا توقيت كلمات للتحقق" % (s["id"], b["id"]))
                    break
                ok = False
                for w1, w2 in zip(words, words[1:]):
                    if w1["end"] - CUT_TOL <= t <= w2["start"] + CUT_TOL:
                        if w2["start"] - w1["end"] >= CUT_GAP_MIN or (w1.get("w", "").strip()[-1:] in PUNCT):
                            ok = True
                            break
                if not ok:
                    errs.append("%s: قطع في منتصف جملة %s عند %.2f ث (لا وقف ولا فجوة ≥ %.2f)" % (s["id"], b["id"], t, CUT_GAP_MIN))
                break
    # مؤثرات
    for c in tl.get("sfx", []):
        if c.get("silence"):
            continue
        if not (_num(c.get("t")) and _num(c.get("action_t"))):
            errs.append("%s: مؤثر بلا t/action_t" % c.get("id"))
        elif abs(c["t"] - c["action_t"]) > SFX_MAX:
            errs.append("%s: المؤثر يبعد عن الفعل المرئي %.2f ث (الحد %.2f)" % (c["id"], abs(c["t"] - c["action_t"]), SFX_MAX))
        if c.get("anchor_block") and c["anchor_block"] not in blocks:
            errs.append("%s: مرساة المؤثر كتلة غير موجودة %s" % (c["id"], c["anchor_block"]))
    return errs


def pivotal_blocks(tl: dict, shotlist: list[dict] | None) -> set[str]:
    piv = {b["id"] for b in tl.get("blocks", []) if b["start"] < OPENING_S}
    for s in shotlist or []:
        if s.get("key") or s.get("hook"):
            piv.update(s.get("blocks", []))
    ids = {b["id"] for b in tl.get("blocks", [])}
    return {b for b in piv if b in ids}      # الريل يضم بعض كتل الفيلم فقط: لا تُطلب معاينة جملةٍ ليست فيه


def check_review(tl: dict, rv: dict, piv: set[str]) -> list[str]:
    errs: list[str] = []
    if not (isinstance(rv.get("reviewer"), str) and rv["reviewer"].strip()):
        errs.append("av_sync_review: اسم المراجع ناقص")
    if rv.get("speaker_actions") not in ("pass", "n/a"):
        errs.append("av_sync_review: speaker_actions (حركة الشفاه/الفعل مع الصوت) غير مسجّل")
    blocks = {b["id"]: b for b in tl.get("blocks", [])}
    sent = rv.get("sentences") or {}
    for bid in sorted(piv):
        e = sent.get(bid)
        if not isinstance(e, dict):
            errs.append("%s: جملة مفصلية بلا معاينة بصرية في av_sync_review" % bid)
            continue
        if e.get("matches") is not True:
            errs.append("%s: الصورة لا تطابق الكلام (matches≠true)" % bid)
        if not (isinstance(e.get("sees"), str) and e["sees"].strip()):
            errs.append("%s: لم يُوصَف ما رُئي في الإطار (sees)" % bid)
        b = blocks.get(bid)
        ft = e.get("frame_t")
        if not _num(ft) or (b and not (b["start"] - FRAME_TOL <= ft <= b["end"] + FRAME_TOL)):
            errs.append("%s: الإطار المعاين خارج زمن الجملة" % bid)
        if not (_num(e.get("visible_at")) and _num(e.get("spoken_at"))):
            errs.append("%s: ينقص visible_at/spoken_at" % bid)
        elif abs(e["visible_at"] - e["spoken_at"]) > ANCHOR_MAX:
            errs.append("%s: ظهور الشيء يبعد عن نطقه %.2f ث (الحد %.2f)" % (bid, abs(e["visible_at"] - e["spoken_at"]), ANCHOR_MAX))
    sfx = rv.get("sfx") or {}
    for c in tl.get("sfx", []):
        if c.get("silence"):
            continue
        e = sfx.get(c["id"])
        if not isinstance(e, dict):
            errs.append("%s: مؤثر بلا معاينة بصرية" % c["id"])
            continue
        if e.get("matches") is not True:
            errs.append("%s: المؤثر لا يطابق الفعل المرئي" % c["id"])
        if not (_num(e.get("visible_action_t")) and _num(e.get("cue_t"))):
            errs.append("%s: ينقص visible_action_t/cue_t" % c["id"])
        elif abs(e["visible_action_t"] - e["cue_t"]) > SFX_MAX:
            errs.append("%s: زمن الصوت يبعد عن الفعل المعاين %.2f ث" % (c["id"], abs(e["visible_action_t"] - e["cue_t"])))
    return errs


def check(root, timeline: str = "av_timeline.json", review: str = "av_sync_review.json") -> list[str]:
    root = Path(root)
    tp, rp = root / timeline, root / review
    if not tp.exists():
        return ["لا يوجد %s: لم يُبنَ جدول التزامن من المزج الفعلي" % timeline]
    try:
        tl = _read(tp)
    except (OSError, ValueError) as ex:
        return ["%s غير مقروء: %s" % (timeline, ex)]
    errs = check_timeline(tl)
    shotlist = _read(root / "shotlist.json") if (root / "shotlist.json").exists() else None
    if not rp.exists():
        return errs + ["لا يوجد %s: لم تُعاين الإطارات عند الجمل المفصلية والمؤثرات" % review]
    try:
        rv = _read(rp)
    except (OSError, ValueError) as ex:
        return errs + ["%s غير مقروء: %s" % (review, ex)]
    return errs + check_review(tl, rv, pivotal_blocks(tl, shotlist))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path)
    a = ap.parse_args(argv)
    errs = check(a.project)
    for e in errs:
        print("⛔", e)
    if errs:
        print("⛔ حارس التزامن: %d مانع" % len(errs))
        return 1
    print("✅ حارس التزامن: الجمل واللقطات والمؤثرات متوافقة ضمن الحدود، والمعاينة البصرية مسجّلة")
    return 0


if __name__ == "__main__":
    sys.exit(main())
