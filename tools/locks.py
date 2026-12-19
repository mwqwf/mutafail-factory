# -*- coding: utf-8 -*-
"""الأقفال الرسمية للمصنع — أمر المالك 2026-12-19 («سد جميع الثغرات التي يأتي منها الوكلاء»).

السبب (فيلم «الكهف» 2026-12-17): كانت قاعدة «الصوت الرسمي gemini-3.8-flash-tts بصوت Charon» نثرًا في المهارة،
بينما مولّد الصوت يبدأ افتراضًا بنموذج 3.1 ثم احتياط 2.5، وسير العمل يقبل ثلاثة نماذج، وصوت الراوي يُقرأ من كل كتلة.
فولّد وكيلٌ الصوت بغير الرسمي وهو يظن أنه ملتزم، وأُعيد التوليد كاملًا. صار القفل في ملف واحد `ops/locks.json`
تقرؤه الأدوات نفسها، فلا يعتمد الالتزام على قراءة الوكيل.

الانحراف لفيلم واحد لا يكون إلا بسطر في `exceptions`:
  {"key": "tts_model", "value": "...", "slug": "...", "owner_decision": "نص أمر المالك", "expires": "YYYY-MM-DD"}

الاستعمال:
  python tools/locks.py audio PROJECT --slug SLUG --model MODEL   # قبل توليد الصوت (weekly-film)
  python tools/locks.py model --slug SLUG --model MODEL           # فحص النموذج وحده
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCKS = ROOT / "ops" / "locks.json"
NARRATOR_ROLES = (None, "", "N")


def load(path: Path | None = None) -> dict:
    return json.loads(Path(path or LOCKS).read_text(encoding="utf-8"))


def _excepted(locks: dict, key: str, value: str, slug: str, today: date | None = None) -> bool:
    today = today or date.today()
    for e in locks.get("exceptions") or []:
        if e.get("key") != key or e.get("value") != value or e.get("slug") != slug:
            continue
        if not str(e.get("owner_decision", "")).strip():
            continue
        try:
            if date.fromisoformat(str(e.get("expires"))) < today:
                continue
        except ValueError:
            continue
        return True
    return False


def check_model(model: str, slug: str, locks: dict | None = None, today: date | None = None) -> list[str]:
    locks = locks or load()
    want = locks["tts_model"]
    if model == want or _excepted(locks, "tts_model", model, slug, today):
        return []
    return [f"نموذج الصوت «{model}» غير الرسمي «{want}» (ops/locks.json). الانحراف يُعرض على المالك أولًا ثم يُكتب استثناءً باسم الفيلم"]


def check_blocks(blocks: list[dict], slug: str, locks: dict | None = None, today: date | None = None) -> list[str]:
    locks = locks or load()
    want = locks["narrator_voice"]
    bad = sorted({str(b.get("voice") or want) for b in blocks if b.get("role") in NARRATOR_ROLES}
                 - {want})
    bad = [v for v in bad if not _excepted(locks, "narrator_voice", v, slug, today)]
    if not bad:
        return []
    ids = [b.get("id", "?") for b in blocks if b.get("role") in NARRATOR_ROLES and str(b.get("voice") or want) in bad]
    return [f"صوت الراوي {'، '.join(bad)} غير الرسمي «{want}» في {len(ids)} كتلة (أولها {', '.join(map(str, ids[:5]))})"]


def check_reels(channel: str, meta: dict, locks: dict | None = None) -> list[str]:
    """أمر المالك 2026-12-19: لا ريلز في قناة المعارك أبداً، وفي الحكايات منفصلة عن الفيلم."""
    locks = locks or load()
    rule = (locks.get("reels") or {}).get(channel, "separate")
    has_reels = bool(meta.get("reels")) or bool(meta.get("reels_only"))
    has_film = bool(meta.get("film")) and not meta.get("reels_only")
    errs = []
    if rule == "frozen" and has_reels:
        errs.append("الريلز مجمّدة نهائياً في قناة %s (ops/locks.json reels) — لا ريلز في الحمولة" % channel)
    elif has_reels and has_film:
        errs.append("الريلز منفصلة عن الفيلم: تُرفع بحمولة ريلز وحدها (reels_only)، لا مع الفيلم")
    return errs


def check_reels_project(root: Path, channel: str, locks: dict | None = None) -> list[str]:
    """قبل الإنتاج: مشروع قناةٍ مجمّدة الريلز لا يحمل reels.json."""
    locks = locks or load()
    if (locks.get("reels") or {}).get(channel) == "frozen" and (Path(root) / "reels.json").exists():
        return ["reels.json في مشروع قناة %s والريلز مجمّدة فيها نهائياً — يُحذف الملف" % channel]
    return []


def _arg(argv: list[str], name: str) -> str:
    i = argv.index(name)
    return argv[i + 1]


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    try:
        cmd = argv[0]
        slug, model = _arg(argv, "--slug"), _arg(argv, "--model")
    except (IndexError, ValueError):
        print(__doc__)
        return 2
    errs = check_model(model, slug)
    if cmd == "audio":
        blocks = json.loads((Path(argv[1]) / "blocks.json").read_text(encoding="utf-8"))
        blocks = blocks.get("blocks", blocks) if isinstance(blocks, dict) else blocks
        errs += check_blocks(blocks, slug)
    elif cmd != "model":
        print(__doc__)
        return 2
    for e in errs:
        print("⛔", e)
    if not errs:
        print("✅ الأقفال الرسمية: النموذج والراوي مطابقان")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
