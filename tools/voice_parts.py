# -*- coding: utf-8 -*-
"""حفظ ما وُلّد من عيّنة الصوت واستعادته، فلا يضيع نصف العمل حين تنفد الحصة أو المهلة (voice-sample.yml).

    python3 tools/voice_parts.py save OUT.tar p_ta p_tb       # يجمع blocks.json والمقاطع الموجودة
    python3 tools/voice_parts.py restore OUT.tar p_ta p_tb    # يعيد مقاطع الكتل التي لم يتغير منها شيء

درس 2026-12-26: شوط لحظات١ ولّد 60 جملة ثم أُلغي بالمهلة، فذهبت كلها ومعها حصة اليوم.
"""
import json
import sys
import tarfile
from pathlib import Path

MIN_SIZE = 8000              # حد gen25.js نفسه للملف السليم


def save(tar, dirs):
    n = 0
    with tarfile.open(tar, "w") as t:
        for d in map(Path, dirs):
            if not (d / "blocks.json").exists():
                continue
            t.add(d / "blocks.json", f"{d.name}/blocks.json")
            for w in sorted((d / "audio").glob("*.wav")):
                if w.stat().st_size > MIN_SIZE:
                    t.add(w, f"{d.name}/audio/{w.name}")
                    n += 1
    return n


def restore(tar, dirs):
    n = 0
    with tarfile.open(tar) as t:
        names = set(t.getnames())
        for d in map(Path, dirs):
            if f"{d.name}/blocks.json" not in names:
                continue
            old = {b["id"]: b for b in json.load(t.extractfile(f"{d.name}/blocks.json"))}
            for b in json.loads((d / "blocks.json").read_text(encoding="utf-8")):
                src, dst = f"{d.name}/audio/{b['id']}.wav", d / "audio" / f"{b['id']}.wav"
                if src in names and old.get(b["id"]) == b and not dst.exists():
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(t.extractfile(src).read())
                    n += 1
    return n


if __name__ == "__main__":
    print({"save": save, "restore": restore}[sys.argv[1]](sys.argv[2], sys.argv[3:]), "مقطعاً")
