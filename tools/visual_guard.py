# -*- coding: utf-8 -*-
"""الحارس البصري الملزم — أمر المالك 2026-12-02 (يسري على القناتين).

لا يجتاز فيلمٌ ولا ريلٌ التصدير ولا الرفع ما لم يوجد في مجلد الحلقة `visual_review.json` يثبت أن **كل لقطة** في
`shotlist.json` (وفي `reels.json` إن وُجد فيها لقطات) فُحصت **بالعين** من إطارات ثلاثة: بدايتها ووسطها ونهايتها،
وأن كل بند من قائمة العيوب المرجعية سُجّل «pass». ولكل ريل مفتاح `reel:<id>` لتصديره العمودي. أي عيب مسجّل أو لقطة غائبة أو إطار لم يُفحص يُفشل الفحص.

صيغة الملف:
{
  "reviewer": "اسم المراجع (وكيل أو مالك)", "date": "YYYY-MM-DD",
  "shots": {
    "<id>": {
      "kind": "clip|still|kb3d|card",          # نوع الأصل المعتمد للقطة
      "asset": "مسار نسبي أو معرّف الأصل", "asset_sha256": "64 خانة سداسية",
      "attempts": 1,                              # عدد مرات التوليد (الحدّ 2 للمقطع: الأصل + إعادة واحدة)
      "frames": {"start": {"t": 0.05, "seen": true}, "mid": {"t": 1.5, "seen": true}, "end": {"t": 2.9, "seen": true}},
      "checks": {<كل مفتاح من CHECKS>: "pass"},
      "defects": [],                              # يجب أن تكون فارغة في اللقطة المعتمدة
      "verdict": "pass",
      "note": "اختياري",
      "history": [{"attempt": 1, "defects": ["..."], "action": "regenerate|kb3d|reframe"}]   # اختياري: سجلّ المرفوض
    }
  }
}

الاستعمال: python tools/visual_guard.py <مجلد_الحلقة> [--review visual_review.json]
خروج 1 عند أي مانع. وتستدعيه `production_review.py` قبل التصدير والرفع.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

# قائمة العيوب المرجعية (التفصيل والأمثلة في references/visual-defects.md في مهارة المصنع)
CHECKS = (
    "limbs",                # أطراف أو أيدٍ أو أصابع مشوّهة أو زائدة أو ناقصة أو ذائبة
    "bound_or_prone",       # أيدٍ أو أرجل مقيّدة، أو أجسام مطروحة/ملقاة بوضع يوحي بتعذيب أو معاناة
    "bare_feet_struggle",   # أرجل عارية تركل أو تتلوّى أو ترفس (مقيّدة أو لا)
    "body_motion",          # حركة جسم غير طبيعية: انثناء مستحيل، انزلاق، تجمّد، ارتجاف
    "melting_morph",        # التواء الأجسام أو ذوبانها أو اندماج شخصين أو شخص وفرس أو تبدّل العدد
    "faces",                # وجه مشوّه أو وجه ظاهر لصحابي/مسلم من أهل الحق (أو عينان بارزتان من لثام قريب). وجه الخصم/المتنبئ يُفحص في foe_not_glorified
    "women",                # أي امرأة أو وجه امرأة أو صوت امرأة
    "gore",                 # دم أو عنف زائد أو إيلام حيوان
    "text",                 # نص مشوّه أو غير مقصود أو قرآني أو شعار قديم
    "character_continuity", # اختلاف الشخصية/اللباس/الفرس بين اللقطات
    "professional",         # أي عيب غير احترافي آخر: ضبابية، قصّ يقطع اليد أو الفرس، حدود ظاهرة، حبيبات
    "human_scale",          # جسد بشري أو كفن بحجم لا يطابق الأشخاص أو الأيدي أو الخيل حوله؛ أو تشبيه مخزٍ يصغّر الإنسان
    "foe_not_glorified",    # خصم أو متنبئ بوجه مهيب أو معظَّم أو بملامح مسلم وقور (لحية مهيبة، هيئة تقيّة، تعبير نبيل)؛ يجب أن يكون شاحبًا خائفًا حائرًا، بعينين متسعتين قلقتين، لا وقورًا
    "no_false_sahabi_white",# ثياب بيضاء أو قشدية على غير صحابي (سائل أو خصم أو عامّة) توهم أنه مسلم أو صحابي، ما لم يقتض السيناريو
)
KINDS = ("clip", "still", "kb3d", "card")
FRAME_KEYS = ("start", "mid", "end")
MAX_CLIP_ATTEMPTS = 2   # الأصل + إعادة واحدة؛ بعدها kb3d أو إعادة صياغة اللقطة
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def _read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def shot_ids(root: Path) -> list[str]:
    """معرّفات لقطات الفيلم، ولكل ريل مفتاح «reel:<id>» لفحص تصديره العمودي (الإطار الأول والغلاف والاقتصاص)."""
    ids = [s["id"] for s in _read(root / "shotlist.json")]
    reels = root / "reels.json"
    if reels.exists():
        data = _read(reels)
        items = data.get("reels", data) if isinstance(data, dict) else data
        for r in items if isinstance(items, list) else []:
            if not isinstance(r, dict):
                continue
            if r.get("id"):
                ids.append("reel:%s" % r["id"])
            for s in (r.get("shots") or []):
                if isinstance(s, dict) and s.get("id"):
                    ids.append(s["id"])
    return ids


def _check_shot(sid: str, e, root: Path) -> list[str]:
    errs: list[str] = []
    if not isinstance(e, dict):
        return ["%s: سجل اللقطة ليس كائناً" % sid]
    kind = e.get("kind")
    if kind not in KINDS:
        errs.append("%s: نوع الأصل غير صالح (%r)" % (sid, kind))
    sha = str(e.get("asset_sha256") or "")
    if not HEX64.match(sha):
        errs.append("%s: بصمة الأصل asset_sha256 ناقصة" % sid)
    asset = e.get("asset")
    if not (isinstance(asset, str) and asset.strip()):
        errs.append("%s: اسم الأصل ناقص" % sid)
    elif HEX64.match(sha) and (root / asset).is_file():
        import hashlib
        h = hashlib.sha256()
        with (root / asset).open("rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
        if h.hexdigest() != sha:
            errs.append("%s: بصمة الأصل لا تطابق الملف الموجود (تغيّر بعد الفحص)" % sid)
    frames = e.get("frames")
    if not isinstance(frames, dict):
        errs.append("%s: لم تُفحص الإطارات الثلاثة (بداية ووسط ونهاية)" % sid)
    else:
        ts = []
        for k in FRAME_KEYS:
            fr = frames.get(k)
            if not (isinstance(fr, dict) and fr.get("seen") is True and isinstance(fr.get("t"), (int, float))):
                errs.append("%s: إطار «%s» لم يُفحص بالعين" % (sid, k))
            else:
                ts.append(float(fr["t"]))
        if len(ts) == 3 and kind in ("clip", "kb3d", "card") and not (ts[0] < ts[1] < ts[2]):
            errs.append("%s: أزمنة الإطارات الثلاثة يجب أن تتزايد (بداية<وسط<نهاية)" % sid)
    checks = e.get("checks")
    if not isinstance(checks, dict):
        errs.append("%s: لا نتائج للبنود المرجعية" % sid)
    else:
        for c in CHECKS:
            v = checks.get(c)
            if v is None:
                errs.append("%s: البند «%s» غير مسجّل" % (sid, c))
            elif v != "pass":
                errs.append("%s: البند «%s» = %s (عيب)" % (sid, c, v))
        for c in checks:
            if c not in CHECKS:
                errs.append("%s: بند غير معروف «%s»" % (sid, c))
    if e.get("defects"):
        errs.append("%s: عيوب مسجّلة لم تُعالج: %s" % (sid, "؛ ".join(map(str, e["defects"]))))
    if e.get("verdict") != "pass":
        errs.append("%s: الحكم ليس pass" % sid)
    att = e.get("attempts")
    if not isinstance(att, int) or att < 1:
        errs.append("%s: عدد المحاولات غير صالح" % sid)
    elif kind == "clip" and att > MAX_CLIP_ATTEMPTS:
        errs.append("%s: %d محاولات للمقطع (الحدّ %d): بدّله بلقطة kb3d أو أعد صياغة اللقطة" % (sid, att, MAX_CLIP_ATTEMPTS))
    return errs


def check(root, review_name: str = "visual_review.json") -> list[str]:
    root = Path(root)
    rp = root / review_name
    if not rp.exists():
        return ["لا يوجد %s: لم تُفحص اللقطات بصريًا" % review_name]
    try:
        rv = _read(rp)
    except (OSError, ValueError) as ex:
        return ["%s غير مقروء: %s" % (review_name, ex)]
    errs: list[str] = []
    if not (isinstance(rv.get("reviewer"), str) and rv["reviewer"].strip()):
        errs.append("اسم المراجع reviewer ناقص")
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(rv.get("date") or "")):
        errs.append("تاريخ المراجعة date ناقص")
    shots = rv.get("shots")
    if not isinstance(shots, dict) or not shots:
        return errs + ["قسم shots فارغ"]
    ids = shot_ids(root)
    for sid in ids:
        if sid not in shots:
            errs.append("%s: لقطة بلا فحص بصري" % sid)
        else:
            errs.extend(_check_shot(sid, shots[sid], root))
    return errs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path)
    ap.add_argument("--review", default="visual_review.json")
    a = ap.parse_args(argv)
    errs = check(a.project, a.review)
    for e in errs:
        print("⛔", e)
    if errs:
        print("⛔ الحارس البصري: %d مانع" % len(errs))
        return 1
    print("✅ الحارس البصري: كل اللقطات (%d) فُحصت بالإطارات الثلاثة وبلا عيب" % len(shot_ids(a.project)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
