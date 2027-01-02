# -*- coding: utf-8 -*-
"""قواعد المصنع على كل ريل، بأي أداة صُنعت صوره — أمر المالك 2027-01-01: «المؤثرات وغيرها من قواعد المصنع سارية على كل فيلم،
سواء صُنع بأدوات المصنع أو خارجها، فأصلح ذلك».

المجمّع tools/mkreel_short.py يقيس المزج والكابشن والخط ويكتبها في <ريل>.timeline.json مع بصمة كل ملف خرج منه. وهذه البوابة لا تسلّم ملفاً
إلى فيسبوك ولا إلى الختم إلا ومعه هذا القياس، والبصمة مطابقة، والقيم داخل الحدود. فريلٌ جُمع خارج المجمّع، أو سقطت مؤثراته، لا يخرج.

    python3 tools/reel_rules_gate.py PROJECT REELS_DIR
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HIT_MIN, ALL_MIN, GAP_MAX, WORDS = -17.0, -18.0, 8.0, 3     # حدود voice_first.py وcaption_split.py، يطابقها الاختبار


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def problems(project: Path, src: Path) -> list[str]:
    pub = json.loads((project / "publish.json").read_text(encoding="utf-8"))
    out = []
    for r in pub["reels"]:
        f, tl = src / r["file"], src.parent / (Path(r["file"]).stem + ".timeline.json")
        m = json.loads(tl.read_text(encoding="utf-8")).get("rules") if tl.exists() else None
        if not m:
            out.append(f"{r['id']}: بلا قياس المصنع: اجمعه بـtools/mkreel_short.py (الصور من أي أداة، والتجميع من المصنع)"); continue
        if not f.exists() or sha(f) not in m["sha256"]:
            out.append(f"{r['id']}: الملف ليس الذي خرج من المجمّع")
        if not m["hits"] or min(m["hits"]) < HIT_MIN or m["all"] < ALL_MIN or m["gap"] > GAP_MAX:
            out.append(f"{r['id']}: المؤثرات غائبة أو لا تُسمع (المجموع {m['all']:.0f} dB دون الكلام، وأطول فراغ {m['gap']:.0f} ث)")
        if m["caption_words"] > WORDS:
            out.append(f"{r['id']}: كابشن من {m['caption_words']} كلمات، والحد {WORDS}")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    bad = problems(Path(sys.argv[1]), Path(sys.argv[2]))
    sys.exit("⛔ " + "\n⛔ ".join(bad) if bad else print("✅ قواعد المصنع: المؤثرات مسموعة، والكابشن ثلاث كلمات كحد أقصى"))
