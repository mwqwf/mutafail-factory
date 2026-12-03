# -*- coding: utf-8 -*-
"""الإقرار الإلزامي بقراءة متطلبات المصنع — أمر المالك 2026-12-03.

قبل أي إنتاج يقرأ الوكيل (أي بوت) المهارة ومراجعها وسجل الحراس وقواعد الألفاظ و4K ومرحلة الاستوديو،
ثم يُجيب عن أسئلة قصيرة مختبَرة: أسئلة قواعد من ops/guards/ack_quiz.json، وأسئلة بصمة محتوى
(كلمة في موضع محدد من مستند محدد) تتغير مع كل تغيير في المتطلبات. يُسجَّل الإقرار في
PROJECT/work-start/ack-*.json ببصمة المتطلبات، ويرفض work_start.check أي حلقة بلا إقرار مطابق.

الاستعمال:
  python tools/factory_ack.py read                                  # يطبع المتطلبات كلها
  python tools/factory_ack.py quiz PROJECT --worker NAME            # يطبع الأسئلة
  python tools/factory_ack.py answer PROJECT --worker NAME --answers answers.json   # {"id": "جواب"}
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents/skills/mutafail-factory"
QUIZ = ROOT / "ops/guards/ack_quiz.json"
EXTRA = ("ops/guards/registry.json", "ops/guards/ack_quiz.json", "tools/data/lexical_rules.json",
         "tools/data/media4k_rules.json", "ops/studio/steps.json", "AGENTS.md")
DIAC = re.compile(r"[\u064B-\u065F\u0670\u0640]")


def documents(root: Path = ROOT) -> list[Path]:
    skill = root / ".agents/skills/mutafail-factory"
    docs = [skill / "SKILL.md"] + sorted(p for p in (skill / "references").glob("*.md"))
    return docs + [root / e for e in EXTRA if (root / e).exists()]


def revision(root: Path = ROOT) -> str:
    h = hashlib.sha256()
    for p in documents(root):
        h.update(str(p.relative_to(root)).encode())
        h.update(hashlib.sha256(p.read_bytes()).digest())
    return h.hexdigest()


def norm(s: str) -> str:
    s = DIAC.sub("", str(s)).strip().lower()
    s = re.sub("[أإآ]", "ا", s)
    return re.sub(r"\s+", " ", s.replace("×", "x").replace("*", "x"))


def questions(worker: str, root: Path = ROOT) -> list[dict]:
    quiz = json.loads((root / "ops/guards/ack_quiz.json").read_text(encoding="utf-8"))
    rev = revision(root)
    rng = random.Random(hashlib.sha256((worker.strip() + "|" + rev).encode()).hexdigest())
    picked = rng.sample(quiz["questions"], min(quiz["pick"], len(quiz["questions"])))
    out = [{"id": q["id"], "q": q["q"], "a": q["a"]} for q in picked]
    docs = [p for p in documents(root) if p.suffix == ".md"]
    for n in range(quiz["fingerprint_questions"]):
        doc = rng.choice(docs)
        lines = [(i, l) for i, l in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1)
                 if len(re.findall(r"[\u0621-\u064A]{2,}", l)) >= 5]
        i, line = rng.choice(lines)
        words = re.findall(r"[\u0621-\u064A\u064B-\u0652]{2,}", line)
        plain = [norm(w) for w in words]
        cands = [k for k in range(1, len(words)) if plain.count(plain[k - 1]) == 1] or [1]
        k = rng.choice(cands)
        out.append({"id": f"fp{n + 1}", "q": f"ما الكلمة التي تلي «{words[k - 1]}» مباشرة في السطر {i} من "
                                             f"{doc.relative_to(root)}؟", "a": [words[k]]})
    return out


def grade(worker: str, answers: dict, root: Path = ROOT) -> list[str]:
    wrong = []
    for q in questions(worker, root):
        given = norm(answers.get(q["id"], ""))
        if given not in {norm(a) for a in q["a"]}:
            wrong.append(q["id"])
    return wrong


def record(project: Path, worker: str, answers: dict, root: Path = ROOT) -> Path:
    wrong = grade(worker, answers, root)
    if wrong:
        raise ValueError("إجابات خاطئة أو ناقصة: " + "، ".join(wrong) + " — أعد قراءة المتطلبات (factory_ack.py read)")
    folder = Path(project) / "work-start"
    folder.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(worker.strip().encode()).hexdigest()[:16]
    path = folder / f"ack-{key}.json"
    path.write_text(json.dumps({"worker": worker.strip(), "revision": revision(root),
                                "questions": [q["id"] for q in questions(worker, root)],
                                "at": datetime.now(timezone.utc).isoformat(timespec="seconds")},
                               ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def require(project, root: Path = ROOT) -> None:
    worker = os.environ.get("MUTAFAIL_WORKER", "").strip()
    rev = revision(root)
    for p in (Path(project) / "work-start").glob("ack-*.json"):
        rec = json.loads(p.read_text(encoding="utf-8"))
        if rec.get("revision") == rev and (not worker or rec.get("worker") == worker):
            return
    raise ValueError("لا إقرار بقراءة متطلبات المصنع الحالية: python tools/factory_ack.py quiz PROJECT --worker NAME "
                     "ثم answer (تغيّرت المتطلبات أو لم يُقرّ الوكيل)")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("read", "quiz", "answer"))
    ap.add_argument("project", nargs="?", type=Path)
    ap.add_argument("--worker", default="")
    ap.add_argument("--answers", type=Path)
    a = ap.parse_args(argv)
    if a.cmd == "read":
        for p in documents():
            print(f"\n===== {p.relative_to(ROOT)} =====\n" + p.read_text(encoding="utf-8"))
        return 0
    if not a.project or not a.worker.strip():
        ap.error("حدّد مجلد الحلقة و--worker")
    if a.cmd == "quiz":
        for q in questions(a.worker):
            print(f"{q['id']}: {q['q']}")
        print('\nاكتب الأجوبة في ملف JSON: {"id": "الجواب"} ثم: factory_ack.py answer PROJECT --worker NAME --answers FILE')
        return 0
    try:
        path = record(a.project, a.worker, json.loads(a.answers.read_text(encoding="utf-8")))
    except (ValueError, OSError, AttributeError) as e:
        print("⛔", e)
        return 1
    print("✅ سُجّل الإقرار:", path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
