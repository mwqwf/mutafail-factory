#!/usr/bin/env python3
"""🧾 طابور كوديكس — أمرٌ ثابتٌ واحد بدل أوامر تُلصق لكل فيلم (أمر المالك 2026-10-01).

⛔ مجمّد 2026-11-22 — أمر المالك: توليد الصور يتم حصراً بجروك. أمر «write» (دفع الطابور) لا يعمل
إلا إذا UNFREEZE_CODEX=1 بعد أمر مالك صريح. الملف محفوظ ولم يُحذف. «status» و«shard» يبقيان للقراءة.

**لماذا؟** كانت كلّ حلقة تُنتج 3–6 أوامر طويلة يلصقها المالك بيده في كوديكس. والمالك يريد ألّا
يتدخّل إلا باختيار الموضوع. فصارت الجلسة تكتب **ملفّ مهمّة** في مستودع الصور الدائم
`mwqwf/yarmouk-media` (‏`<المجلد>/codex_job.json`)، وكوديكس يُعطى أمراً ثابتاً لا يتغيّر:

    نفّذ الطابور                ← مهمّةٌ واحدة تولّد كلّ الناقص
    نفّذ الطابور، الجزء 2 من 3  ← ثلاث مهامّ متوازية، كلٌّ يملك ثلث items الثابت ويولّد ناقصه

وبروتوكولُه مكتوبٌ في `AGENTS.md` بجذر مستودع الصور، فيقرؤه كوديكس وحده. وإن أتاح كوديكس
جدولةَ مهمّةٍ متكرّرة فهذا الأمر نفسُه يُجدوَل مرّةً واحدة، ولا يعود المالك إليه.

    python3 tools/codex_queue.py write  <مستودع_الصور> <المجلد> <prompts.json> [--rules ملف] [--size 3344x1882]
    python3 tools/codex_queue.py film   <مستودع_الصور> <المجلد> <مجلد_الحلقة> [--rules ملف] [--items-only]   # أمر الفيلم كله دفعة واحدة
    python3 tools/codex_queue.py status <مستودع_الصور> <المجلد>     # خروج 0 = اكتمل · 3 = ناقص (غائب أو تالف أو بمقاسٍ آخر)
    python3 tools/codex_queue.py shard  <مستودع_الصور> <المجلد> <k> <n>   # ما يخصّ الجزء k من n (للفحص)

`prompts.json` إمّا قاموس `{"F001": "وصف…"}` (يُحفظ `images/F001.jpg`) أو قائمة
`[{"file": "thumbs/x-A.png", "prompt": "…", "size": [1280, 720]}]`.

الفحص الكامل يحتاج Pillow: `python -m pip install Pillow`.
النجاح يعني سلامة البنية وفكّ الصورة بالمقاس المطلوب؛ الاعتماد البصري يبقى على الجلسة.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import warnings
from pathlib import Path, PurePosixPath

JOB = "codex_job.json"


def split_upscale(item: dict) -> dict:
    """أمر المالك 2026-12-19 «افصل التكبير عن توليد الصور»: صورة الفيلم المكبّرة (≥3200 عرضاً) يسلّمها كوديكس
    بمقاس أداته الأصلي (نصف المقاس) إلى raw/<الاسم>، والمصنع يكبّرها ×2 بـtools/upscale_esrgan.py إلى file."""
    w, h = (list(item.get("size") or [0, 0]) + [0, 0])[:2]
    pp = PurePosixPath(item["file"])
    if "deliver" not in item and pp.parts[:1] == ("images",) and w >= 3200:
        item["deliver"] = str(PurePosixPath("raw", pp.name))
        item["native"] = [w // 2, h // 2]
    return item


def load_items(prompts: Path, size: list[int]) -> list[dict]:
    data = json.loads(prompts.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        return [split_upscale({"file": f"images/{k}.jpg", "prompt": v, "size": size}) for k, v in sorted(data.items())]
    items = []
    for it in data:
        if not it.get("file") or not it.get("prompt"):
            sys.exit(f"⛔ عنصرٌ بلا file أو prompt: {it}")
        item = {"file": it["file"], "prompt": it["prompt"], "size": it.get("size", size)}
        if it.get("accept"):
            item["accept"] = it["accept"]   # شرط القبول يصل كوديكس مع الأمر (أمر المالك 2026-12-14)
        split_upscale(item)
        items.append(item)
    for it in items:   # المسارُ داخل مجلّد الفيلم وحده (تدقيق كوديكس MF-10)
        pp = PurePosixPath(it["file"])
        if pp.is_absolute() or ".." in pp.parts or "\\" in it["file"]:
            sys.exit(f"⛔ مسارٌ خارج مجلّد الفيلم: {it['file']}")
    return items


def dims(path: Path) -> tuple[int, int] | None:
    """أبعاد JPG/PNG بعد التحقّق من بنية الملف وفكّ كل بكسلاته، لا من الترويسة وحدها."""
    try:
        from PIL import Image, ImageFile
    except ImportError:
        sys.exit("⛔ فحص الصور الكامل يحتاج Pillow؛ ثبّتها بالأمر: python -m pip install Pillow")

    # لا نرث تساهل برنامج آخر مع الصور المبتورة عند استيراد هذه الأداة.
    allow_truncated = ImageFile.LOAD_TRUNCATED_IMAGES
    ImageFile.LOAD_TRUNCATED_IMAGES = False
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(path) as image:
                if image.format not in {"JPEG", "PNG"}:
                    return None
                image.verify()
            # verify يفحص البنية؛ إعادة الفتح ثم load تفحص بيانات الصورة نفسها.
            with Image.open(path) as image:
                image.load()
                return image.size
    except (OSError, ValueError, SyntaxError,
            Image.DecompressionBombError, Image.DecompressionBombWarning):
        return None
    finally:
        ImageFile.LOAD_TRUNCATED_IMAGES = allow_truncated


def done(base: Path, it: dict) -> bool:
    """منجزٌ = صورةٌ تُفتح وتُفكّ كاملةً بالمقاس المطلوب، لا مجرّد ترويسة سليمة.
    ⛔ هذا اكتمالٌ تقنيّ لا اعتمادٌ بصريّ: الفحص بالعين يبقى على الجلسة."""
    f = base / it["file"]
    d = dims(f)
    if d is not None and list(d) == list(it.get("size") or d):
        return True
    return awaiting_upscale(base, it)


def awaiting_upscale(base: Path, it: dict) -> bool:
    """سلّم كوديكس الأصل بمقاسه في raw/ وينتظر تكبير المصنع: منجزٌ من جهة كوديكس."""
    if not it.get("deliver"):
        return False
    d = dims(base / it["deliver"])
    return d is not None and list(d) == list(it.get("native") or d)


def missing(media: Path, folder: str, job: dict) -> list[dict]:
    base = media / folder
    return [it for it in job["items"] if not done(base, it)]


def shard(items: list[dict], k: int, n: int) -> list[dict]:
    """⛔ يُقسَّم ترتيبُ `items` الثابت في المهمّة، لا قائمةُ الناقص المتغيّرة (تدقيق كوديكس MF-09):
    جزءٌ بدأ بعد أن أنجز غيرُه صورةً كان يرى قائمةً أقصر فيأخذ نصيبَ غيره ويكرّره ويُسقط آخر."""
    if not (1 <= k <= n):
        sys.exit(f"⛔ الجزء {k} من {n} خارج المدى")
    return [it for i, it in enumerate(items) if i % n == k - 1]


def cmd_write(a) -> int:
    # ⛔ مجمّد 2026-11-22 — أمر المالك: توليد الصور حصراً بجروك. المسار محفوظ لا محذوف.
    if os.environ.get("UNFREEZE_CODEX") != "1":
        sys.exit("⛔ طابور صور كوديكس مجمّد (أمر المالك 2026-11-22). توليد الصور يتم حصراً بجروك. "
                 "لا يُلغى التجميد إلا برفع المتغيّر UNFREEZE_CODEX=1 بعد أمر مالك صريح. لم يُحذف شيء.")
    media, folder = Path(a.media), a.folder
    w, h = (int(x) for x in a.size.lower().split("x"))
    items = load_items(Path(a.prompts), [w, h])
    # أمر المالك 2026-12-14: كل صورة بشرط قبول، والحلقة تجتاز حارس عقد الطابور قبل الدفع
    bare = [it["file"] for it in items if not it.get("accept")]
    if bare:
        sys.exit(f"⛔ صور بلا شرط قبول (accept): {bare[:5]} — يُبنى queue_items.json ويجتاز tools/queue_contract_guard.py")
    if a.proj:
        from queue_contract_guard import Blocked, check_project
        try:
            check_project(a.proj)
        except Blocked as e:
            sys.exit(e.code)
        # أمر المالك 2026-12-19 (درس عمّورية: كوديكس وجد الطابور بلا إيصال): لا طابور قبل إيصال ما قبل الإنتاج المجتاز
        import preproduction_gate
        try:
            preproduction_gate.require(a.proj)
        except ValueError as e:
            sys.exit("⛔ " + str(e))
    # الحارس نفسه الذي يشغّله كوديكس على الطابور (guard.py) يُشغَّل هنا قبل الدفع، لا عند المنفّذ
    import contextlib
    import io
    import guard
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        bad = guard.check([(it["file"], "IMG: | | " + it["prompt"], it["file"].startswith(("thumbs/", "cards/"))) for it in items], "الطابور")
    if bad:
        sys.exit(buf.getvalue())
    files = [it["file"] for it in items]
    dup = {f for f in files if files.count(f) > 1}
    if dup:
        sys.exit(f"⛔ أسماء مكرّرة: {sorted(dup)}")
    job = {
        "folder": folder,
        "status": "pending",
        "created": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()),
        "rules": Path(a.rules).read_text(encoding="utf-8") if a.rules else "",
        "items": items,
    }
    out = media / folder / JOB
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(job, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"✅ {out}: {len(items)} صورة، الناقص منها {len(missing(media, folder, job))}")
    return 0


_NO_FACES = ["any woman or female figure", "any visible Muslim face", "crosses, stars or religious symbols", "blood or gore"]


def asset_accept(it: dict) -> dict:
    """شرط قبول للأصول غير الصور (خرائط وطبقاتها وبطاقات ومصغّرات): كان يُكتب باليد لكل فيلم فيُنسى."""
    f = it["file"]
    lettered = f.startswith(("cards/", "thumbs/"))
    kind = ("thumbnail" if f.startswith("thumbs/") else "text card" if lettered else
            "map arrow layer" if f.startswith("map/") else "map base" if f.startswith("images/M") else "background plate")
    return {"must_show": it["prompt"][:240],
            "must_not": _NO_FACES + ["diacritics or misspelled Arabic letters" if lettered else
                                     "any text, letters, numbers, logos or watermarks"],
            "review": ["no_crosses", "era", "artifacts", "arabic_text_exact" if lettered else "no_text"],
            "max_attempts": 3, "on_fail": "regenerate up to 3 times; never accept a weaker image", "kind": kind}


def film_items(proj: Path) -> list[dict]:
    """كل ما يرسمه كوديكس للفيلم في قائمة واحدة (أمر المالك 2026-12-20): الصور والأصول وبطاقات المونتاج وعناوين الفصول."""
    import cards
    man = cards.manifest(proj)
    (proj / "cards.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    read = lambda n: json.loads((proj / n).read_text(encoding="utf-8")) if (proj / n).exists() else []
    out, seen = [], set()
    for it in read("queue_items.json") + read("asset_items.json") + \
            [{k: c[k] for k in ("file", "prompt", "size")} for c in man.values()]:
        if it["file"] not in seen:
            seen.add(it["file"])
            out.append({**it, "accept": it.get("accept") or asset_accept(it)})
    return out


def cmd_film(a) -> int:
    """يجمع أمر الفيلم كاملاً في ملف واحد ثم يدفعه بكل حراس write."""
    import tempfile
    items = film_items(Path(a.proj))
    if a.items_only:
        print(f"✅ {len(items)} بنداً، وبطاقات المونتاج في cards.json")
        return 0
    with tempfile.NamedTemporaryFile("w", suffix=".json", encoding="utf-8", delete=False) as f:
        json.dump(items, f, ensure_ascii=False)
    try:
        return cmd_write(argparse.Namespace(media=a.media, folder=a.folder, prompts=f.name, rules=a.rules, size="3344x1882",
                                            proj=a.proj))
    finally:
        os.unlink(f.name)


def read_job(media: Path, folder: str) -> dict:
    p = media / folder / JOB
    if not p.exists():
        sys.exit(f"⛔ لا مهمّة في {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def cmd_status(a) -> int:
    job = read_job(Path(a.media), a.folder)
    miss = missing(Path(a.media), a.folder, job)
    total = len(job["items"])
    print(f"{a.folder}: {total - len(miss)}/{total} · الحالة في الملف: {job.get('status')}")
    base = Path(a.media) / a.folder
    wait = [it["deliver"] for it in job["items"] if awaiting_upscale(base, it) and dims(base / it["file"]) is None]
    if wait:
        print(f"  بانتظار تكبير المصنع ({len(wait)}): python3 tools/upscale_esrgan.py process {base}")
    for it in miss[:20]:
        f = base / it["file"]
        why = "غائب" if not f.exists() else f"تالف أو بمقاسٍ غير {it.get('size')}: {dims(f)}"
        print("  ناقص:", it["file"], "—", why)
    return 0 if not miss else 3


def cmd_shard(a) -> int:
    job = read_job(Path(a.media), a.folder)
    base = Path(a.media) / a.folder
    for it in shard(job["items"], a.k, a.n):
        if not done(base, it):
            print(it["file"])
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("write")
    w.add_argument("media"); w.add_argument("folder"); w.add_argument("prompts")
    w.add_argument("--rules"); w.add_argument("--size", default="3344x1882")
    w.add_argument("--proj", help="مجلد الحلقة: يُشغَّل عليه tools/queue_contract_guard.py قبل الدفع")
    f = sub.add_parser("film")
    f.add_argument("media"); f.add_argument("folder"); f.add_argument("proj")
    f.add_argument("--rules"); f.add_argument("--items-only", action="store_true", help="يكتب cards.json ويعدّ البنود قبل البوابة")
    s = sub.add_parser("status"); s.add_argument("media"); s.add_argument("folder")
    h = sub.add_parser("shard"); h.add_argument("media"); h.add_argument("folder")
    h.add_argument("k", type=int); h.add_argument("n", type=int)
    a = ap.parse_args()
    return {"write": cmd_write, "film": cmd_film, "status": cmd_status, "shard": cmd_shard}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())

