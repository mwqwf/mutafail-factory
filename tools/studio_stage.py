# -*- coding: utf-8 -*-
"""مرحلة الاستوديو الموثّقة — أمر المالك 2026-12-03.

ما لا تتيحه أدوات الرفع الآلي (العرض الأول، اختبار العنوان والمصغّرة، «الفيديو المرتبط»، تثبيت التعليق،
البطاقات، شاشة النهاية…) يُنفَّذ من يوتيوب ستوديو عبر متصفح جهاز البوت، بثلاثة شروط:
  1) الفيديو مرفوع خاصًا عبر المسار الآلي (sealed-publish) ومعرّفه مسجَّل؛ لا رفع لملف جديد من الاستوديو.
  2) طلب المالك الصريح بعد الرفع الخاص، منقولًا بنصّه وتاريخه، يسمّي الخطوة أو يقول «الباقي».
  3) تُسجَّل كل خطوة: ما نُفّذ وأين ودليله؛ وما لم يطلبه المالك يبقى not_requested ولا يُنفَّذ.
والخطوة التي يتيحها المسار الآلي لا تُنفَّذ من الاستوديو.

studio_actions.json:
{ "uploaded_private": {"film": {"id": "...", "at": "2026-12-03T10:30+01:00"}, "r1": {...}},
  "actions": [{"step": "cards", "video": "film", "status": "done|pending|not_requested",
               "owner_request": {"text": "نص طلب المالك", "at": "2026-12-03T11:00+01:00"},
               "done_at": "...", "evidence": "ما ظهر في الاستوديو بعد الحفظ", "note": "",
               "texts": ["كل نص يُكتب في الاستوديو: عناوين الاختبار، نص البطاقة، التعليق"]}] }
وتمرّ نصوص كل خطوة بالحارس اللفظي قبل كتابتها في الاستوديو.

الاستعمال:
  python tools/studio_stage.py plan               # ما يتم عبر المسار الآلي وما يتم عبر الاستوديو
  python tools/studio_stage.py check PROJECT      # يفشل إن نُفّذت خطوة بلا طلب أو قبل الرفع الخاص،
                                                  # ويشغّل معه حارس البطاقات وشاشات النهاية وتنظيف الحذف
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEPS = ROOT / "ops" / "studio" / "steps.json"
STATUSES = {"done", "pending", "not_requested"}


def load_steps() -> dict:
    return json.loads(STEPS.read_text(encoding="utf-8"))


def _time(value):
    try:
        return datetime.fromisoformat(str(value))
    except ValueError:
        return None


def check(data: dict, steps: dict | None = None, review: dict | None = None) -> list[str]:
    """review: محتوى lexical_review.json للحلقة؛ تُفحص به نصوص الخطوة (عناوين الاختبار، البطاقات، التعليق)."""
    import lexical_guard
    guard = lexical_guard.Guard(review=review or {})
    steps = steps or load_steps()
    studio = {s["step"] for s in steps["studio"]}
    api = {s["step"] for s in steps["api"]}
    up = data.get("uploaded_private") or {}
    errs = []
    for n, a in enumerate(data.get("actions", [])):
        tag = f"actions[{n}] {a.get('step')}"
        if a.get("step") in api:
            errs.append(f"{tag}: خطوة يتيحها المسار الآلي فلا تُنفَّذ من الاستوديو")
            continue
        if a.get("step") not in studio:
            errs.append(f"{tag}: خطوة غير معروفة في ops/studio/steps.json")
            continue
        if a.get("status") not in STATUSES:
            errs.append(f"{tag}: الحالة يجب أن تكون done أو pending أو not_requested")
            continue
        if a["status"] == "not_requested":
            continue
        req = a.get("owner_request") or {}
        if not str(req.get("text", "")).strip() or _time(req.get("at")) is None:
            errs.append(f"{tag}: بلا طلب صريح من المالك بنصّه وتاريخه")
            continue
        video = up.get(a.get("video")) or {}
        if not str(video.get("id", "")).strip() or _time(video.get("at")) is None:
            errs.append(f"{tag}: الفيديو «{a.get('video')}» غير مسجَّل مرفوعًا خاصًا")
            continue
        if _time(req["at"]) < _time(video["at"]):
            errs.append(f"{tag}: طلب المالك أسبق من الرفع الخاص؛ يلزم طلب بعد الرفع")
        if a["status"] == "done":
            if _time(a.get("done_at")) is None or not str(a.get("evidence", "")).strip():
                errs.append(f"{tag}: منفَّذة بلا وقت تنفيذ ودليل من الاستوديو")
            elif _time(a["done_at"]) < _time(req["at"]):
                errs.append(f"{tag}: نُفّذت قبل طلب المالك")
        for text in a.get("texts", []):
            for _, kind, msg, _t in guard.check_text(str(text), "desc" if a["step"] == "pin_comment" else "screen", tag):
                errs.append(f"{tag}: الحارس اللفظي رفض «{text}»: {msg}")
        if a["step"] == "other_studio" and not str(a.get("note", "")).strip():
            errs.append(f"{tag}: سمِّ الخطوة في note")
    return errs


def cards_guard_errors(ledger=None, registry=None, catalog=None, playlists=None) -> list[str]:
    """قاعدة المالك 2026-12-17: شاشة النهاية اشتراك + الأفضل للمشاهد فقط،
    والبطاقات بعدل بين الأنجح، ولا مرجع لفيديو محذوف في بطاقة أو قائمة
    تشغيل أو شاشة نهاية أو وصف. بلا مدخلات يقرأ حالة ops/state/ الحقيقية."""
    import cards_guard
    if ledger is None:
        ledger, registry, catalog, playlists = cards_guard.load_state()
    return cards_guard.check(ledger, registry, catalog, playlists)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] == "plan":
        s = load_steps()
        print("عبر المسار الآلي (بلا متصفح):")
        for x in s["api"]:
            print(f"  - {x['label']} ← {x['tool']}")
        print("عبر يوتيوب ستوديو بمتصفح جهاز البوت، بعد الرفع الخاص وبطلب المالك الصريح فقط:")
        for x in s["studio"]:
            print(f"  - {x['label']} ({x['step']})")
        return 0
    if argv[0] == "check" and len(argv) == 2:
        p = Path(argv[1]) / "studio_actions.json"
        if not p.exists():
            print("لا خطوات استوديو مسجَّلة لهذه الحلقة (لم يطلبها المالك أو لم تبدأ)")
            errs = cards_guard_errors()
            for e in errs:
                print("✗", e)
            print("⛔ حارس البطاقات مخالف" if errs else "✅ حارس البطاقات نظيف")
            return 1 if errs else 0
        import lexical_guard
        errs = check(json.loads(p.read_text(encoding="utf-8")), review=lexical_guard.load_review(Path(argv[1])))
        errs += cards_guard_errors()
        for e in errs:
            print("✗", e)
        print("⛔ مرحلة الاستوديو مخالفة" if errs else "✅ مرحلة الاستوديو موثّقة ومطلوبة صراحة")
        return 1 if errs else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
