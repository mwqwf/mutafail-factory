# -*- coding: utf-8 -*-
"""يبني حزمة فيلم «عمرو والزبير رضي الله عنهما في حصن بابليون» — وافق المالك على الموضوع 2026-12-28.

الصيغة: إعادة بناء جغرافية. يبدأ بعمرو داخل الحصن والصخرة فوق الباب، ثم يعود إلى الطريق والخندق والجبل، ثم السلم والباب من الداخل.
السيناريو في script.py، والصور في images.py، والمؤثرات في cues.py.
لا يولّد صوتًا ولا صورة.  ثم: python3 tools/preproduction_gate.py ops/research/babilyun
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE
SEC = 0.60  # ث/كلمة مع وقفتها: قياس خيبر المكتمل 2026-12-22

S = []


def sec(title, phase):
    S.append({"title": title, "phase": phase, "blocks": []})


def b(text, img, claim=None, role="N", speaker=None, hold=None, aid=None):
    text = text.replace("ﷺ", "صَلَّى اللَّهُ عَلَيْهِ وَسَلَّمَ")
    S[-1]["blocks"].append({"role": role, "text": text, "img": img, "speaker": speaker, "claim": claim, "hold": hold, "aid": aid})


def h(img, s):
    b("", img, hold=s)


exec((HERE / "script.py").read_text(encoding="utf-8"))

# ── الكتل والفصول ─────────────────────────────────────────────
blocks, sections, lines, n = [], [], [], 0
PINNED = {x["aid"] for s in S for x in s["blocks"] if x.get("aid")}
for s in S:
    first = True
    for x in s["blocks"]:
        if x["hold"]:
            continue
        if x["aid"]:
            bid = x["aid"]
        else:
            n += 1
            while "d_%03d" % n in PINNED:
                n += 1
            bid = "d_%03d" % n
        x["id"] = bid
        e = {"id": bid, "role": x["role"], "text": x["text"]}
        if x["speaker"]:
            e["speaker"] = x["speaker"]
        if x["claim"]:
            e["claim"] = x["claim"]
        blocks.append(e)
        if first:
            se = {"id": bid, "title": s["title"]}
            if s["phase"]:
                se["phase"] = s["phase"]
            sections.append(se)
            lines.append("\n## [%s]" % s["title"])
            first = False
        lines.append("%s|%s|%s" % (bid, x["role"], x["text"]))

HAR = re.compile(r"[ً-ْٰـ]")
plain = lambda t: HAR.sub("", t)
words = lambda t: len(plain(t).split())
start, t = {}, 0.0
for x in blocks:
    start[x["id"]] = t
    t += words(x["text"]) * SEC
RUNTIME = round(t)
# بعد الصوت: الأزمنة المقيسة من المونتاج (film_bt.json) بدل التقدير — أمر المالك 2026-12-22: المواضع والمدة تُكتب من القياس
MEASURED = json.loads((P / "voice_bt.json").read_text(encoding="utf-8")) if (P / "voice_bt.json").exists() else None
if MEASURED:
    start, RUNTIME = {k: v[0] for k, v in MEASURED.items()}, round(max(v[1] for v in MEASURED.values()))


def at(voice):
    v = plain(voice)
    for x in blocks:
        if v in plain(x["text"]):
            return round(start[x["id"]] + 0.5, 1)
    raise SystemExit("جملة غائبة: " + voice)


def jw(name, obj):
    (P / name).write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


jw("blocks.json", blocks)
jw("sections.json", sections)
(P / "script.md").write_text(
    "# سيناريو «عمرو والزبير رضي الله عنهما في حصن بابليون» — 2026-12-28\n"
    "# الصيغة: <الكتلة>|<الدور>|<النص> — N الراوي. المصادر ودرجاتها في الوصف وبطاقات fingerprint.json.\n"
    + "\n".join(lines) + "\n", encoding="utf-8")
print("✅ %d كتلة · %d فصل · %d ث (%.1f د) · %d كلمة" % (len(blocks), len(sections), RUNTIME, RUNTIME / 60,
                                                         sum(words(x["text"]) for x in blocks)))
if "--script-only" in sys.argv:
    raise SystemExit(0)
exec((HERE / "build_assets.py").read_text(encoding="utf-8"))
sys.path.insert(0, str(HERE))
import motion  # noqa: E402
motion.main()
