"""يقسم أجزاء صوت الخندق (إصدارات khandaq-amr-p*-voice) إلى ملف لكل كتلة في proj/audio.

كل جزء مولَّد بأداة voice-sample.yml: كتلة ثم صمت 0.6 ث، ومدة كل كتلة في durations.txt.
الاستعمال: python3 split_voice.py <مجلد_فيه vp1 vp2 vp3a vp3b> <proj>
"""
import re
import subprocess
import sys
from pathlib import Path

PAD = 0.6
PARTS = ("vp1", "vp2", "vp3a", "vp3b")


def main(src, proj):
    out = Path(proj) / "audio"
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    for part in PARTS:
        d = Path(src) / part
        t = 0.0
        for line in (d / "durations.txt").read_text(encoding="utf-8").splitlines():
            m = re.match(r"\s*\w+/(d_\d+):\s*([\d.]+)", line)
            if not m:
                continue
            ident, dur = m.group(1), float(m.group(2))
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(d / "a.mp3"), "-af",
                            "atrim=start=%.6f:duration=%.6f,asetpts=PTS-STARTPTS" % (t, dur),
                            "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le", "-map_metadata", "-1",
                            "-fflags", "+bitexact", "-flags:a", "+bitexact", str(out / (ident + ".wav"))], check=True)
            t += dur + PAD
            n += 1
    print("كتل:", n)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
