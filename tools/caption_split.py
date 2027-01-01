# -*- coding: utf-8 -*-
"""الكابشن ثلاث كلمات كحدّ أقصى — أمر المالك 2027-01-01. يقسّم سطر النص قطعاً من كلمة إلى ثلاث بلا تغيير حرف فيه.

ما لا يُقسم: «رحمه الله» و«رضي الله عنه» والتكبير، و«النبي ﷺ» كلمة واحدة. ولا تنتهي قطعة بحرف ينتظر ما بعده («في»، «من»، «لا»).
واستثناء واحد من العدد: كلمة التوحيد «لا إله إلا الله» لا تُقطع أبداً، فقطعها يُظهر النفي وحده على الشاشة.
"""
from __future__ import annotations

import re

MAX = 3
MARKS = re.compile(r"[\u064b-\u065f\u0670\u0640]|[^\w\s]")
WHOLE = [p.split() for p in ("لا اله الا الله", "محمد رسول الله", "رضي الله عنه", "رضي الله عنها", "رضي الله عنهم", "رضي الله عنهما", "عليه السلام",
                             "رحمه الله", "رحمهم الله", "الله اكبر", "سبحان الله", "الحمد لله", "ان شاء الله", "رسول الله", "عبد الله", "عبد الرحمن",
                             "صلاح الدين", "سيف الله", "باذن الله", "بيت المقدس", "صلى الله عليه وسلم")]
WAITS = set("في من الى على عن حتى ثم او ام لا لم لن ما ان اذا لو قد كان الا يا بين بعد قبل عند مع كل غير ابن ابو ابي بن بنو بني ام اي هل الذي التي وفي ومن والى وعلى وعن ولا ولم "
            "ولن وما وان واذا ولو وقد وكان فلا فلم فما فان فاذا فقد سوى حين كما لكن ولكن هذا هذه ذلك تلك لذلك ذو ذي ذا".split())


def key(w: str) -> str:
    return re.sub("[أإآٱ]", "ا", MARKS.sub("", w)).strip()


def split(line: str) -> list[str]:
    words = line.split()
    ks, n = [key(w) for w in words], len(words)
    lock = [False] * (n + 1)                                  # lock[i]: لا قطع قبل الكلمة i
    units = [1] * n                                           # «ﷺ» ليست كلمة تُقرأ مستقلة
    for i, w in enumerate(words):
        if MARKS.sub("", w) == "" or "ﷺ" in w and len(w.strip("،.!؟:")) == 1:
            units[i], lock[i] = 0, i > 0
    tawhid = [False] * n
    for p in WHOLE:
        for i in range(n - len(p) + 1):
            if all(k == q or j == 0 and k in ("و" + q, "ف" + q) for j, (k, q) in enumerate(zip(ks[i:], p))):
                for j in range(i + 1, i + len(p)):
                    lock[j] = True
                if len(p) > MAX:
                    for j in range(i, i + len(p)):
                        tawhid[j] = True
    best = [(0.0, [])] + [None] * n
    for e in range(1, n + 1):
        for s in range(e):
            c = sum(units[s:e])
            if best[s] is None or lock[s] and s or (c > MAX and not all(tawhid[s:e])):
                continue
            cost = best[s][0] + 1.0 + (1.2 if c == 1 and n > 1 else 0) + (1.5 if c == 1 and n > 1 and len(''.join(ks[s:e])) < 5 else 0) + (2.5 if e < n and ks[e - 1] in WAITS else 0)
            if e < n and re.search(r"[،!؟:.]$", words[e - 1]):
                cost -= 0.6                                   # القطع عند علامة الوقف أولى
            cost += sum(1.0 for j in range(s, e - 1) if re.search(r"[،!؟:.]$", words[j]))
            if best[e] is None or cost < best[e][0]:
                best[e] = (cost, best[s][1] + [" ".join(words[s:e])])
    return best[n][1] if best[n] else [line]


def too_long(text: str) -> bool:
    """للحارس: أكثر من ثلاث كلمات مقروءة، وليست كلمة التوحيد."""
    ws = [w for w in text.replace("\u00a0ﷺ", "").replace("ﷺ", "").split() if MARKS.sub("", w)]
    return len(ws) > MAX and [key(w) for w in ws] not in ([*WHOLE[0]], ["و" + WHOLE[0][0], *WHOLE[0][1:]])
