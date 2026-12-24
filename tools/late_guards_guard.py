# -*- coding: utf-8 -*-
"""حارس القراءة المسبقة لكل حارس يوقف الإنتاج — أمر المالك 2026-12-22.

«كل الحراس الذين يوقفون الإنتاج قدّمهم لما قبل الإنتاج، فإن استحال فأضف حارسًا يلزم بمعرفة وقراءة كل حراس الإنتاج
لكي لا تصطدم بهم في النهاية.»

كل حارس في ops/guards/registry.json يحمل:
  "phase": "early"  ⇒ يُفحص كاملًا قبل أول توليد.
  "phase": "late"   ⇒ بعضه أو كله لا يُقاس إلا على صوت أو صورة أو فيلم مكتمل؛ ومعه:
      "needs"  ما يطلبه من الحلقة (ملفات وقيم) كي يجتاز،
      "earliest" أبكر موضع يُفحص فيه الآن.
ولا تبدأ حلقة حتى يكتب العامل في مجلدها late_guards.json خطة لكل حارس متأخر بعد قراءته، ببصمة القائمة الحالية؛
فإن أُضيف حارس متأخر أو تغيّر مطلبه بطلت الخطة ووجبت قراءته من جديد.

الاستعمال:
  python tools/late_guards_guard.py brief                 # يطبع كل حارس متأخر ومطلبه (يُقرأ قبل كتابة الخطة)
  python tools/late_guards_guard.py template PROJECT      # ينشئ late_guards.json بخطط فارغة
  python tools/late_guards_guard.py check PROJECT         # تستدعيه بوابة ما قبل الإنتاج
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "late_guards.json"
MIN_PLAN = 25


def late(root: Path = ROOT) -> list[dict]:
    reg = json.loads((root / "ops" / "guards" / "registry.json").read_text(encoding="utf-8"))
    return [g for g in reg["guards"] if g.get("phase") == "late"]


def revision(root: Path = ROOT) -> str:
    rows = sorted([g["name"], g.get("needs"), g.get("earliest")] for g in late(root))
    return hashlib.sha256(json.dumps(rows, ensure_ascii=False).encode()).hexdigest()


def registry_problems(reg: dict) -> list[str]:
    """يستدعيها guard_registry: لا حارس بلا تصنيف، ولا متأخر بلا بيان مطلبه."""
    out = []
    for g in reg["guards"]:
        if g.get("phase") not in ("early", "late"):
            out.append("%s بلا مرحلة phase (early أو late)" % g["name"])
        elif g["phase"] == "late":
            out += ["%s متأخر بلا %s" % (g["name"], k) for k in ("needs", "earliest") if not str(g.get(k) or "").strip()]
    return out


def check(project, root: Path = ROOT) -> list[str]:
    p = Path(project) / NAME
    if not p.exists():
        return ["لا %s: اقرأ الحراس المتأخرة (python tools/late_guards_guard.py brief) واكتب خطة كل منها" % NAME]
    d = json.loads(p.read_text(encoding="utf-8"))
    errs = []
    if not str(d.get("worker") or "").strip():
        errs.append("اسم العامل worker ناقص")
    if d.get("revision") != revision(root):
        errs.append("تغيّرت قائمة الحراس المتأخرة أو مطالبها بعد كتابة الخطة: أعد قراءتها")
    plans = d.get("plans") or {}
    seen = {}
    for g in late(root):
        t = " ".join(str(plans.get(g["name"]) or "").split())
        if len(t) < MIN_PLAN:
            errs.append("%s: لا خطة مكتوبة لاجتيازه. مطلبه: %s" % (g["name"], g["needs"]))
        elif t in seen:
            errs.append("%s: خطته منسوخة عن %s" % (g["name"], seen[t]))
        else:
            seen[t] = g["name"]
    return errs


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["brief"]:
        for g in late():
            print("• %s — %s\n    يطلب: %s\n    أبكر فحص: %s" % (g["name"], g["stage"][:90], g["needs"], g["earliest"]))
        return 0
    if len(argv) == 2 and argv[0] == "template":
        p = Path(argv[1]) / NAME
        old = json.loads(p.read_text(encoding="utf-8")).get("plans", {}) if p.exists() else {}
        p.write_text(json.dumps({"worker": "", "revision": revision(), "plans": {g["name"]: old.get(g["name"], "") for g in late()}},
                                ensure_ascii=False, indent=1), encoding="utf-8")
        return 0
    if len(argv) == 2 and argv[0] == "check":
        errs = check(argv[1])
        for e in errs:
            print("⛔", e)
        if not errs:
            print("✅ الحراس المتأخرة (%d) مقروءة ولكل منها خطة" % len(late()))
        return 1 if errs else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
