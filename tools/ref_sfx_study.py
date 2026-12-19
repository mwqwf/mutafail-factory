# -*- coding: utf-8 -*-
"""تصنيف أصوات مقطع مرجعي ثانيةً بثانية (PANNs/AudioSet) لدراسة المؤثرات وحدها.

الاستعمال: python tools/ref_sfx_study.py <صوت.wav> <مخرج.json>
لكل ثانية: أعلى خمسة أصناف، وعلامة الموسيقى، والجهارة. ثم ملخّص الأصناف غير الموسيقية الأكثر حضوراً.
"""
import json, sys
import numpy as np
import librosa
from panns_inference import SoundEventDetection, labels

MUSIC = {"Music", "Musical instrument", "Drum", "Bass drum", "Timpani", "Orchestra", "Piano", "Synthesizer",
         "Ambient music", "Soundtrack music", "Background music", "Theme music", "Choir", "Singing",
         "Percussion", "Drum kit", "Cymbal", "String section", "Violin, fiddle", "Brass instrument"}

def main(wav, out):
    y, sr = librosa.load(wav, sr=32000, mono=True)
    sed = SoundEventDetection(checkpoint_path=None, device="cpu")
    fw = sed.inference(y[None, :])[0]  # [frames, 527] بنحو 100 إطار في الثانية
    per = int(round(fw.shape[0] / (len(y) / sr)))
    rows, tally = [], {}
    for s in range(int(len(y) / sr)):
        seg = fw[s * per:(s + 1) * per]
        if not len(seg): break
        m = seg.max(0)
        top = np.argsort(-m)[:5]
        rms = float(np.sqrt(np.mean(y[s * sr:(s + 1) * sr] ** 2)) + 1e-9)
        ev = [(labels[i], round(float(m[i]), 2)) for i in top if m[i] >= 0.08]
        music = max(float(m[labels.index(k)]) for k in MUSIC if k in labels)
        rows.append({"t": s, "db": round(20 * np.log10(rms), 1), "music": round(music, 2), "top": ev})
        for lab, p in ev:
            if lab not in MUSIC and lab != "Speech":
                tally[lab] = tally.get(lab, 0) + 1
    summary = sorted(tally.items(), key=lambda kv: -kv[1])[:40]
    json.dump({"seconds": rows, "non_music_events": summary}, open(out, "w"), ensure_ascii=False, indent=1)
    for r in rows:
        print(r["t"], r["db"], "M=%.2f" % r["music"], "; ".join("%s %.2f" % e for e in r["top"]))
    print("— الأكثر حضوراً بلا موسيقى ولا كلام —")
    for k, v in summary:
        print(v, k)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
