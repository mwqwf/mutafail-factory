# -*- coding: utf-8 -*-
"""ورقة مؤثرات الدفعة الرابعة: لكل صورة محيطها وحدثها، بدوال الدفعة الثالثة. تكتب sfx.json."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("ajaib3_sfx", HERE.parent / "ajaib3" / "sfx.py")
q = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(q)
bed, hit, BIRDS, NIGHT = q.bed, q.hit, q.BIRDS, q.NIGHT

# بداية الصوت المقيسة (عتبة ‎-30 تحت الذروة) في الملفات الجديدة على السلسلة
ONSET = dict(q.ONSET)
CUES = {
 # النداء يتردد وحده: لا ضربة فوقه، بل ريح وادٍ وحصى يتساقط بعده
 "d01a": [bed("ريح_خفيفة", -21), hit("حصى_متساقط", 1.5, -15, 2)],
 "d01b": [bed("ريح_صحراء", -20), hit("نخير_خيل", 0.1, -13, 1.5), hit("نبض", 0.2, -13, 3)],
 "d01c": [BIRDS, hit("هبة_ودوي", 0, -13, 3)],
 "d01d": [bed("ريح_صحراء", -13), hit("صيحة_جارح", 0.5, -15, 2)],
 "d01e": [hit("مسير_جماعة", 0, -10, 4), hit("هدير_أرض", 0, -10, 4)],
 "d01f": [hit("عدو_خيل", 0, -6, 3), hit("هدير_أرض", 0, -9, 3, 1), hit("صهيل", 0.4, -11, 1.5)],
 "d01g": [hit("ضربة_ترس", 0.05, -7, 1.2), hit("وقع_سهم", 0.5, -9, 1), hit("وقع_سهم", 1.0, -10, 1, 1), hit("صياح_رجال", 0, -14, 3)],
 "d01h": [bed("ريح_خفيفة", -24), hit("همهمة_جموع", 0, -24, 3)],
 "d01i": [hit("حفيف_ثوب", 0, -10, 1.2), hit("ارتطام_خشب", 0.5, -10, 1)],
 "d01j": [bed("ريح_قوية", -15), hit("حفيف_سريع", 0.05, -11, 1.2)],
 "d01k": [hit("همهمة_جموع", 0, -13, 3, 1), hit("حفيف_ثوب", 0.2, -15, 1.2, 1)],
 "d01l": [hit("عدو_خيل", 0, -8, 3, 1), bed("ريح_صحراء", -21)],
 "d01m": [hit("عدو_خيل", 0, -8, 2.5), hit("قعقعة_دروع", 0.1, -11, 2), hit("خطو_حصى", 0, -11, 2.5)],
 "d01n": [hit("ضربة_ترس", 0, -7, 1.2, 1), hit("دوي", 0.05, -9, 2.5)],
 "d01o": [hit("خيل_عابرة", 0, -8, 3), hit("دوي", 0, -8, 2.5, 1), bed("ريح_صحراء", -20)],
 "d01p": [NIGHT, bed("نار_موقدة", -24)],
 "d01q": [bed("ريح_خفيفة", -17), hit("صيحة_جارح", 0.8, -16, 2, 1), hit("نخير_خيل", 0.2, -17, 1.5)],
 "d02a": [hit("انهيار_صخر", 0, -7, 2.5), hit("دوي", 0, -7, 2.5), hit("صهيل", 0.3, -10, 1.8)],
 "d02b": [hit("رغاء_إبل", 0, -10, 3), hit("خطو_رمل", 0, -14, 4)],
 "d02c": [hit("عدو_خيل", 0, -6, 4), bed("ريح_صحراء", -21)],
 "d02d": [bed("نار_موقدة", -17), hit("خيل_عابرة", 0, -9, 3, 1), hit("نباح_بعيد", 0.4, -19, 2)],
 "d02e": [bed("موج", -17), bed("ريح_خفيفة", -22)],
 "d02f": [NIGHT, hit("خطو_رمل", 0, -10, 3), hit("نخير_خيل", 1.0, -13, 1.5)],
 "d02g": [hit("سقوط_جسد", 0, -8, 1.5), hit("صهيل", 0.2, -11, 1.5, 1), hit("حصى_متساقط", 0.4, -14, 2)],
 "d02h": [hit("عدو_خيل", 0, -7, 4, 2), hit("ريح_قوية", 0, -15, 4)],
 "d02i": [hit("ارتطام_عميق", 0, -6, 1.5), hit("انهيار_صخر", 0.1, -8, 2.5), hit("هدير_أرض", 0, -9, 3)],
 "d02j": [hit("هبة_ودوي", 0, -8, 3), hit("ريح_قوية", 0, -13, 4)],
 "d02k": [bed("ريح_صحراء", -20), hit("جلد_سرج", 0.3, -11, 1.5), hit("نبض", 0, -14, 3)],
 "d02l": [hit("صهيل", 0, -10, 1.8, 2), hit("خيل_عابرة", 0.5, -12, 3, 2), bed("ريح_صحراء", -20)],
 "d02m": [bed("موج", -20), bed("ريح_خفيفة", -19), hit("نخير_خيل", 0.3, -15, 1.5)],
 "d02n": [BIRDS, hit("خطو_رمل", 0, -13, 4)],
}


def onset(name):
    """أول لحظة يعلو فيها الملف إلى ‎-18 دون ذروته، كي تقع الضربة على ثانيتها المكتوبة."""
    import subprocess
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(HERE.parents[2] / "assets/sfx" / name), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = np.abs(np.frombuffer(raw, np.int16).astype(np.float32))
    e = np.convolve(x, np.ones(160) / 160, "same")
    return max(0.0, round(float(np.argmax(e > e.max() * 0.125)) / 8000 - 0.03, 2))


def main():
    want = {i for r in json.loads((HERE / "reels.json").read_text(encoding="utf-8")) for i in r["imgs"]}
    assert want == set(CUES), want ^ set(CUES)
    for c in (c for cues in CUES.values() for c in cues if not c.get("loop")):
        stem = Path(c["file"]).stem
        if stem not in ONSET:
            ONSET[stem] = onset(c["file"])
        c.setdefault("skip", ONSET[stem])
    (HERE / "sfx.json").write_text(json.dumps(CUES, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(CUES), "صورة", {k: v for k, v in ONSET.items() if k not in q.ONSET and v})


if __name__ == "__main__":
    main()
