# -*- coding: utf-8 -*-
"""حارس عقد الطابور — أمر المالك 2026-12-14: «الصور عندما تكتب أوصافها ضع لها شرطًا وحراس جودة لقبولها لكي عندما أقول
لكوديكس ابدأ الطابور سيلتزم بها… بالجودة المطلوبة والمشطرة للتلفزيون، ونفس الشيء مع العناوين»، و«المصغرات… كل واحدة يتوقع لها
نجاحًا فائقًا من دليل ما نجح لدينا، ولا تظهر ضمن انطباع قالب أو متكرر».

يفحص الحلقة **قبل** أن يُدفع الطابور، فلا يصل كوديكس أمرٌ بلا شرط قبول:
  Q1 كل صورة في الطابور (`queue_items.json`): أمرٌ يجتاز `image_prompts.lint`، ومقاس نهائي 16:9 لا يقل عن 3200×1800 (أصل مكبّر ×2 بـReal-ESRGAN)، وشرط قبول
     فيه ما يجب أن يظهر وما يُمنع، وبنود المراجعة اليدوية كلها، وثلاث محاولات حدًّا ثم تُغيَّر اللقطة، وحدّة لا تقل عن حد البوابة.
  Q2 كل لقطة في `shots.json` صورتها في الطابور أو في أداة المصنع (خريطة أو بطاقة)، ولا عنصر في الطابور بلا لقطة.
  Q3 ثلاث مصغرات بالضبط (`thumbs.json`): لكل واحدة فكرة، ودليل نجاح من وصفة القناة (بندان على الأقل)، وصورة مصدر في الطابور،
     وأمر ChatGPT فيه المقاس والنص حرفيًّا؛ نصها ≤ 4 كلمات و≤ 3 في السطر بلا تشكيل ولا شارة حلقة؛ والأفكار والنصوص مختلفة
     فيما بينها وعن كل مصغرات السجل (لا انطباع قالب).
  Q5 أمر كوديكس دفعة واحدة (أمر المالك 2026-12-20): كل بطاقة يطلبها المونتاج — ومنها عناوين الفصول من `sections.json` —
     لها بند في `queue_items.json` أو `asset_items.json` أو `cards.json`، فلا يُكتشف ناقص في المونتاج (عمّورية: عشرة عناوين).
  Q4 ثلاثة عناوين بالضبط (`titles.json`): مختلفة، ≤ 50 حرفًا، بلا علامة قالب ولا كلمة إطار ولا نفي، وبعيدة عن عناوين السجل
     وعن بعضها.

    python3 tools/queue_contract_guard.py <الحلقة>
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from film_distinct_guard import FRAME, REGISTRY, THUMB_SIM, TITLE_SIM, load_registry  # noqa: E402
from fingerprint_guard import NEGATIVE_TITLE  # noqa: E402
from image_prompts import REVIEW_KEYS, SHARP_MIN, lint  # noqa: E402
from yt_policy_guard import norm, sim  # noqa: E402

MIN_W, MIN_H = 3200, 1800          # المقاس النهائي: أصل أداة الصور مكبّرًا ×2 بـReal-ESRGAN (أمر المالك 2026-12-14 «التكبير الذكي»)
MAX_ATTEMPTS = 3
THUMBS_N = TITLES_N = 3
THUMB_WORDS, THUMB_LINE_WORDS = 4, 3
TITLE_MAX = 50
EVIDENCE_MIN = 2
TOOLS = {"battle_map": "battlemap.py", "comparison_card": "cards.py"}
TEMPLATE_MARKS = re.compile(r"…|\.\.\.|:|—|؟|\?|«|»")
BADGE = re.compile(r"(حلقة|الحلقة|الجزء|ج\s*[0-9٠-٩]|#\s*[0-9٠-٩]|[0-9٠-٩]+\s*/\s*[0-9٠-٩]+)")
HARAKAT = re.compile(r"[ً-ْٰ]")


class Blocked(SystemExit):
    def __init__(self, rule: str, why: str):
        super().__init__("⛔ حارس عقد الطابور [%s]: %s — لا يُدفع الطابور." % (rule, why))


def _load(proj: Path, name: str, default=None):
    p = proj / name
    if not p.exists():
        if default is not None:
            return default
        raise Blocked("Q0", "%s غائب" % name)
    return json.loads(p.read_text(encoding="utf-8"))


def _stem(f: str) -> str:
    return Path(str(f)).stem


def check_items(items: list[dict], shotlist: dict[str, dict]) -> None:
    if not items:
        raise Blocked("Q1", "الطابور فارغ")
    for it in items:
        name = it.get("file", "?")
        w, h = (list(it.get("size") or [0, 0]) + [0, 0])[:2]
        if w < MIN_W or h < MIN_H or abs(w / max(h, 1) - 16 / 9) > 0.01:
            raise Blocked("Q1", "%s: المقاس %sx%s؛ المطلوب 16:9 لا يقل عن %dx%d" % (name, w, h, MIN_W, MIN_H))
        shot = shotlist.get(_stem(name), {})
        errs = lint(str(it.get("prompt") or ""), visible_subject=shot.get("permitted_visible_subject", ""))
        if errs:
            raise Blocked("Q1", "%s: الأمر لا يجتاز فحص الأوامر: %s" % (name, errs[0]))
        acc = it.get("accept") or {}
        if not str(acc.get("must_show") or "").strip():
            raise Blocked("Q1", "%s: بلا «ما يجب أن يظهر» في شرط القبول" % name)
        if not acc.get("must_not"):
            raise Blocked("Q1", "%s: بلا «ما يُمنع» في شرط القبول" % name)
        missing = [k for k in REVIEW_KEYS if k not in (acc.get("review") or [])]
        if missing:
            raise Blocked("Q1", "%s: بنود مراجعة ناقصة: %s" % (name, "، ".join(missing)))
        if int(acc.get("max_attempts") or 0) != MAX_ATTEMPTS:
            raise Blocked("Q1", "%s: حد المحاولات يجب أن يكون %d ثم تُغيَّر اللقطة" % (name, MAX_ATTEMPTS))
        if float(acc.get("min_sharpness") or 0) < SHARP_MIN:
            raise Blocked("Q1", "%s: حد الحدة أقل من حد بوابة الصور (%.0f)" % (name, SHARP_MIN))


def check_coverage(items: list[dict], shots: list[dict], routed: dict) -> None:
    queued = {_stem(it["file"]) for it in items}
    for k, r in routed.items():
        if TOOLS.get(r.get("kind")) != r.get("tool", "").split("/")[-1]:
            raise Blocked("Q2", "%s: الخريطة والبطاقة تُرسمان بأداة المصنع (%s) لا بمولّد" % (k, TOOLS.get(r.get("kind"), "؟")))
    used = set()
    for s in shots:
        f = _stem(s.get("file") or s.get("id"))
        used.add(f)
        if f not in queued and f not in routed:
            raise Blocked("Q2", "اللقطة %s صورتها %s ليست في الطابور ولا في أداة المصنع" % (s.get("id"), f))
    orphan = sorted(queued - used)
    if orphan:
        raise Blocked("Q2", "في الطابور صور بلا لقطة: %s" % "، ".join(orphan[:5]))


def _thumb_words(lines: list[str]) -> list[list[str]]:
    return [str(x).split() for x in lines]


def check_thumbs(thumbs: list[dict], queued: set[str], films: list[dict]) -> None:
    if len(thumbs) != THUMBS_N:
        raise Blocked("Q3", "المصغرات %d؛ المطلوب %d بالضبط" % (len(thumbs), THUMBS_N))
    past = [str(t) for f in films for t in (f.get("thumbnails") or []) if t]
    for t in thumbs:
        tid = t.get("id", "?")
        lines = t.get("text") or []
        words = _thumb_words(lines)
        if not lines or sum(map(len, words)) > THUMB_WORDS or any(len(w) > THUMB_LINE_WORDS for w in words):
            raise Blocked("Q3", "مصغرة %s: النص ≤ %d كلمات و≤ %d في السطر" % (tid, THUMB_WORDS, THUMB_LINE_WORDS))
        joined = " ".join(lines)
        if HARAKAT.search(joined):
            raise Blocked("Q3", "مصغرة %s: نص مشكول؛ المصغرة بلا تشكيل" % tid)
        if BADGE.search(joined) or BADGE.search(str(t.get("concept") or "")):
            raise Blocked("Q3", "مصغرة %s: شارة حلقة أو جزء؛ المصغرات ذات الشارة أضعف في أرقام القناة" % tid)
        if len(str(t.get("concept") or "").split()) < 8:
            raise Blocked("Q3", "مصغرة %s: الفكرة قصيرة لا تصف المشهد" % tid)
        if len(t.get("evidence") or []) < EVIDENCE_MIN:
            raise Blocked("Q3", "مصغرة %s: أقل من %d أدلة نجاح من وصفة القناة" % (tid, EVIDENCE_MIN))
        if _stem(t.get("source_asset") or "") not in queued:
            raise Blocked("Q3", "مصغرة %s: صورة المصدر ليست في الطابور" % tid)
        prompt = str(t.get("chatgpt_prompt") or "")
        if "1920x1080" not in prompt.replace("×", "x") or "16:9" not in prompt:
            raise Blocked("Q3", "مصغرة %s: أمر ChatGPT بلا المقاس 1920x1080 و16:9" % tid)
        if any(norm(x) not in norm(prompt) for x in lines):
            raise Blocked("Q3", "مصغرة %s: أمر ChatGPT لا يحمل النص حرفيًّا" % tid)
        for old in past:
            if sim(t["concept"], old) >= THUMB_SIM:
                raise Blocked("Q3", "مصغرة %s تشبه مصغرة سابقة (%.2f): «%s»" % (tid, sim(t["concept"], old), old[:50]))
    for i, a in enumerate(thumbs):
        for b in thumbs[i + 1:]:
            if sim(a["concept"], b["concept"]) >= THUMB_SIM:
                raise Blocked("Q3", "المصغرتان %s و%s متشابهتان؛ ثلاث أفكار لا قالب واحد" % (a["id"], b["id"]))
            if norm(" ".join(a["text"])) == norm(" ".join(b["text"])):
                raise Blocked("Q3", "المصغرتان %s و%s بنص واحد" % (a["id"], b["id"]))


def check_titles(pairs: list[dict], films: list[dict]) -> None:
    titles = [str(p.get("title") or "") for p in pairs]
    if len(titles) != TITLES_N:
        raise Blocked("Q4", "العناوين %d؛ المطلوب %d بالضبط" % (len(titles), TITLES_N))
    past = [str(t) for f in films for t in [f.get("title")] + list(f.get("titles") or []) if t]
    for t in titles:
        if len(t) > TITLE_MAX:
            raise Blocked("Q4", "«%s» أطول من %d حرفًا" % (t, TITLE_MAX))
        if TEMPLATE_MARKS.search(t):
            raise Blocked("Q4", "«%s» فيه علامة قالب" % t)
        frame = [w for w in norm(t).split() if w in FRAME]
        if frame:
            raise Blocked("Q4", "«%s» فيه كلمة إطار: %s" % (t, frame[0]))
        neg = [w for w in NEGATIVE_TITLE if norm(w) in norm(t)]
        if neg:
            raise Blocked("Q4", "«%s» فيه نفي: %s" % (t, neg[0]))
        for old in past:
            if sim(t, old) >= TITLE_SIM:
                raise Blocked("Q4", "«%s» يشبه عنوانًا سابقًا «%s»" % (t, old))
    for i, a in enumerate(titles):
        for b in titles[i + 1:]:
            if norm(a) == norm(b) or sim(a, b) >= TITLE_SIM:
                raise Blocked("Q4", "العنوانان متشابهان: «%s» و«%s»" % (a, b))


def needed_cards(proj: Path) -> dict[str, str]:
    """البطاقات التي سيطلبها kinetic في المونتاج: لقطات غير الخرائط (الخرائط يرسمها محرّكها) وعنوان أول لقطة في كل فصل."""
    import cards
    texts = {b["id"]: b["text"] for b in _load(proj, "blocks.json", [])}
    secs = _load(proj, "sections.json", [])
    first = {x["id"]: x["title"] for x in secs[1:]}
    need = {}
    for s in _load(proj, "shots.json", []):
        ch = first.pop(s["blocks"][0]) if s.get("blocks") and s["blocks"][0] in first else None
        if s.get("map"):
            continue
        for c in cards.shot_cards(s, texts, ch):
            need["cards/%s.png" % c["key"]] = c.get("text") or ""
    return need


def check_cards(proj: Path, items: list[dict]) -> None:
    have = {i.get("file") for i in items}
    have |= {i.get("file") for i in _load(proj, "asset_items.json", [])}
    have |= {c.get("file") for c in (_load(proj, "cards.json", {}) or {}).values()}
    gone = sorted(f for f in needed_cards(proj) if f not in have)
    if gone:
        raise Blocked("Q5", "بطاقات يطلبها المونتاج بلا أمر لكوديكس (tools/cards.py): " + " · ".join(gone[:12]))


def check_project(proj, registry: Path = REGISTRY) -> None:
    proj = Path(proj)
    items = _load(proj, "queue_items.json")
    shotlist = {s["id"]: s for s in _load(proj, "shotlist.json")}
    shots = _load(proj, "shots.json")
    routed = _load(proj, "routed_assets.json", {})
    films = load_registry(registry)
    check_items(items, shotlist)
    check_coverage(items, shots, routed)
    check_thumbs(_load(proj, "thumbs.json").get("thumbs") or [], {_stem(i["file"]) for i in items}, films)
    check_titles(_load(proj, "titles.json").get("pairs") or [], films)
    check_cards(proj, items)


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    if not a:
        print(__doc__)
        return 2
    try:
        check_project(a[0])
    except Blocked as e:
        print(e.code)
        return 1
    print("✅ حارس عقد الطابور: كل صورة بشرط قبول، والمصغرات الثلاث والعناوين الثلاثة مختلفة ومسندة بدليل")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
