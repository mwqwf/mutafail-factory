# -*- coding: utf-8 -*-
"""سجل الحراس الملزم — أمر المالك 2026-12-03.

يمنع أن يصنع بوت فيلمًا أو ريلًا خارج المصنع بحراس محلية غير مدفوعة أو غير مستدعاة:
  - كل حارس أو بوابة في tools/ (*_guard.py و*_gate.py وguard.py) له سطر في ops/guards/registry.json.
  - كل حارس مسجَّل موجود في tools/ ويُستدعى بالنص المسجَّل من كل مستدعٍ مذكور (لا من تعليق).
  - كل حارس تذكره المهارة (tools/<name>.py) مسجَّل نشطًا، وإلا فالمهارة تُلزم بحارس غير موجود على master.
  - الحارس المعلَّق (pending) إن ظهر ملفه في tools/ وجب نقله إلى guards بمستدعيه.

الاستعمال:
  python tools/guard_registry.py check     # يفشل بالخروج 1 عند أي ثغرة
  python tools/guard_registry.py list      # جدول الحراس ومراحلها ومستدعيها
تستدعيه بوابة النشر المختوم (sealed-publish.yml) وتأخذ منه work_start بصمات الحراس.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "ops" / "guards" / "registry.json"
SKILL = ROOT / ".agents" / "skills" / "mutafail-factory" / "SKILL.md"
GUARD_FILE = re.compile(r"^(?!test_)(\w+_guard|\w+_gate|guard)\.py$")
SKILL_REF = re.compile(r"tools/(\w+_guard|\w+_gate)\.py")


def load(root: Path = ROOT) -> dict:
    return json.loads((root / "ops" / "guards" / "registry.json").read_text(encoding="utf-8"))


def active_modules(root: Path = ROOT) -> list[str]:
    """أسماء وحدات الحراس النشطة (بلا تكرار) لبصمة work_start."""
    out = []
    for g in load(root)["guards"]:
        m = g.get("module", g["name"])
        if m not in out:
            out.append(m)
    return out


def _live_lines(text: str, suffix: str) -> str:
    comment = "#"
    return "\n".join(l for l in text.splitlines() if not l.lstrip().startswith(comment))


def problems(root: Path = ROOT) -> list[str]:
    reg = load(root)
    out = []
    names = {g["name"] for g in reg["guards"]}
    pending = {p["name"] for p in reg.get("pending", [])}
    for g in reg["guards"]:
        module = g.get("module", g["name"])
        if not (root / "tools" / (module + ".py")).exists():
            out.append(f"حارس مسجَّل بلا ملف: tools/{module}.py")
        if not g.get("callers"):
            out.append(f"حارس بلا مستدعٍ مسجَّل: {g['name']}")
        for path, needle in g.get("callers", []):
            p = root / path
            if not p.exists():
                out.append(f"مستدعي {g['name']} غير موجود: {path}")
            elif needle not in _live_lines(p.read_text(encoding="utf-8"), p.suffix):
                out.append(f"{g['name']} غير مستدعى من {path} (ينتظر «{needle}»)")
    for f in sorted((root / "tools").iterdir()):
        m = GUARD_FILE.match(f.name)
        if not m:
            continue
        name = m.group(1)
        if name in pending:
            out.append(f"الحارس المعلَّق {name} صار في tools/: انقله إلى guards بمستدعيه")
        elif name not in names:
            out.append(f"حارس في tools/ غير مسجَّل في ops/guards/registry.json: {f.name}")
    import late_guards_guard
    out += late_guards_guard.registry_problems(reg)
    skill = root / ".agents" / "skills" / "mutafail-factory" / "SKILL.md"
    if skill.exists():
        for name in sorted(set(SKILL_REF.findall(skill.read_text(encoding="utf-8")))):
            if name not in names and name not in pending:
                out.append(f"المهارة تُلزم بـtools/{name}.py وهو غير مسجَّل في ops/guards/registry.json")
    return out


def warnings(root: Path = ROOT) -> list[str]:
    reg = load(root)
    return [f"حارس معلَّق لم يُدمج في master بعد: {p['name']} ({p['branch']})" for p in reg.get("pending", [])]


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    cmd = argv[0] if argv else "check"
    if cmd == "list":
        for g in load()["guards"]:
            print(f"- {g['name']}: {g['stage']} ← " + "، ".join(p for p, _ in g["callers"]))
        for p in load().get("pending", []):
            print(f"- (معلَّق) {p['name']}: {p['branch']} — {p['note']}")
        return 0
    errs = problems()
    for w in warnings():
        print("⚠", w)
    for e in errs:
        print("✗", e)
    if errs:
        print(f"⛔ سجل الحراس: {len(errs)} ثغرة — لا إنتاج ولا نشر حتى تُسدّ")
        return 1
    print(f"✅ سجل الحراس: {len(load()['guards'])} حارسًا مسجَّلًا وكلها مستدعاة من المسار")
    return 0


if __name__ == "__main__":
    sys.exit(main())
