# -*- coding: utf-8 -*-
"""بطاقات البصمة على الشاشة فعلاً (مراجعة خيبر 2026-12-22).

حارس البصمة كان يكتفي بوجود ملف كل بطاقة معلنة في fingerprint.json، ولا أداة تضعها في الفيلم؛ فخرج خيبر الأول
بلا بطاقات المصدر الثلاث ولا بطاقتي المقارنة. هنا تُربط كل بطاقة بلقطتها من كلام الراوي نفسه:
  source_cards: عند أول كلمة من `voice` في الكتلة التي تقولها، ثلاث ثوان في النصف الأسفل من المنطقة الآمنة.
  comparisons: على لقطات صورتها C01/C02… (بطاقتها cards/cmp_C01.png) طوال اللقطات المتتابعة.
وما لا يجد موضعه خطأ يوقف الإنتاج قبل أي توليد (tools/preproduction_gate.py) لا بعد المونتاج.
"""
from __future__ import annotations

import json
import os
import re

HAREKAT = re.compile("[\u064b-\u0652\u0670\u0640]")
PUNCT = re.compile(r"[^\w\s]", re.U)


def norm(t: str) -> list[str]:
    t = PUNCT.sub(" ", HAREKAT.sub("", t or ""))
    return re.sub("[أإآٱ]", "ا", t).split()


def _find(words: list, phrase: list) -> int:
    """موضع العبارة متتابعةً، أو -1."""
    n = len(phrase)
    for i in range(len(words) - n + 1):
        if n and words[i:i + n] == phrase:
            return i
    return -1


def plan(proj: str, shots: list, blocks: list) -> tuple[dict, list]:
    """({معرّف اللقطة: [بطاقة]}، أخطاء)."""
    p = os.path.join(str(proj), "fingerprint.json")
    if not os.path.exists(p):
        return {}, []
    fp = json.load(open(p, encoding="utf-8"))
    out, errs = {}, []
    key = lambda e: os.path.splitext(os.path.basename(str(e.get("asset") or "")))[0]
    texts = {b["id"]: norm(b.get("text", "")) for b in blocks}
    for e in fp.get("source_cards") or []:
        ph = norm(e.get("voice", ""))
        hit = None
        # العبارة قد ترد في الافتتاحية أيضاً: يُؤخذ آخر موضع لها (البطاقة بعد الدقيقة الرابعة)
        for s in shots:
            words = [w for b in s.get("blocks", []) for w in texts.get(b, [])]
            i = _find(words, ph)
            if i >= 0:
                hit = (s["id"], i)
        if not hit:
            errs.append("بطاقة المصدر %s: عبارتها «%s» ليست في كلام أي لقطة" % (key(e), e.get("voice")))
            continue
        out.setdefault(hit[0], []).append({"kind": "source", "key": key(e), "index": hit[1], "dur": float(e.get("dur_s", 3))})
    for e in fp.get("comparisons") or []:
        k = key(e)
        img = k.replace("cmp_", "")
        on = [s["id"] for s in shots if os.path.splitext(str(s.get("file", "")))[0] == img]
        if not on:
            errs.append("بطاقة المقارنة %s: لا لقطة صورتها %s" % (k, img))
        for n, sid in enumerate(on):
            out.setdefault(sid, []).append({"kind": "compare", "key": k, "first": n == 0, "last": n == len(on) - 1})
    return out, errs


def attach(proj: str, shots: list, blocks: list) -> list:
    """يضع الخطة في حقل _fp لكل لقطة ويعيد الأخطاء."""
    pl, errs = plan(proj, shots, blocks)
    for s in shots:
        if s["id"] in pl:
            s["_fp"] = pl[s["id"]]
    return errs


def missing(proj) -> list:
    """أخطاء ربط البطاقات من ملفات الحلقة وحدها؛ لبوابة ما قبل الإنتاج."""
    rd = lambda n: json.load(open(os.path.join(str(proj), n), encoding="utf-8"))
    return plan(str(proj), rd("shots.json"), rd("blocks.json"))[1]
