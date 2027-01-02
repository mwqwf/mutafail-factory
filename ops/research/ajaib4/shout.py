# -*- coding: utf-8 -*-
"""يصنع نداء «يا سارية الجبل» بصدى وادٍ من تسجيل واحد: ثلاث مسافات لثلاثة مواضع.

الاستعمال: python3 ops/research/ajaib4/shout.py RAW.wav AUDIO_DIR
الكلام يبدأ من أول لحظة (لا سكتة قبل الخطّاف)، والصدى ذيل بعده لا يزاحم الحروف.
"""
import subprocess as sp
import sys
from pathlib import Path

TRIM = "silenceremove=start_periods=1:start_threshold=-40dB"
# (المرشّح، طول الذيل بالثواني)
SHOTS = {
    "d01_1": ("highpass=f=110,aecho=0.9:0.7:260|520|860:0.34|0.2|0.1", 0.15),
    "d01_8": ("highpass=f=140,aecho=0.9:0.75:310|640|1050:0.42|0.26|0.14", 0.3),
    "d01_12": ("highpass=f=220,lowpass=f=3400,aecho=0.85:0.7:380|760|1240:0.5|0.34|0.2,volume=-2dB", 0.4),
}


def main(raw, out):
    for block, (chain, tail) in SHOTS.items():
        f = Path(out) / f"{block}.wav"
        sp.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                f"{TRIM},apad=pad_dur={tail},{chain},alimiter=limit=0.9:level=0", "-ar", "24000", "-ac", "1", str(f)], check=True)
        print(block, sp.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                            capture_output=True, text=True).stdout.strip())


if __name__ == "__main__":
    main(*sys.argv[1:3])
