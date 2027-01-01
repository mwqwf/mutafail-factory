# -*- coding: utf-8 -*-
"""أمر جروك الثاني لحصن بابليون (أمر المالك 2026-12-29: «أريد التحريك المفيد لنا فقط لا المتكلف»، وأقل كلفة).

  python3 ops/research/babilyun/grok_extra.py <مجلد الفيلم في مستودع الصور>
لا يطلب إلا لقطة يقول الراوي فيها فعلًا يفعله جسد أو وجه ولا تقنع فيه الحركة الهجينة. والباقي يبقى على حركته المجانية.
الأوامر نفسها من grok_job.json، ويُسلَّم المقطع في clips_new/ ثم يُنقل إلى clips_src/ بعد معاينته.
"""
import json
import os
import sys

WHY = {
 "I32": "المنجنيق يرمي", "I35": "وجه القائد وهو يدبّر", "I37": "عمرو رضي الله عنه يمشي تحت الصخرة", "I38": "خروجه من الباب",
 "I49": "الوثوب على الفرس", "I50": "الحملة على الخيل الفارّة", "I52": "الفارس لا يلتفت إلى المتاع", "I53": "الحجارة تسقط من السور",
 "I61": "حمل السلم", "I66": "الصعود، وهو ذروة الفيلم", "I68": "رفع السيف والتكبير على رأس الحصن", "I69": "جواب المسلمين",
 "I71": "منع الناس عن السلم", "I74": "فزع القائد", "I77": "فتح الباب من الداخل", "I78": "دخول الحصن", "I88": "تسلق الشرفة",
}
# الصورة تبدأ بعد الفعل بلحظة، فالأمر القديم لا يطابقها
START = {
 "I32": "static camera; the stone keeps flying away from the camera toward the fortress and grows small, the long wooden arm rocks back and settles, the team straightens up from the hauled ropes, the wall stays undamaged",
 "I68": "slow low push-in; the man on the highest battlement, his back to the camera, lowers his sword arm to the shoulder then thrusts the straight sword up to the sky and holds it there, robe and turban end streaming in the wind, the light on the horizon grows",
}
LONG = {"I68"}       # مدته في الفيلم تسع ثوانٍ؛ والباقي ست تكفيه


def main(media):
    old = json.load(open(os.path.join(media, "grok_job.json"), encoding="utf-8"))
    by = {os.path.basename(i["clip"])[:-4]: i for i in old["items"]}
    items = [dict(by[k], clip="clips_new/%s.mp4" % k, seconds=10 if k in LONG else 6, why=w,
                  prompt=START[k] + by[k]["prompt"][by[k]["prompt"].index(". One continuous take"):] if k in START else by[k]["prompt"]) for k, w in WHY.items()]
    miss = [i["image"] for i in items if not os.path.exists(os.path.join(media, i["image"]))]
    if miss:
        raise SystemExit("⛔ صور غائبة: " + " ".join(miss))
    rules = old["rules"].replace("babilyun/clips_src/", "babilyun/clips_new/").replace(
        "محاولتان لكل مقطع على الأكثر، ثم اذكره في التقرير", "إعادة واحدة للمعيب فقط، ولا تولّد نسخًا للمفاضلة، ثم اذكره في التقرير").replace(
        "_grok_report.txt", "_grok_report_2.txt")
    assert "clips_new" in rules and "إعادة واحدة" in rules and "_report_2" in rules
    job = {"status": "pending", "film": "babilyun", "tool": "Grok GenerateVideo", "count": len(items),
           "note": "الأمر الثاني: اللقطات التي فعلها جسدي وحدها. لا تنفّذ grok_job.json القديم.", "rules": rules, "items": items}
    with open(os.path.join(media, "grok_job_2.json"), "w", encoding="utf-8") as f:
        json.dump(job, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("✅ %d مقطعًا، %d ثانية (كان المتبقي من الأمر الأول 40 مقطعًا)" % (len(items), sum(i["seconds"] for i in items)))


if __name__ == "__main__":
    main(sys.argv[1])
