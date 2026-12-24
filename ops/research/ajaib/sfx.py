# -*- coding: utf-8 -*-
"""ورقة مؤثرات ريلز ajaib: لكل صورة محيطها وحدثها، بدوال ops/research/qisar/sfx.py. تكتب sfx.json."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("qisar_sfx", HERE.parent / "qisar" / "sfx.py")
q = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(q)
bed, hit, NIGHT, BIRDS = q.bed, q.hit, q.NIGHT, q.BIRDS


def lion(k, at, db, dur):
    """زمجرة من لحظة سماعها: أول الملفين صمت."""
    return dict(hit("زمجرة_أسد", at, db, dur, k), skip=[0.95, 0.45, 0.4, 0][k])


CUES = {
 "a01a": [bed("موج", -13), hit("سباحة", 0.1, -10, 4), hit("رعد_بعيد", 0, -12, 3)],
 "a01b": [bed("موج", -18), bed("نار_موقدة", -22), hit("همهمة_جموع", 0.2, -20, 5)],
 "a01c": [bed("موج", -19), hit("جلد_سرج", 0.3, -9, 2), hit("خوض_ماء", 5, -12, 2.5)],
 "a01d": [bed("غمر_تحت_الماء", -11), hit("حبل_مشدود", 1, -14, 2)],
 "a01e": [bed("موج", -20), hit("رفرفة_طائر", 0.1, -8, 2.5)],
 "a01f": [bed("موج", -18), hit("خوض_ماء", 0.1, -10, 4)],
 "a01g": [bed("ريح_خفيفة", -18), bed("موج", -22)],
 "a01h": [bed("موج", -13), BIRDS],
 "a01i": [bed("موج", -15), hit("دوي", 0, -11, 2.5)],
 "a01j": [BIRDS, bed("موج", -24)],
 "a02a": [bed("نار_موقدة", -20), hit("دوي", 0, -13, 2.5), hit("حفيف_ثوب", 0.4, -12, 1)],
 "a02b": [bed("نار_موقدة", -21), hit("سلاسل", 0.2, -17, 2)],
 "a02c": [NIGHT, hit("ريح_خفيفة", 0, -18, 4)],
 "a02d": [NIGHT, bed("نار_موقدة", -21), hit("نباح_بعيد", 0.6, -20, 2)],
 "a02e": [NIGHT, hit("بوابة_حصن", 0.05, -8, 2.5), hit("سقوط_جسد", 0.9, -13, 1)],
 "a02f": [bed("ريح_خفيفة", -17), hit("خطو_حجر", 0.1, -10, 5)],
 "a02g": [bed("خبب", -12), bed("نار_موقدة", -20), hit("صهيل", 0.6, -15, 2)],
 "a02h": [bed("نار_موقدة", -23), hit("نبض", 0.2, -10, 4)],
 "a02i": [NIGHT, hit("بوابة_حصن", 0.05, -9, 3, 1)],
 "a02k": [BIRDS, hit("همهمة_جموع", 0, -19, 5), hit("خطو_حصى", 0.4, -16, 3)],
 "a03a": [bed("موج", -17), lion(0, 0.1, -5, 2.5)],
 "a03b": [bed("موج", -15), hit("حبل_مشدود", 0.3, -14, 2)],
 "a03c": [bed("موج", -10, 1), hit("رعد_قريب", 0.1, -10, 3), hit("ارتطام_خشب", 0.7, -11, 1)],
 "a03d": [bed("موج", -18), NIGHT, lion(1, 2, -13, 2)],
 "a03e": [bed("ريح_صحراء", -20), lion(1, 0.2, -8, 2.8), hit("نبض", 0, -14, 3.4)],
 "a03f": [bed("ريح_خفيفة", -18), hit("نبض", 0, -15, 5)],
 "a03g": [bed("ريح_خفيفة", -20)],
 "a03h": [BIRDS, hit("خطو_رمل", 0.1, -11, 3)],
 "a03i": [BIRDS, bed("ريح_خفيفة", -22)],
 "a03j": [bed("ريح_خفيفة", -21), lion(2, 0.8, -9, 2.3)],
 "a03k": [BIRDS, bed("ريح_خفيفة", -23)],
}

if __name__ == "__main__":
    want = {i for r in json.loads((HERE / "reels.json").read_text(encoding="utf-8")) for i in r["imgs"]}
    assert want == set(CUES), want ^ set(CUES)
    (HERE / "sfx.json").write_text(json.dumps(CUES, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(CUES), "صورة")
