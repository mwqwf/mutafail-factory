# -*- coding: utf-8 -*-
"""بوابة نص الريلز قبل أول توليد — أمر المالك 2026-12-24: «اجعل هذه المشكلة غير قابلة للتكرار».

الريلز المستقلة لا تمر ببوابة ما قبل الإنتاج، فكانت حراس نصها تعمل أول مرة عند الرفع، وتكتفي بالتنبيه لأن الرفع خاص.
هذه البوابة تجمع كل ما يحكم على النص والبيانات وحدهما، وتوقف قبل الصوت والصور:
  الترضي والترحم والصلاة على النبي ﷺ · الإملاء · اللفظ الموهم · سياسة يوتيوب نصاً · بيان الشورت وعنوانه ووصفه ومصادره
  · تكرار نص أو افتتاح أو هيكل بين ريلز الدفعة أو مع ما رُفع سابقاً.

    python3 tools/reels_text_gate.py ops/research/<slug>        # يستدعيها build.py وstage_reels.sh
    python3 tools/reels_text_gate.py --voice ops/voice/<f>.json # يستدعيها voice-sample.yml قبل المفاتيح

ملف الصوت يُفحص نصه نفسه، وإن كان لدفعة ريلز وجب أن يطابق كتلها المفحوصة حرفاً بحرف. لا مفتاح تجاوز.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import honorifics_guard  # noqa: E402
import reel_story_gate  # noqa: E402
import yt_policy_guard as yt  # noqa: E402

TOOLS = (("honorifics_guard.py", "{p}", "--no-log"), ("text_gate.py", "{p}"), ("lexical_guard.py", "{p}"), ("policy_gate.py", "text", "{p}"))
SAME_REEL = 0.6   # ما فوقه نسخة مصححة من الريل نفسه لا ريل يعيد غيره


def _json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_reels(pub: dict, history: list[dict]) -> list[str]:
    """بيان كل شورت، والتشابه داخل الدفعة ومع سابقاتها."""
    bad, seen = [], []
    for r in pub["reels"]:
        sh = r.get("short") or {}
        for check in (lambda: yt.check_short_manifest(sh, r.get("title", ""), channel=pub.get("channel")),
                      lambda: yt.check_short_description(r.get("description", ""))):
            try:
                check()
            except yt.Blocked as e:
                bad.append(f"{r['id']}: {e}")
        script = sh.get("script", "")
        for old in seen + [h for h in history if yt.sim(script, h.get("script", "")) < SAME_REEL]:
            if yt.sim(script, old.get("script", "")) > yt.SHORT_SIM:
                bad.append(f"{r['id']}: نصه يشبه «{old.get('title', '')[:50]}» أكثر من 30٪")
            a, b = yt._sentences(script), yt._sentences(old.get("script", ""))
            if a and b and (yt.sim(a[0], b[0]) >= yt.SHORT_REPEAT_SIM or yt.sim(a[-1], b[-1]) >= yt.SHORT_REPEAT_SIM):
                bad.append(f"{r['id']}: افتتاحه أو خاتمته يتكرران من «{old.get('title', '')[:50]}»")
        if any([yt.norm(x) for x in sh.get("structure", [])] == [yt.norm(x) for x in o["structure"]] for o in seen):
            bad.append(f"{r['id']}: هيكله هو هيكل ريل آخر في الدفعة")
        seen.append({"title": r.get("title", ""), "script": script, "structure": sh.get("structure", [])})
    return bad


def check_papers(proj: Path) -> list[str]:
    """ورقتان لا يقوم الرفع بدونهما: وجهة القناة وحقوق الأصول. غابتا من الدفعة الرابعة فلم يظهر ذلك إلا عند الرفع (2026-12-25)."""
    bad = [f"{n} غائب: يسقط به الرفع بعد المونتاج، فيُكتب الآن" for n in ("production_review.json", "rights.json") if not (proj / n).exists()]
    if not bad and _json(proj / "production_review.json").get("channel_id") != _json(proj / "publish.json").get("channel_id"):
        bad.append("production_review.json: قناته غير قناة publish.json")
    return bad


def check_project(proj: Path) -> list[str]:
    bad = check_papers(proj)
    for tool, *args in TOOLS:
        o = subprocess.run([sys.executable, str(HERE / tool), *(a.format(p=proj) for a in args)], capture_output=True, text=True)
        if o.returncode:
            bad.append(f"{tool}:\n" + "\n".join("   " + l for l in (o.stdout + o.stderr).strip().splitlines()[-25:]))
    bad += reel_story_gate.check_project(proj)      # الريل القصصي وحده (حقل story)
    pub = _json(proj / "publish.json")
    return bad + check_reels(pub, yt.load_shorts().get(pub.get("channel_id", ""), []))


def check_voice(path: Path, root: Path = ROOT) -> list[str]:
    spec = _json(path)
    lines = [b for v in spec["variants"].values() for b in v]
    guard, bad = honorifics_guard.Guard(), []
    proj = root / "ops" / "research" / re.sub(r"-fix\d*$", "", spec["slug"])
    batch = _json(proj / "blocks.json") if (proj / "reels.json").exists() and (proj / "publish.json").exists() else []
    quoted = {b["text"] for b in batch if str(b.get("role", "")).startswith("Q")}     # كلام الشخصيات المنقول، يفحصه حارسه بدوره
    for text in dict.fromkeys(b["text"] for b in lines if b["text"] not in quoted):
        bad += [honorifics_guard.fmt({**v, "file": path.name, "line": 1}) for v in guard.check_text(text, spoken=True)]
    if batch:
        approved = {b["text"] for b in batch}
        bad += [f"{b['id']}: نصه ليس في {proj.name}/blocks.json المفحوص؛ عدّل build.py وأعد البناء" for b in lines if b["text"] not in approved]
        bad += check_project(proj)
    return bad


def main(argv: list[str]) -> int:
    if argv[:1] == ["--voice"] and len(argv) == 2:
        bad = check_voice(Path(argv[1]))
    elif len(argv) == 1:
        bad = check_project(Path(argv[0]))
    else:
        print(__doc__)
        return 2
    for b in bad:
        print("⛔", b)
    print("⛔ بوابة نص الريلز: لا صوت ولا صور ولا ختم قبل الإصلاح" if bad else "✅ بوابة نص الريلز: كل حراس النص والبيانات سليمة")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
