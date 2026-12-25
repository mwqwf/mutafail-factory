# -*- coding: utf-8 -*-
"""حارس أصالة الريل — بعد تعليق الربح في 2026-12-11 («محتوى معاد الاستخدام/متكرر»).

سبب التعليق المرجّح: ريلزات نُشرت حلقاتٍ متسلسلة بقالب واحد (نعيم سبع حلقات، وكعب ست)، بالافتتاح
والختام نفسيهما وعناوين «X: Y؟» نفسها، وكل حلقة تنتهي بسؤال أو بإحالة إلى التالية، ومشهد واحد مقسّم
على سبعة ريلزات. يمنع الحارس ذلك قبل الإنتاج:
  ١. الوفاء: كل ريل قصة تامّة بجوابها. لا `complete: false` ولا `end_q`، ولا سطر أخير ينتهي بسؤال أو نقاط،
     ولا إحالة إلى حلقة أو سلسلة أو جزء تالٍ أو «الجواب في الفيلم»، ولا حقل `previous` يبني الريل على سابقه.
  ٢. سقف الحدث: لكل ريل حقل `event` يسمّي حدثه، وريل واحد لكل حدث في القناة.
  ٣. التشابه: يقارن كل ريل بإخوته في الحلقة وبريلزات القناة نفسها في المستودع وفي سجل البصمات
     `ops/reels/fingerprints.json` (كلمات مطبّعة مجزّأة، لا نص مقروء): الأسطر المكرّرة، والسطر الأول،
     والسطر الأخير، والعنوان، وبادئة العنوان قبل «:» أو «…».
العتبات ومعايرتها في `tools/data/reel_originality_rules.json`. والإعلان التشويقي (`teaser`) معفى من الوفاء وحده.

الاستعمال: python tools/reel_originality_guard.py PROJECT          # الفحص (من preproduction_gate)
           python tools/reel_originality_guard.py record PROJECT   # يضيف ريلزات الحلقة إلى سجل البصمات بعد النشر
"""
from __future__ import annotations

import difflib
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
RULES = HERE / "data" / "reel_originality_rules.json"
LEDGER = REPO / "ops" / "reels" / "fingerprints.json"
RESEARCH = REPO / "ops" / "research"
HARAKAT = re.compile(r"[ؐ-ًؚ-ٰٟۖ-ۭـ]")
SERIES = re.compile(
    r"(الحلقه\s*(الاولي|الثانيه|الثالثه|الرابعه|الخامسه|السادسه|السابعه|الثامنه|التاسعه|العاشره|التاليه|القادمه|"
    r"المقبله|السابقه|الماضيه|الاخيره)|حلقه\s*(تاليه|قادمه|جديده)|من\s+\S+\s+حلقات|حلقات\s+السلسله|"
    r"في\s+السلسله|السلسله\s+(القادمه|التاليه)|(?<!من\s)\bيتبع\b|الجزء\s*(الثاني|التالي|القادم|المقبل)|الجواب\s+في\s+الف[يل]لم|"
    r"تابع(وا)?\s+(الفيديو|الفيلم|الفلم|القصه|الحلقه)|ترقبوا|انتظروا)"
)
OPEN_END = ("؟", "?", "…", "...")


def light(t: str) -> str:
    t = HARAKAT.sub("", t or "")
    t = re.sub("[أإآٱ]", "ا", t).replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    return re.sub(r"\s+", " ", t).strip()


def tokens(t: str) -> list[str]:
    out = []
    for w in re.sub(r"[^ء-ي\s]", " ", light(t)).split():
        if len(w) > 3 and w[0] in "وف":
            w = w[1:]
        if len(w) > 4 and w.startswith("ال"):
            w = w[2:]
        out.append(hashlib.blake2s(w.encode("utf-8"), digest_size=4).hexdigest())
    return out


def ratio(a: list, b: list) -> float:
    if not a or not b:
        return 0.0
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def prefix(title: str) -> list[str]:
    m = re.split(r"[:：…]|\.\.\.", title or "", maxsplit=1)
    return tokens(m[0]) if len(m) > 1 else []


def rules() -> dict:
    return {k: v["value"] for k, v in json.loads(RULES.read_text(encoding="utf-8")).items() if isinstance(v, dict)}


