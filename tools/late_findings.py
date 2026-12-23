# -*- coding: utf-8 -*-
"""ما لا يُعرف إلا على الفيلم المكتمل يُسجَّل ولا يُسقط الشوط (أمر المالك 2026-12-23: لا شيء يوقف الإنتاج ولو باحتمال 0.1).

كان حارس صورة اللقطة وحارس ترميز 4K يخرجان بخطأ بعد ساعة التصيير، فتسقط معهما نسخة فيسبوك والحمولة وأصل 4K، ويُعاد كل شيء
لأجل لقطة واحدة. الآن يُكتب ما وجداه في late_findings.json، ويكتمل الشوط بكل مخرجاته، ويبقى الرفع ممنوعًا حتى يُصلح
الموضع أو تُكتب معاينته بالعين في late_resolved.json. فالجودة لم تنقص: انتقل المنع من المونتاج إلى الرفع.

    python tools/late_findings.py list PROJECT
    python tools/late_findings.py resolve PROJECT GUARD "ما رأته العين في الموضع ولماذا هو سليم"
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

NAME, RESOLVED, MIN_NOTE = "late_findings.json", "late_resolved.json", 25


def _rd(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}


def key(text: str) -> str:
    return hashlib.sha256(" ".join(text.split()).encode()).hexdigest()[:16]


def reset(proj) -> None:
    """أول المونتاج: ما سُجّل على فيلم سابق لا يحكم على فيلم جديد."""
    (Path(proj) / NAME).unlink(missing_ok=True)


def add(proj, guard: str, text: str) -> None:
    p = Path(proj) / NAME
    d = _rd(p)
    d[guard] = " ".join(text.split())[:3000]
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print("::warning::%s سجّل ملاحظة على الفيلم المكتمل، والشوط يكتمل والرفع ممنوع حتى تُحسم: %s" % (guard, d[guard][:300]), flush=True)


def open_findings(proj) -> list[str]:
    """ما سُجّل ولم يُحسم. الحسم مربوط بنص الملاحظة نفسه، فملاحظة جديدة تحتاج معاينة جديدة."""
    root = Path(proj)
    done = _rd(root / RESOLVED)
    return ["%s: %s" % (g, t[:400]) for g, t in _rd(root / NAME).items()
            if (done.get(g) or {}).get("finding") != key(t) or len(str((done.get(g) or {}).get("note") or "").strip()) < MIN_NOTE]


def resolve(proj, guard: str, note: str) -> int:
    root = Path(proj)
    t = _rd(root / NAME).get(guard)
    if not t or len(note.strip()) < MIN_NOTE:
        print("⛔ لا ملاحظة بهذا الاسم، أو وصف المعاينة أقصر من %d حرفًا" % MIN_NOTE)
        return 1
    d = _rd(root / RESOLVED)
    d[guard] = {"finding": key(t), "note": note.strip()}
    (root / RESOLVED).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


def main(argv=None) -> int:
    a = sys.argv[1:] if argv is None else argv
    if len(a) == 2 and a[0] == "list":
        o = open_findings(a[1])
        print("\n".join("⛔ " + x for x in o) or "✅ لا ملاحظات مفتوحة على الفيلم")
        return 1 if o else 0
    if len(a) == 4 and a[0] == "resolve":
        return resolve(*a[1:])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
