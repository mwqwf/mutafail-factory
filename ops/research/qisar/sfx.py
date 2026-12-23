# -*- coding: utf-8 -*-
"""ورقة مؤثرات الريلز: لكل صورة محيطها وحدثها. تكتب sfx.json. الملفات من assets/sfx/sounds.json غير الممنوعة وحدها."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIB = json.loads((HERE.parents[2] / "assets/sfx/sounds.json").read_text(encoding="utf-8"))["files"]
BED, HIT = -21, -11           # ديسيبل نسبةً إلى الصوت


def f(sound, k=0):
    return [n for n, v in LIB.items() if v.get("sound") == sound and "ban" not in v][k]


def bed(sound, db=BED, k=0):
    return dict(file=f(sound, k), loop=True, db=db)


def hit(sound, at=0.0, db=HIT, dur=1.6, k=0):
    return dict(file=f(sound, k), at=at, db=db, dur=dur)


NIGHT, WIND, BIRDS = bed("ليل_صراصير"), bed("ريح_صحراء"), bed("عصافير_فجر", -24)
CUES = {
 "r01a": [NIGHT, bed("نار_موقدة", -20), hit("حفيف_ثوب")], "r01b": [NIGHT, hit("خطو_رمل", 0.1, -15, 1.2)],
 "r01c": [BIRDS, hit("خطو_رمل", 0.1, -13, 3)], "r01d": [NIGHT, bed("نار_موقدة", -23)],
 "r02a": [BIRDS, hit("حفيف_ثوب")], "r02b": [BIRDS, hit("حفيف_ثوب", 0.1, -15, 1, 1)], "r02c": [BIRDS], "r02d": [BIRDS, hit("خوض_ماء", 0.2, -20, 1)],
 "r03a": [WIND, hit("رعد_بعيد", 0.1, -9, 3)], "r03b": [bed("مطر", -14), hit("رعد_قريب", 0.1, -9, 2.5)], "r03c": [bed("جريان_نهر", -16), hit("حفر_تراب", 0.3, -12, 1.5)],
 "r03d": [BIRDS, bed("ريح_خفيفة", -24)], "r03e": [BIRDS, bed("جريان_نهر", -22)],
 "r04a": [BIRDS], "r04b": [bed("ريح_خفيفة", -24), hit("ارتطام_حجر", 0.15, -12, 1)], "r04c": [NIGHT], "r04d": [bed("موج", -17)],
 "r05a": [WIND, hit("خطو_حصى", 0.1, -11, 2.5)], "r05b": [BIRDS], "r05c": [bed("ريح_خفيفة", -23)], "r05d": [BIRDS, hit("ارتطام_خشب", 0.2, -13, 1)],
 "r06a": [BIRDS, hit("حفيف_سريع", 0.1, -12, 1)], "r06b": [BIRDS, hit("خطو_حصى", 0.1, -13, 2)], "r06c": [BIRDS, hit("خطو_رمل", 0.3, -16, 2)], "r06d": [BIRDS, hit("ارتطام_حجر", 0.3, -13, 1)],
 "r07a": [bed("موج", -13), hit("حفيف_ثوب", 0, -12, 1)], "r07b": [bed("موج", -17), WIND], "r07c": [bed("موج", -17, 1), hit("خطو_رمل", 0.1, -14, 1.5)],
 "r07d": [bed("نار_موقدة", -22), hit("ارتطام_خشب", 0.1, -10, 1, 1)], "r07e": [bed("موج", -18)],
 "r08a": [NIGHT, hit("حفيف_ثوب", 0, -13, 1)], "r08b": [BIRDS], "r08c": [bed("ريح_خفيفة", -21)], "r08d": [BIRDS, hit("خطو_رمل", 0.1, -14, 2.5)],
 "r09a": [bed("نار_موقدة", -22), hit("حفيف_ثوب", 0.1, -11, 1.2, 2)], "r09b": [NIGHT], "r09c": [BIRDS],
 "r10a": [NIGHT, hit("حفيف_ثوب", 0, -10, 1.2, 1)], "r10b": [NIGHT], "r10c": [NIGHT, hit("نباح_بعيد", 0.5, -24, 2)], "r10d": [hit("خوض_ماء", 0, -10, 4), NIGHT],
}

if __name__ == "__main__":
    want = {i for r in json.loads((HERE / "reels.json").read_text(encoding="utf-8")) for i in r["imgs"]}
    assert want == set(CUES), want ^ set(CUES)
    (HERE / "sfx.json").write_text(json.dumps(CUES, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(CUES), "صورة")
