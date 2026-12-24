# -*- coding: utf-8 -*-
"""ورقة مؤثرات الدفعة الثانية: لكل صورة محيطها وحدثها، بدوال ops/research/qisar/sfx.py. تكتب sfx.json."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("qisar_sfx", HERE.parent / "qisar" / "sfx.py")
q = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(q)
bed, hit, NIGHT, BIRDS = q.bed, q.hit, q.NIGHT, q.BIRDS


def cut(sound, k, skip, at, db, dur):
    """ضربة من ملف يبدأ صوته متأخراً: تُتخطى ثوانيه الصامتة المقيسة."""
    return dict(hit(sound, at, db, dur, k), skip=skip)


# بداية الصوت المقيسة في ملفات تبدأ بصمت، فتقع الضربة على ثانيتها المكتوبة لا بعدها
ONSET = {"boom_5": 0.75, "debris_1": 1.0, "fortgate_1": 2.1, "quill_1": 0.35, "chains_2": 1.1, "crowd_1": 0.8, "rumble_1": 0.35}
CUES = {
 "b01a": [bed("ريح_صحراء", -20), hit("زمجرة_ذئب", 0.05, -7, 2.2), hit("دوي", 0, -13, 2.5)],
 "b01b": [cut("ثغاء_غنم", 1, 1.2, 0, -9, 1.6), hit("خطو_حصى", 0.1, -9, 4), cut("زمجرة_ذئب", 2, 1.2, 1.2, -10, 1)],
 "b01c": [bed("ريح_صحراء", -20), hit("نبض", 0, -13, 5)],
 "b01d": [bed("ريح_صحراء", -20), hit("ارتطام_خشب", 0.4, -11, 1)],
 "b01e": [NIGHT, hit("نبض", 0.2, -15, 3)],
 "b01f": [BIRDS, bed("ريح_خفيفة", -20), hit("هبة_ودوي", 0, -14, 3)],
 "b01g": [BIRDS, hit("ثغاء_غنم", 0.1, -11, 4, 2)],
 "b01h": [hit("همهمة_جموع", 0, -20, 4)],
 "b01i": [bed("ريح_خفيفة", -18), hit("عواء_ذئب", 0.6, -14, 3)],
 "b02a": [bed("نار_موقدة", -14), hit("دوي", 0, -9, 2.5), hit("حصى_متساقط", 0.9, -10, 2.5)],
 "b02b": [NIGHT, bed("ريح_خفيفة", -18)],
 "b02c": [bed("ريح_خفيفة", -17), hit("نبض", 0, -11, 5), hit("حصى_متساقط", 1.2, -16, 2, 1)],
 "b02d": [hit("بوابة_حصن", 0.2, -7, 3), hit("دوي", 0.4, -11, 2.5, 1)],
 "b02e": [bed("ريح_خفيفة", -16), hit("خفق_راية", 0.3, -17, 3, 1)],
 "b02f": [NIGHT, hit("خطو_حصى", 0, -11, 2.5), hit("خفق_راية", 0.2, -17, 3, 1)],
 "b02g": [hit("كتابة_ريشة", 0.05, -9, 1.5), bed("نار_موقدة", -23)],
 "b02h": [hit("سلاسل", 0.1, -18, 1.5), bed("نار_موقدة", -23)],
 "b02k": [NIGHT, hit("دوي", 1.6, -11, 2.5)],
 "b02i": [bed("ريح_خفيفة", -17), hit("خطو_رمل", 0, -11, 4)],
 "b02j": [BIRDS, bed("ريح_خفيفة", -23)],
 "b03a": [cut("رحى", 0, 1.7, 0, -8, 3), hit("هدير_أرض", 0, -9, 3), hit("صياح_رجال", 0.2, -15, 3)],
 "b03b": [hit("كتابة_ريشة", 0.1, -8, 3), bed("موج", -22)],
 "b03c": [BIRDS, hit("خبب", 0.1, -17, 3), hit("ريح_خفيفة", 0, -17, 5)],
 "b03d": [bed("موج", -13), hit("سلاسل", 0.1, -9, 3)],
 "b03e": [bed("نار_موقدة", -20), hit("حبل_مشدود", 0, -10, 3), hit("صياح_رجال", 0.1, -16, 4), cut("رحى", 0, 3.9, 0.3, -13, 4)],
 "b03f": [hit("ارتطام_خشب", 0.1, -9, 1), hit("ارتطام_خشب", 1.6, -11, 1, 1), bed("نار_موقدة", -20)],
 "b03g": [hit("حفيف_سريع", 0.1, -11, 1.2), hit("حفيف_سريع", 1.5, -12, 1.2, 1), cut("حبل_مشدود", 0, 4.9, 0, -11, 4)],
 "b03h": [bed("موج", -17), BIRDS, hit("دوي", 1.8, -11, 2.5)],
 "b03i": [hit("بوابة_حصن", 0.05, -10, 3), hit("رفرفة_طائر", 1, -12, 2.5), BIRDS],
 "b03j": [bed("موج", -22), BIRDS],
}

for _c in (c for cues in CUES.values() for c in cues if not c.get("loop")):
    _c.setdefault("skip", ONSET.get(Path(_c["file"]).stem, 0))

if __name__ == "__main__":
    want = {i for r in json.loads((HERE / "reels.json").read_text(encoding="utf-8")) for i in r["imgs"]}
    assert want == set(CUES), want ^ set(CUES)
    (HERE / "sfx.json").write_text(json.dumps(CUES, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(CUES), "صورة")
