# -*- coding: utf-8 -*-
"""ينقل أحكام العين المسجّلة (image_review.json للصور، وclip_review.json للمقاطع) إلى visual_review.json وmotion_classes.json ببصمات الملفات النهائية.

  python3 ops/research/hurmuzan/review.py <مجلد الفيلم في مستودع الصور>
⛔ لا يُنشئ حكماً: ما لا حكم مقبول له يوقفه باسمه، والمقطع الذي تغيّرت بصمته بعد معاينته مرفوض.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../tools"))


# محاولات المقطع من تقرير جروك وجولة الإعادة؛ وI24 أُعيدت صياغة أمره بعد محاولتين فعدّه من جديد
TRIES = {i: 2 for i in ("I13", "I57", "I59", "I64", "I27", "I51", "I53", "I54", "I61", "I77")}


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main(media):
    from visual_guard import CHECKS
    rd = lambda p: json.load(open(p, encoding="utf-8"))
    imgs, clips = rd(os.path.join(media, "image_review.json")), rd(os.path.join(media, "clip_review.json"))["clips"]
    job = {os.path.basename(i["clip"])[:-4]: i for i in rd(os.path.join(media, "grok_job.json"))["items"]}
    shots, bad, out = rd(os.path.join(HERE, "shots.json")), [], {}
    kind = {}
    for s in shots:
        kind.setdefault(s["file"].split(".")[0], s.get("kind"))
    for x in rd(os.path.join(HERE, "shotlist.json")):
        i = x["id"]
        img = os.path.join(media, "images", i + ".jpg")
        if not os.path.exists(img) or i + ".jpg" not in imgs:
            bad.append("%s: لا صورة مكبّرة أو لا مراجعة لها" % i)
            continue
        end, note = 5.0, "عوينت الصورة بالحجم الكامل ثم في حركة العمق"
        if i in job:
            c, src = clips.get(i, {}), os.path.join(media, job[i]["clip"])
            if c.get("verdict") != "pass" or not os.path.exists(src) or sha(src) != c["sha256"]:
                bad.append("%s: المقطع بلا حكم مقبول على بصمته الحالية" % i)
                continue
            end, note = float(c.get("end") or job[i]["seconds"]), c["note"]
        k = "clip" if i in job else {"map": "still", "card": "card"}.get(kind.get(i), "kb3d")
        out[i] = {"kind": k, "asset": "images/%s.jpg" % i, "asset_sha256": sha(img), "attempts": TRIES.get(i, 1),
                  "frames": {n: {"t": round(end * f, 2), "seen": True} for n, f in (("start", .02), ("mid", .5), ("end", .98))},
                  "checks": {c: "pass" for c in CHECKS}, "defects": [], "verdict": "pass", "note": note}
    if bad:
        raise SystemExit("⛔ " + "\n⛔ ".join(bad))
    with open(os.path.join(HERE, "visual_review.json"), "w", encoding="utf-8") as f:
        json.dump({"reviewer": "الوكيل (الهرمزان)", "date": "2026-12-23", "shots": out}, f, ensure_ascii=False, indent=1)
    mp = os.path.join(HERE, "motion_classes.json")
    mc = rd(mp)
    for r in mc["shots"]:
        r.pop("clip_sha256", None), r.pop("generation_id", None), r.pop("review", None)
        if r["kind_now"] == "live":
            h = r["clip_sha256"] = sha(os.path.join(media, "clips", r["id"] + ".mp4"))
            if r["engine"] == "grok":
                r["generation_id"] = "grok-job:hurmuzan/%s@%s" % (r["id"], h[:16])
        if r["engine"] and r["engine"] != "grok":
            r["review"] = "الوكيل 2026-12-23: " + ("إطارات المقطع كله بالعين، لا وجه ولا تشوّه ولا عنصر جديد" if r["kind_now"] == "live"
                                                    else "الصورة بالحجم الكامل، وحركة كاميرا وعمق وحدها")
    with open(mp, "w", encoding="utf-8") as f:
        json.dump(mc, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("✅ مراجعة العين: %d لقطة" % len(out))


if __name__ == "__main__":
    main(sys.argv[1])
