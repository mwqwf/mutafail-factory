# -*- coding: utf-8 -*-
"""فحص الإطلاق: كل ما أسقط شوطًا من قبل يُفحص دفعة واحدة في أول دقيقة، لا واحدًا بعد واحد (أمر المالك 2026-12-23).

من 21 شوطًا ساقطًا بين 18 و22 ديسمبر 2026 (الكهف وعمّورية وخيبر) كان السبب في أكثرها شيئًا معروفًا قبل البدء: ملف غائب، أو
إيصال قديم، أو توجيه صوت ناقص، أو ورقة مؤثرات، وكل شوط يكشف مانعًا واحدًا ثم يقف. هنا تُجمع كلها في قائمة واحدة.

    python tools/launch_check.py PROJECT audio|animate|payload [--rehearsal]

في الجلسة قبل الختم، وفي weekly-film.yml فور فك المصدر.
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

NEED = {"audio": ("blocks.json", "publish.json", "sfx_cues.json", "titles.json", "sections.json", "shots.json"),
        "animate": ("blocks.json", "publish.json", "sfx_cues.json", "titles.json", "sections.json", "shots.json", "shotlist.json",
                    "motion_classes.json", "thumbs.json", "rights.json"),
        "payload": ("publish.json",)}
MODULES = {"audio": ("numpy", "PIL"), "animate": ("numpy", "PIL", "cv2", "torch", "transformers"), "payload": ("numpy", "PIL")}
FREE_GB = {"audio": 3, "animate": 14, "payload": 10}


def rd(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def files(root: Path, stage: str) -> list[str]:
    out = []
    for n in NEED[stage]:
        p = root / n
        if not p.is_file():
            out.append("%s غائب" % n)
            continue
        try:
            rd(p)
        except ValueError as e:
            out.append("%s ليس صالحًا: %s" % (n, e))
    return out


def machine(stage: str) -> list[str]:
    out = ["مكتبة %s غير مثبّتة على الجهاز" % m for m in MODULES[stage] if importlib.util.find_spec(m) is None]
    out += ["أداة %s غائبة" % t for t in ("ffmpeg", "ffprobe") if not shutil.which(t)]
    free = shutil.disk_usage(".").free / 1e9
    if free < FREE_GB[stage]:
        out.append("المساحة الحرة %.0f غ.ب دون %d" % (free, FREE_GB[stage]))
    return out


def media(root: Path, rehearsal: bool) -> list[str]:
    """كل ملف تسمّيه الحلقة موجود: صور اللقطات، والبطاقات، ومصغّرة النشر بالاسم الذي تطلبه خطوة الحمولة، والصوت."""
    if not (root / "shots.json").is_file() or not (root / "blocks.json").is_file():
        return []                                            # قالته files
    out = []
    blocks = [b for b in rd(root / "blocks.json") if not b.get("reel_only")]
    no_wav = [b["id"] for b in blocks if not (root / "audio" / (b["id"] + ".wav")).is_file()]
    if no_wav:
        out.append("كتل بلا صوت (%d): %s" % (len(no_wav), " ".join(no_wav[:12])))
    known = {b["id"] for b in blocks}
    shots = rd(root / "shots.json")
    bad = sorted({x for s in shots for x in s.get("blocks") or [] if x not in known})
    if bad:
        out.append("لقطات تشير إلى كتل غير موجودة: " + " ".join(bad[:12]))
    if rehearsal:                                            # التجربة تملأ الوسائط الغائبة بنفسها
        return out
    img = lambda n: any((root / d / (Path(n).stem + e)).is_file() for d in ("images", "img", "cards", "map") for e in (".jpg", ".png"))
    miss = sorted({s["file"] for s in shots if s.get("file") and not img(s["file"])})
    if miss:
        out.append("صور لقطات غائبة (%d): %s" % (len(miss), " ".join(miss[:12])))
    p = rd(root / "publish.json") if (root / "publish.json").is_file() else {}
    names = [p.get("thumb_main"), "thumbs/" + (p.get("film") or {}).get("thumbnail", "") if (p.get("film") or {}).get("thumbnail") else None, "thumb-a.jpg"]
    if not any(n and (root / n).is_file() for n in names):
        out.append("لا مصغّرة بالاسم الذي تختمه الحمولة: " + "، ".join(n for n in names if n))
    return out


def tool(*a) -> list[str]:
    r = subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True, cwd=HERE.parent)
    if r.returncode == 0:
        return []
    lines = [x.strip() for x in (r.stdout + "\n" + r.stderr).splitlines() if x.strip().startswith(("⛔", "✗", "•"))]
    return lines[:15] or (r.stdout + r.stderr).strip().splitlines()[-3:] or ["خرج بـ%d" % r.returncode]


def run(root: Path, stage: str, rehearsal: bool = False) -> int:
    no_lib = ["--no-library"] if rehearsal else []           # التجربة لا ينقصها ملف مؤثر ما زال بحثه جارياً؛ المونتاج الحقيقي يمنعه
    root = root.resolve()
    steps = [("ملفات المرحلة", lambda: files(root, stage)), ("الجهاز والمساحة", lambda: machine(stage))]
    if stage == "audio":
        steps += [("توجيه الصوت لكل كتلة", lambda: tool(HERE / "apply_voices.py", "--check", root)),
                  ("بوابة ما قبل الإنتاج", lambda: tool(HERE / "preproduction_gate.py", "--require", root) and
                   tool(HERE / "preproduction_gate.py", root))]
    if stage == "animate":
        steps += [("الوسائط المسمّاة كلها موجودة", lambda: media(root, rehearsal)),
                  ("المؤثرات ومعاني ملفاتها", lambda: tool(HERE / "sfx_sounds.py", "check") + tool(HERE / "sfx_cues.py", "lint", root, "--fit", *no_lib))]
    with ThreadPoolExecutor(3) as ex:
        got = [(n, ex.submit(f)) for n, f in steps]
    bad = 0
    for n, f in got:
        try:
            e = f.result()
        except Exception as x:                               # noqa: BLE001 — عطل الفحص مانع معروف لا انهيار
            e = ["تعذّر الفحص: %s" % x]
        bad += bool(e)
        print(("⛔ " if e else "✅ ") + n)
        for x in e:
            print("    •", x)
    print("— موانع الإطلاق: %d من %d" % (bad, len(steps)))
    return 1 if bad else 0


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    reh = "--rehearsal" in a or os.environ.get("REHEARSAL") == "1"
    a = [x for x in a if x != "--rehearsal"]
    if len(a) != 2 or a[1] not in NEED:
        print(__doc__)
        return 2
    return run(Path(a[0]), a[1], reh)


if __name__ == "__main__":
    sys.exit(main())
