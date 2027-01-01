# -*- coding: utf-8 -*-
"""ورقة الصوت لوكيل المتصفح: نص كل فصل وتوجيه أدائه واسم ملفه — طلب المالك 2026-12-28.

تُستعمل حين لا يعمل سير الصوت (weekly-film.yml) ولا مفتاح في الجلسة: يولّد وكيل المتصفح ملفاً لكل فصل من استوديو جوجل المجاني
بالنموذج والصوت المقفولين في ops/locks.json، ثم يُقطّع هنا إلى كتله. لا تولّد شيئاً ولا تقرأ مفتاحاً.

    python3 tools/voice_sheet.py PROJECT OUT.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import locks  # noqa: E402


def chapters(proj: Path) -> list[dict]:
    """الفصول بترتيبها: العنوان والأداء وكتل الكلام. الأداء واحد في الفصل، وإلا رُفض: الملف الواحد له توجيه واحد."""
    rd = lambda n: json.loads((proj / n).read_text(encoding="utf-8"))
    blocks, secs, cast = rd("blocks.json"), rd("sections.json"), rd("casting.json")
    first = {s["id"]: s["title"] for s in secs}
    out = []
    for b in blocks:
        if b["id"] in first:
            out.append({"title": first[b["id"]], "blocks": [], "styles": set()})
        if not out:
            raise ValueError("كتلة قبل أول فصل: " + b["id"])
        out[-1]["blocks"].append(b)
        out[-1]["styles"].add(cast["block_styles"].get(b["id"], cast["narrator"]["style"]))
    for c in out:
        if len(c["styles"]) != 1:
            raise ValueError("أكثر من أداء في فصل «%s»" % c["title"])
        c["direction"] = cast["narrator"]["styles"][c["styles"].pop()]
    if [c["title"] for c in out] != [s["title"] for s in secs]:
        raise ValueError("فصول sections.json لا تطابق الكتل")
    return out


def sheet(proj: Path) -> str:
    lk, chs = locks.load(), chapters(proj)
    L = ["# ورقة الصوت — %s" % proj.name, "",
         "النموذج `%s` والصوت `%s` في كل الملفات. %d ملفاً، ملف لكل فصل." % (lk["tts_model"], lk["narrator_voice"], len(chs)), ""]
    for n, c in enumerate(chs, 1):
        L += ["## %02d · %s" % (n, c["title"]), "", "اسم الملف: `ch%02d.wav` · عدد الجمل: %d" % (n, len(c["blocks"])), "",
              "توجيه الأداء (خانة التعليمات):", "", "```text", c["direction"], "```", "",
              "النص (خانة الكلام):", "", "```text", "\n\n".join(b["text"] for b in c["blocks"]), "```", ""]
    return "\n".join(L)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    Path(sys.argv[2]).write_text(sheet(Path(sys.argv[1])), encoding="utf-8")
    print("✅ %s: %d فصلاً" % (sys.argv[2], len(chapters(Path(sys.argv[1])))))