def _load(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def channel_of(root: Path) -> str | None:
    for name in ("publish.json", "production_review.json"):
        d = _load(root / name)
        if isinstance(d, dict) and d.get("channel"):
            return str(d["channel"])
    return None


def collect(root: Path) -> list[dict]:
    """ريلزات الحلقة من reels.json وpublish.json › reels، بنصوص كتلها مرتّبة."""
    root = Path(root)
    merged: dict[str, dict] = {}
    pub = _load(root / "publish.json")
    for r in (pub.get("reels") if isinstance(pub, dict) else None) or []:
        if isinstance(r, dict):
            merged.setdefault(str(r.get("id")), {}).update(r)
    for r in _load(root / "reels.json") or []:
        if isinstance(r, dict):
            merged.setdefault(str(r.get("id")), {}).update(r)
    blocks = {b.get("id"): b.get("text", "") for b in (_load(root / "blocks.json") or []) if isinstance(b, dict)}
    out = []
    for rid, r in merged.items():
        sub = root / "reels" / rid / "blocks.json"
        if sub.exists():
            lines = [b.get("text", "") for b in (_load(sub) or []) if isinstance(b, dict)]
        else:
            lines = [blocks[i] for i in r.get("blocks") or [] if i in blocks]
        out.append(dict(r, id=rid, lines=[x for x in lines if light(x)]))
    return out


def fingerprint(r: dict, key: str, channel: str | None) -> dict:
    return {"key": key, "channel": channel, "teaser": bool(r.get("teaser")),
            "event": tokens(str(r.get("event") or "")), "title": tokens(str(r.get("title") or "")),
            "prefix": prefix(str(r.get("title") or "")), "lines": [tokens(x) for x in r.get("lines", [])]}


def project_key(root: Path) -> str:
    root = Path(root).resolve()
    try:
        return root.relative_to(RESEARCH.resolve()).as_posix()
    except ValueError:                               # حمولة الرفع مفضوضة في proj: اسمها في publish.json، وإلا قورن الريل بنفسه
        return (_load(root / "publish.json") or {}).get("slug") or root.name


def corpus(root: Path, channel: str | None) -> list[dict]:
    """ريلزات القناة نفسها: مشاريع المستودع الأخرى وسجل البصمات."""
    own = project_key(root)
    out: list[dict] = []
    seen = set()
    if RESEARCH.is_dir():
        dirs = {p.parent for n in ("reels.json", "publish.json") for p in RESEARCH.rglob(n)}
        for d in sorted(dirs):
            key = project_key(d)
            if d.resolve() == Path(root).resolve() or key == own:
                continue
            ch = channel_of(d)
            for r in collect(d):
                fp = fingerprint(r, key + "/" + r["id"], ch)
                if fp["lines"] or fp["title"]:
                    out.append(fp)
                    seen.add(fp["key"])
    for fp in (_load(LEDGER) or {}).get("reels", []):
        if fp.get("key") in seen or str(fp.get("key", "")).rsplit("/", 1)[0] == own:
            continue
        out.append(fp)
    return [fp for fp in out if channel is None or fp.get("channel") in (None, channel)]


def line_frac(a: list, b: list, th: float) -> float:
    if not a or not b:
        return 0.0
    fa = sum(1 for x in a if max(ratio(x, y) for y in b) >= th) / len(a)
    fb = sum(1 for y in b if max(ratio(x, y) for x in a) >= th) / len(b)
    return (fa + fb) / 2


def compare(a: dict, b: dict, R: dict) -> list[str]:
    why = []
    if a["lines"] and b["lines"]:
        lf = line_frac(a["lines"], b["lines"], R["line_match"])
        if lf >= R["template_lines"]:
            why.append(f"أسطر مكرّرة {lf:.2f} (الحد {R['template_lines']})")
        o = ratio(a["lines"][0], b["lines"][0])
        if o >= R["opening"]:
            why.append(f"افتتاح متشابه {o:.2f} (الحد {R['opening']})")
        c = ratio(a["lines"][-1], b["lines"][-1])
        if c >= R["closing"]:
            why.append(f"ختام متشابه {c:.2f} (الحد {R['closing']})")
    t = ratio(a["title"], b["title"])
    if t >= R["title"]:
        why.append(f"عنوان متشابه {t:.2f} (الحد {R['title']})")
    return why


def payoff(r: dict, pub: dict) -> list[str]:
    errs = []
    if r.get("complete") is False or str(r.get("end_q") or "").strip():
        errs.append("ريل بلا خاتمة: `complete: false` أو `end_q` سؤال معلّق. اجعل الريل يفي بجوابه")
    if r.get("lines"):
        last = light(r["lines"][-1]).rstrip(" .،!»\"'")
        if last.endswith(OPEN_END):
            errs.append("السطر الأخير ينتهي بسؤال أو نقاط؛ الريل يختم بنتيجته")
    texts = [*r.get("lines", []), str(r.get("title") or ""), str(r.get("hook") or ""), str(r.get("description") or "")]
    hits = sorted({m.group(0) for t in texts for m in SERIES.finditer(light(t))})
    if hits:
        errs.append("إحالة إلى حلقة أو سلسلة أو جزء تالٍ أو إلى الفيلم بدل الجواب: " + "، ".join(hits[:5]))
    if r.get("from_film") or r.get("cut_into") is not None:
        errs.append("ريل افتتاحية مقطوع من الفيلم (`from_film`) ينتهي بإحالة إلى الفيلم؛ اصنعه ريلاً تامّاً بقصّته")
    if r.get("previous") or (isinstance(pub, dict) and pub.get("previous")):
        errs.append("حقل `previous` يجعل الريل تتمة لريل سابق؛ كل ريل يُفهم وحده")
    return errs


def check(root: Path) -> list[str]:
    root = Path(root).resolve()
    R = rules()
    pub = _load(root / "publish.json") or {}
    channel = channel_of(root)
    key = project_key(root)
    reels = [r for r in collect(root)]
    if not reels:
        return []
    errs: list[str] = []
    fps = []
    for r in reels:
        name = f"ريل {r['id']}"
        if not r.get("teaser"):
            errs += [f"{name}: {e}" for e in payoff(r, pub)]
            if not str(r.get("event") or "").strip():
                errs.append(f"{name}: سمِّ حدثه في حقل `event` (ريل واحد لكل حدث في القناة)")
        fps.append((name, fingerprint(r, key + "/" + r["id"], channel)))
    others = corpus(root, channel)
    for i, (name, a) in enumerate(fps):
        for name_b, b in fps[i + 1:]:
            why = compare(a, b, R)
            if why:
                errs.append(f"{name} و{name_b} بقالب واحد: " + "؛ ".join(why))
            if a["event"] and b["event"] and ratio(a["event"], b["event"]) >= 0.8 and not (a["teaser"] or b["teaser"]):
                errs.append(f"{name} و{name_b} من الحدث نفسه؛ ريل واحد لكل حدث")
        for b in others:
            why = compare(a, b, R)
            if why:
                errs.append(f"{name} يشبه ريلًا سابقًا في القناة ({b['key']}): " + "؛ ".join(why))
            if (a["event"] and b.get("event") and ratio(a["event"], b["event"]) >= 0.8
                    and not (a["teaser"] or b.get("teaser"))):
                errs.append(f"{name}: حدثه سبق في ريل ({b['key']}); ريل واحد لكل حدث في القناة")
        if a["prefix"]:
            same = [n for n, b in fps if b is not a and b["prefix"] == a["prefix"]]
            same += [b["key"] for b in others if b.get("prefix") == a["prefix"]]
            if len(same) > R["title_prefix_max_others"]:
                errs.append(f"{name}: بادئة العنوان قبل «:» أو «…» مكرّرة في {len(same)} ريلزات أخرى؛ هذا قالب سلسلة")
    return errs


def record(root: Path) -> int:
    root = Path(root).resolve()
    led = _load(LEDGER) or {"note": "", "reels": []}
    key = project_key(root)
    ch = channel_of(root)
    new = [fingerprint(r, key + "/" + r["id"], ch) for r in collect(root)]
    keys = {fp["key"] for fp in new}
    led["reels"] = [fp for fp in led.get("reels", []) if fp.get("key") not in keys] + new
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(json.dumps(led, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"سُجّلت {len(new)} ريلزات من {key} في {LEDGER.name}")
    return 0


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) == 2 and argv[0] == "record":
        return record(Path(argv[1]))
    if len(argv) != 1:
        print(__doc__)
        return 2
    errs = check(Path(argv[0]))
    for e in errs:
        print("✗", e)
    print("✅ أصالة الريلزات: كل ريل قصة تامة مستقلة" if not errs else
          "⛔ حارس أصالة الريل: أعد كتابة الريل قصةً تامّة بحدث مختلف وصياغة مختلفة")
    return 0 if not errs else 1


if __name__ == "__main__":
    sys.exit(main())
