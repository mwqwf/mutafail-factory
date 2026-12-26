# -*- coding: utf-8 -*-
"""يقطّع ملفات voice-sample.yml (<slug>-voice-<نسخة>.mp3 وdurations.txt) كتلاً، ويقصّ ما كرّره المولّد.

الاستعمال: python3 tools/voice_split.py SPEC.json DIR OUT      # OUT/audio/<كتلة>.wav وOUT/blocks.json
SPEC: {"slug", "voice": "<ملف ops/voice>", "cuts": {"كتلة": [بداية, نهاية]}}؛ القص بالثواني داخل الكتلة.
وحقل "drawn" الاختياري: كتل ممدودة عمداً (نداء بعيد)، تُعفى من حد السرعة وحدها.
درس 2026-12-23: النموذج 3.8 أعاد قراءة الكتل القصيرة مرتين وأكثر في 18 كتلة من 41 (كتلة خمس كلمات صارت 44 ثانية)، فسرعة
دون 5 أحرف في الثانية علامة تكرار، وتُرفض الكتلة هنا إن بقيت كذلك بعد القص.
"""
import json
import re
import subprocess as sp
import sys
from pathlib import Path

PAD = 0.6                    # سكتة voice-sample.yml بعد كل كتلة
MIN_RATE = 4.0               # أحرف في الثانية، بالسكتات
ROOT = Path(__file__).resolve().parents[1]


def letters(t):
    return len(re.sub(r"[\W\u064b-\u065f\u0670\u0640]", "", t))


def main(spec, src, out):
    spec, src, out = json.loads(Path(spec).read_text(encoding="utf-8")), Path(src), Path(out)
    variants = json.loads((ROOT / spec["voice"]).read_text(encoding="utf-8"))["variants"]
    texts = {b["id"]: b["text"] for v in variants.values() for b in v}
    (out / "audio").mkdir(parents=True, exist_ok=True)
    pos, blocks, slow = {}, [], []
    whole = {}                                  # فكّ كل نسخة مرة واحدة: القفز داخل mp3 يفكّه من أوله لكل كتلة
    for line in (src / "durations.txt").read_text(encoding="utf-8").splitlines():
        m = re.match(r"(\S+)/(\S+): ([\d.]+)", line)
        if not m:
            continue
        var, bid, dur = m[1], m[2], float(m[3])
        s, e = spec.get("cuts", {}).get(bid, [0, dur])
        at = pos.get(var, 0.0)
        pos[var] = at + dur + PAD
        if var not in whole:
            whole[var] = out / f"{var}.wav"
            sp.run(["ffmpeg", "-v", "error", "-y", "-i", str(src / f"{spec['slug']}-voice-{var}.mp3"), str(whole[var])], check=True)
        sp.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{at + s:.3f}", "-t", f"{e - s:.3f}", "-i", str(whole[var]),
                "-ar", "24000", "-ac", "1", str(out / "audio" / f"{bid}.wav")], check=True)
        if bid not in spec.get("drawn", []) and letters(texts[bid]) / (e - s) < MIN_RATE:
            slow.append(f"{bid} ({letters(texts[bid]) / (e - s):.1f} حرف/ث)")
        blocks.append(dict(id=bid, text=texts[bid], voice="Charon"))
    for w in whole.values():
        w.unlink()
    (out / "blocks.json").write_text(json.dumps(blocks, ensure_ascii=False), encoding="utf-8")
    print(len(blocks), "كتلة")
    if slow:
        raise SystemExit("⛔ كتل يبدو أن المولّد كرّرها أو تلكأ فيها: " + "، ".join(slow))


if __name__ == "__main__":
    main(*sys.argv[1:4])
