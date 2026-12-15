# -*- coding: utf-8 -*-
"""بوابة ما قبل الإنتاج — أمر المالك 2026-12-03.

لا يبدأ إنتاج فيلم أو ريل في أي من القناتين (لا صوت ولا صور ولا تحريك ولا مونتاج) حتى يجتاز
السيناريو نفسه وتغليفه كل الحراس النصية التي تنطبق عليه، فلا يُعاد المونتاج لخطأ نصي.
تشغّل البوابة بأدوات هذه النسخة من المصنع:
  lexical_guard (الألفاظ والدلالات واتجاه الأفعال)، text_gate (الإملاء والتشكيل)، lint (التنقص والتمريض)،
  thrill_gate (التشويق)، cta_gate (نداء الاشتراك)، meta_gate (البيانات)، policy_gate text (السياسات)،
  title_thumb_match_guard (عنوان مستقل لكل مصغّرة)، reel_originality_guard (كل ريل قصة تامة غير مكرّرة)،
  film_distinct_guard (الفيلم مختلف جوهريًا عن كل أفلام القناتين: الصيغة والزاوية والبنية والمدة والعنوان والمصغّرة والوصف)،
  sources_not_in_film (لا مصدر في كلام الراوي)،
  sources_in_description (المصادر ودرجاتها في الوصف).
وتكتب `preproduction_receipt.json` ببصمة كل مدخل نصي وكل أداة. يرفض `work_start.check`
(ومنه pre_generate وproduction_review وبوابة النشر المختوم) وأدوات الرسم والمونتاج عبر envpaths
أيَّ حلقة بلا إيصال ناجح مطابق للنص الحالي ولأدوات النسخة الحالية.

الاستعمال: python tools/preproduction_gate.py PROJECT            # يشغّل الحراس ويكتب الإيصال
           python tools/preproduction_gate.py --require PROJECT  # يتحقق من الإيصال (بوابة النشر)
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
RECEIPT = "preproduction_receipt.json"
INPUTS = ("script.md", "script_lines.txt", "blocks.json", "publish.json", "thumbs.json", "titles.json",
          "reels.json", "lexical_review.json", "meta.md", "cards.json", "chapters.json", "sections.json", "film_plan.json",
          "fingerprint.json", "queue_items.json", "routed_assets.json", "shotlist.json", "shots.json", "style_bible.json",
          "claims.json")
TOOLS = ("preproduction_gate.py", "lexical_guard.py", "data/lexical_rules.json", "text_gate.py",
         "data/text_gate_mistakes.json", "lint.py", "thrill_gate.py", "cta_gate.py", "meta_gate.py",
         "policy_gate.py", "title_thumb_match_guard.py", "reel_originality_guard.py",
         "data/reel_originality_rules.json", "film_distinct_guard.py", "yt_policy_guard.py",
         "fingerprint_guard.py", "queue_contract_guard.py", "image_prompts.py")
SOURCE_WORDS = ("رواه", "أخرجه", "اخرجه", "المصدر", "مصادر", "المصادر", "صححه", "حسنه", "إسناده", "اسناده",
                "بسند", "الألباني", "الالباني", "تاريخ الطبري", "البداية والنهاية", "سير أعلام النبلاء",
                "صحيح البخاري", "صحيح مسلم")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprint(root: Path) -> dict:
    inputs = {n: sha(root / n) for n in INPUTS if (root / n).exists()}
    reels = root / "reels"
    if reels.is_dir():
        for p in sorted(reels.glob("*/blocks.json")):
            inputs[str(p.relative_to(root))] = sha(p)
    tools = {t: sha(HERE / t) for t in TOOLS if (HERE / t).exists()}
    return {"inputs": inputs, "tools": tools}


def _run(args) -> tuple[bool, str]:
    r = subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, cwd=HERE.parent)
    return r.returncode == 0, (r.stdout + r.stderr).strip()[-1500:]


def _sources_not_in_film(root: Path) -> tuple[bool, str]:
    sys.path.insert(0, str(HERE))
    import lexical_guard
    hits = []
    for where, cat, text in lexical_guard.collect(root):
        if cat == "desc":
            continue
        plain = lexical_guard.norm(text)
        for w in SOURCE_WORDS:
            if lexical_guard.norm(w) in plain:
                hits.append(f"{where}: «{w}»")
    return (not hits), ("مصدر أو درجة في كلام الراوي أو على الشاشة: " + "؛ ".join(hits[:8])) if hits else "لا مصدر داخل الفيلم"


def _sources_in_description(root: Path) -> tuple[bool, str]:
    p = root / "publish.json"
    if not p.exists():
        return False, "publish.json غائب: الوصف ومصادره شرط قبل الإنتاج"
    pub = json.loads(p.read_text(encoding="utf-8"))
    film = pub.get("film", pub)
    desc = str(film.get("description", ""))
    ok = "المصادر" in desc
    return ok, "المصادر في وصف الفيلم" if ok else "وصف الفيلم بلا قسم «المصادر» ودرجاتها"


def _registered_film_for_reels(root: Path) -> str | None:
    """أمر المالك 2026-12-15: مشروع ريلزات فقط (reels_only مع بيان reels) مرتبط بفيلم مسجل في سجل الأفلام.
    يعيد slug الفيلم المسجل أو None. التسجيل بمعيار G11 نفسه (film_distinct_guard.is_registered على film_plan.json)،
    ومعرّف الفيلم المرتبط في publish.json يجب أن يطابق video_id المسجل لذلك الفيلم."""
    p = root / "publish.json"
    if not p.exists() or not (root / "film_plan.json").exists():
        return None
    try:
        pub = json.loads(p.read_text(encoding="utf-8"))
    except ValueError:
        return None
    if not (pub.get("reels_only") and pub.get("reels")):
        return None
    sys.path.insert(0, str(HERE))
    import film_distinct_guard as fdg
    try:
        if not fdg.is_registered(root):
            return None
        slug = fdg.load_plan(root).get("slug") or root.name
    except (fdg.Blocked, ValueError):
        return None
    entry = next((f for f in fdg.load_registry() if f.get("slug") == slug), {})
    vid = entry.get("video_id")
    linked = {pub.get("film_video_id"), pub.get("related_video_id")} - {None, ""}
    if not vid or linked != {vid}:
        return None
    return slug


def checks(root: Path) -> list[tuple[str, bool, str]]:
    root = Path(root).resolve()
    if not any((root / n).exists() for n in ("script.md", "script_lines.txt", "blocks.json")):
        return [("script", False, "لا سيناريو في الحلقة (script.md أو script_lines.txt أو blocks.json)")]
    out = [("lexical_guard", *_run([HERE / "lexical_guard.py", root])),
           ("text_gate", *_run([HERE / "text_gate.py", root]))]
    for name in ("script_lines.txt", "script.md"):
        if (root / name).exists():
            out.append(("lint:" + name, *_run([HERE / "lint.py", root / name])))
    if (root / "blocks.json").exists():
        thrill = [HERE / "thrill_gate.py", root]
        if (root / "thumbs.json").exists():
            thrill += ["--thumbs", root / "thumbs.json"]
        out.append(("thrill_gate", *_run(thrill)))
        out.append(("cta_gate", *_run([HERE / "cta_gate.py", root])))
    out.append(("meta_gate", *_run([HERE / "meta_gate.py", root])))
    with tempfile.TemporaryDirectory() as tmp:
        out.append(("policy_gate_text", *_run([HERE / "policy_gate.py", "text", root, "--out", Path(tmp) / "p.json"])))
    out.append(("title_thumb_match_guard", *_run([HERE / "title_thumb_match_guard.py", root, "--kind", "film"])))
    if (root / "reels.json").exists() or (root / "publish.json").exists():
        out.append(("reel_originality_guard", *_run([HERE / "reel_originality_guard.py", root])))
    linked = _registered_film_for_reels(root)
    if linked:
        # أمر المالك 2026-12-15: ريلزات لفيلم مسجل لا تُفحص بحارسَي الفيلم الطويل، كما يفعل G11 في yt_policy_guard
        why = "ريلزات فقط لفيلم مسجل في سجل الأفلام (%s): حارس الفيلم الطويل لا ينطبق، كما G11" % linked
        out.append(("film_distinct_guard", True, why))
        out.append(("fingerprint_guard", True, why))
    else:
        out.append(("film_distinct_guard", *_run([HERE / "film_distinct_guard.py", root])))
        out.append(("fingerprint_guard", *_run([HERE / "fingerprint_guard.py", root])))
    # أمر المالك 2026-12-14: لا يُدفع طابور صور بلا شرط قبول لكل صورة، ولا مصغرات وعناوين بلا دليل وتمايز
    out.append(("queue_contract_guard", *_run([HERE / "queue_contract_guard.py", root])))
    out.append(("sources_not_in_film", *_sources_not_in_film(root)))
    out.append(("sources_in_description", *_sources_in_description(root)))
    return out


def run(root) -> int:
    root = Path(root).resolve()
    results = checks(root)
    for name, ok, log in results:
        print(("✅ " if ok else "✗ ") + name + ("" if ok else "\n    " + log.replace("\n", "\n    ")))
    passed = all(ok for _, ok, _ in results)
    receipt = dict(fingerprint(root), passed=passed, checks={n: ok for n, ok, _ in results},
                   at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    (root / RECEIPT).write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    print("✅ بوابة ما قبل الإنتاج: يجوز بدء الإنتاج" if passed else
          "⛔ بوابة ما قبل الإنتاج: يُصلح السيناريو أولًا؛ لا صوت ولا صور ولا تحريك ولا مونتاج")
    return 0 if passed else 1


def require(root) -> None:
    root = Path(root)
    p = root / RECEIPT
    if not p.exists():
        raise ValueError("لا إيصال لبوابة ما قبل الإنتاج: python tools/preproduction_gate.py " + str(root))
    rec = json.loads(p.read_text(encoding="utf-8"))
    if rec.get("passed") is not True:
        raise ValueError("إيصال بوابة ما قبل الإنتاج راسب؛ أصلح السيناريو وأعد تشغيلها")
    now = fingerprint(root)
    if rec.get("inputs") != now["inputs"]:
        changed = sorted(set(rec.get("inputs", {}).items()) ^ set(now["inputs"].items()))
        raise ValueError("تغيّر نص الحلقة بعد بوابة ما قبل الإنتاج: " + "، ".join(sorted({k for k, _ in changed})))
    if rec.get("tools") != now["tools"]:
        raise ValueError("إيصال بوابة ما قبل الإنتاج صدر من أدوات غير أدوات هذه النسخة من المصنع؛ أعد تشغيلها")


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) == 2 and argv[0] == "--require":
        try:
            require(argv[1])
        except ValueError as e:
            print("⛔", e)
            return 1
        print("✅ إيصال ما قبل الإنتاج مطابق للنص الحالي ولأدوات هذه النسخة")
        return 0
    if len(argv) != 1:
        print(__doc__)
        return 2
    return run(argv[0])


if __name__ == "__main__":
    sys.exit(main())
