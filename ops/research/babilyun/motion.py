# -*- coding: utf-8 -*-
"""صنف حركة كل لقطة ومحرّكها ⇒ motion_classes.json (قاعدة المالك 2026-12-29: التحريك المفيد وحده؛ جروك لفعل يؤديه جسد أو وجه، وما سواه مجاني).

يستدعيه build.py بعد shots.json. وما قُبل من مقطع أو مراجعة يبقى ما دامت الصورة والصنف كما هما.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "motion_classes.json")
# اللقطات الحيّة التي لا يتحرك فيها جسم؛ وكل حيّة سواها حركة أجسام
FREE = {}
# نفد رصيد جروك بعد 23 مقطعًا: صور hybrid.json يحرّكها tools/hybrid_motion.py بأمر المالك 2026-12-28 (ops/locks.json: body_free_motion)
with open(os.path.join(HERE, "hybrid.json"), encoding="utf-8") as _f:
    HYBRID = set(json.load(_f))
# الأمر الثاني (أمر المالك 2026-12-29): ما وصل من مقاطع جروك وقُبل بالعين يحل محل الهجين (grok_2_accepted.json: {الصورة: ما رُئي})
with open(os.path.join(HERE, "grok_2_accepted.json"), encoding="utf-8") as _f:
    HYBRID -= set(json.load(_f))
import grok_extra  # noqa: E402
with open(os.path.join(HERE, "blocks.json"), encoding="utf-8") as _f:
    TEXT = {b["id"]: b["text"] for b in json.load(_f)}
KEEP = ("clip_sha256", "generation_id", "review")
TRIAL = {"status": "passed", "ref": "khaybar-madar-trial-2026-12-21", "sample_passed": "6 من 11",
         "approved_by": "المالك فوّض القرار 2026-12-21، والتجربة نفسها في ops/research/khaybar/madar_trial.md؛ وكل لقطة هنا تُراجع بالعين"}


def rows(shots):
    try:
        with open(P, encoding="utf-8") as f:
            old = {r["id"]: r for r in json.load(f)["shots"]}
    except FileNotFoundError:
        old = {}
    out = []
    for s in shots:
        kind, img = s.get("kind"), s["file"].split(".")[0]
        if kind == "live":
            c, e = FREE.get(img, ("body", "hybrid" if img in HYBRID else "grok"))
            r = {"id": s["id"], "image": img, "kind_now": kind, "class": c, "engine": e}
        elif kind == "kb3d":
            r = {"id": s["id"], "image": img, "kind_now": kind, "class": "camera_ambient", "engine": "kb3d"}
        else:
            r = {"id": s["id"], "image": img, "kind_now": kind, "class": "map" if kind == "map" else "card", "engine": None}
        if r["engine"] == "grok":
            r["why"] = grok_extra.WHY.get(img) or "فعل يؤديه جسد وينطقه الراوي: " + " ".join(TEXT[b] for b in s["blocks"])[:90]
        o = old.get(s["id"], {})
        if (o.get("image"), o.get("class"), o.get("engine")) == (img, r["class"], r["engine"]):
            r.update({k: o[k] for k in KEEP if o.get(k)})
        out.append(r)
    return out


def main():
    with open(os.path.join(HERE, "shots.json"), encoding="utf-8") as f:
        r = rows(json.load(f))
    with open(P, "w", encoding="utf-8") as f:
        json.dump({"_وصف": "صنف حركة كل لقطة ومحرّكها ومراجعتها؛ يُبنى من motion.py. ما بلا clip_sha256 ينتظر مقطعه.",
                   "free_motion_trial": TRIAL, "shots": r}, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return r


if __name__ == "__main__":
    import collections
    print(collections.Counter((x["kind_now"], x["class"], x["engine"]) for x in main()))
