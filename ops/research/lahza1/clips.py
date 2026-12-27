# -*- coding: utf-8 -*-
"""تجهيز مجلد العمل من مقاطع جروك بعد مراجعتها بالعين (2026-12-27).

    python3 ops/research/lahza1/clips.py <yarmouk-media/lahza1> <مجلد العمل>
"""
import shutil
import subprocess
import sys
from pathlib import Path

# مقاطع لا تُستعمل، وتُعرض صورتها بحركة عمق: في u04g يظهر رجال من العدم في الضوء والقصة عن الملائكة (⛔ مانع قاطع)
BANNED = {"u04g"}
# في u05i وقع وشاح ثانٍ أمام الأول: يُقص الإطار على الأول وحده، ويبدأ بعد السقوط
# وفي u02j على اليسار رجل يغطي ثوبه رأسه فيوهم امرأة: يُقص خارج الإطار
CROP = {"u02j": (0, "crop=trunc(iw*0.6/2)*2:trunc(ih*0.6/2)*2:iw*(0.345+0.015*t):ih*0.13"),
        "u05i": (2.1, "crop=trunc(iw*0.62/2)*2:trunc(ih*0.62/2)*2:iw*0.22:ih*0.01")}

src, work = Path(sys.argv[1]), Path(sys.argv[2])
for d in ("images", "clips"):
    (work / d).mkdir(parents=True, exist_ok=True)
for f in sorted((src / "raw").glob("*.jpg")):
    shutil.copy(f, work / "images" / (f.stem.removesuffix("_v2") + ".jpg"))
for f in sorted((src / "clips_src").glob("*.mp4")):
    out = work / "clips" / f.name
    out.unlink(missing_ok=True)
    if f.stem in CROP:
        t, vf = CROP[f.stem]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(f), "-vf", vf + ",scale=1080:1920:flags=lanczos,setsar=1",
                        "-an", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", str(out)], check=True)
    elif f.stem not in BANNED:
        shutil.copy(f, out)
print(len(list((work / "images").iterdir())), "صورة،", len(list((work / "clips").iterdir())), "مقطعاً")
