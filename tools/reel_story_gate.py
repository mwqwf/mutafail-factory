# -*- coding: utf-8 -*-
"""بوابة بناء الريل القصصي — أمر المالك 2026-12-25: «نحن نريد أسباب النجاح وتطبيقات عندنا»، لا نسخ موضوعات غيرنا.

الأرقام من تشريح 17 مقطعاً ناجحاً و16 متعثراً في موضوعات متقاربة و6 من ريلزاتنا بمعيار واحد (style.json في الإصدار الخاص،
والخلاصة في ops/research/reel_success_2026-12-25.md):
  الحوار 30٪ من كلام الناجح و16٪ من المتعثر و5٪ عندنا · والسؤال يُجاب عند 94٪ من مدة الناجح و74٪ عندنا
  · والناجح يطيل المشهد ولا يكدّس الأحداث · والمتعثر يطلب الاشتراك في أول القصة ويبدأ بـ«هل تعلم».
هي قرائن من عينة صغيرة لا قوانين، فالبوابة تفرض البناء ولا تَعِد بانتشار.

    python3 tools/reel_story_gate.py ops/research/<slug>

تعمل على كل ريل في reels.json فيه حقل story: hero وwants وquestion وanswer (كتلة الجواب) وshare (الجملة التي تُرسل للغير).
والكتلة quoted كلام منقول بلفظه يقوله الراوي (كلام النبي ﷺ لا يُؤدّى صوته، وكلام امرأة): يُحسب من الحوار كما حسبته الدراسة.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

DIALOGUE = 0.18          # أدنى نصيب من الكلمات بلسان الشخصيات (بين المتعثر 16٪ والناجح 30٪، وما ينقله الراوي حوار أيضاً)
ANSWER_AT = 0.70         # لا يُكشف جواب السؤال قبل هذا الموضع من الكلام
FIRST_WORDS = 14         # الجملة الأولى تُفهم في نفس واحد
WORDS = (70, 190)        # نحو 40 إلى 105 ثوانٍ
BANNED_OPEN = ("هل تعلم", "هل سمعت", "تخيل", "السلام عليكم", "في هذا الفيديو", "اليوم سنتحدث", "قصة")
BANNED_ANY = ("اشترك", "لايك", "اكتب في التعليقات", "تشهد لك يوم القيامة", "أستحلفك", "شارك المقطع")
FIELDS = ("hero", "wants", "question", "answer", "share")


def plain(t: str) -> str:
    t = re.sub(r"[\u064b-\u0652\u0670\u0640]", "", t)
    return re.sub(r"\s+", " ", re.sub("[أإآٱ]", "ا", t)).strip()


def count(b: dict) -> int:
    return len(plain(b["text"]).split())


def check(reel: dict, blocks: list[dict]) -> list[str]:
    story, bad = reel["story"], []
    bad += [f"بطاقة القصة ينقصها {f}" for f in FIELDS if not story.get(f)]
    if bad:
        return bad
    ids = [b["id"] for b in blocks]
    total = sum(map(count, blocks))
    said = sum(count(b) for b in blocks if b.get("speaker") or b.get("quoted"))
    if said / total < DIALOGUE:
        bad.append(f"الحوار بلسان الشخصيات {said / total:.0%}، والأدنى {DIALOGUE:.0%}: دع أصحاب القصة يتكلمون من نص المصدر")
    if not WORDS[0] <= total <= WORDS[1]:
        bad.append(f"{total} كلمة، والنطاق {WORDS[0]}–{WORDS[1]}")
    if count(blocks[0]) > FIRST_WORDS:
        bad.append(f"الجملة الأولى {count(blocks[0])} كلمة، والحد {FIRST_WORDS}")
    first, script = plain(blocks[0]["text"]), plain(" ".join(b["text"] for b in blocks))
    bad += [f"يبدأ بـ«{w}»: ابدأ من داخل الحدث" for w in BANNED_OPEN if re.match(re.escape(plain(w)) + r"\b", first)]
    bad += [f"فيه «{w}»: لا طلب تفاعل داخل القصة" for w in BANNED_ANY if plain(w) in script]
    for f in ("answer", "share"):
        if story[f] not in ids:
            bad.append(f"{f}: الكتلة {story[f]} ليست في الريل")
    if story["answer"] in ids:
        at = sum(map(count, blocks[:ids.index(story["answer"])])) / total
        if at < ANSWER_AT:
            bad.append(f"الجواب عند {at:.0%} من الكلام، والأدنى {ANSWER_AT:.0%}: أخّره أو افتح سؤالاً أكبر")
    if story["share"] in ids and ids.index(story["share"]) < len(ids) - 2:
        bad.append("الجملة التي تُرسل للغير ليست في الختام")
    return bad


def check_project(proj: Path) -> list[str]:
    load = lambda n: json.loads((proj / n).read_text(encoding="utf-8"))  # noqa: E731
    by = {b["id"]: b for b in load("blocks.json")}
    return [f"{r['id']}: {x}" for r in load("reels.json") if r.get("story") for x in check(r, [by[i] for i in r["blocks"]])]


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 2
    bad = check_project(Path(argv[0]))
    print("\n".join(f"⛔ {b}" for b in bad) or "✅ بناء القصة: حوار وسؤال معلّق وختام يُنقل")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
