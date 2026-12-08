# -*- coding: utf-8 -*-
"""بوّابة المصادر: خارج الفيلم وداخل الوصف — للقناتين بلا استثناء.

أمر المالك 2026-10-03: «لا داعي لذكر المصادر في الفيلم… المصادر في الوصف». وأكّده 2026-12-02 بعد أن ظهرت
بطاقة «المصادر» آخر فيلم أبي جندل على قناة الحكايات.

١) sources_not_in_film: يفشل إن ظهر اسم كتاب أو «رواه فلان» أو «المصدر:» أو رابط أو درجة حديث في:
   كتل الفيلم والريلز (blocks.json وreels/*/blocks.json) · نصوص البطاقات (cards.json) · نصّ المصغّرات (thumbs.json)
   · حقول الشاشة في shotlist/shots (overlay/caption/text/card…) · أو خطّة تنصّ على «بطاقة مصادر/المصادر على الشاشة».
٢) sources_in_description: يشترط في publish.json (وصف الفيلم) قسمًا للمصادر فيه كتبٌ مسمّاة ودرجة الرواية،
   وأن يرد فيه كل مصدر مُدرج في جدول المصادر بـsources.md/meta.md (صفوف م1/S1…) إلا ما وُسم في publish.json
   تحت sources_omitted مع سببه.
٣) on_screen: يفحص قائمة on_screen_text المصرَّحة في تقرير التصدير.

الاستعمال: python tools/source_in_film_gate.py PROJECT
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import thrill_gate  # noqa: E402

HARAKAT = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u0640]")
EXTRA = re.compile(
    r"(المصدر\s*[:：]|المصادر\s*[:：]|المصادر\b|رواه|رواية\s+\S+\s+عن|أخرجه|"
    r"مسند\s+(الإمام\s+)?أحمد|مسند\s+أبي|سنن\s+(أبي\s+داود|الترمذي|النسائي|ابن\s+ماجه|البيهقي)|"
    r"صحيح\s+(البخاري|مسلم|ابن\s+حبان|ابن\s+خزيمة)|(في|من)\s+(ال)?بخاري|"
    r"تاريخ\s+(الطبري|دمشق|الإسلام)|سيرة\s+ابن|دلائل\s+النبوة|الكامل\s+في\s+التاريخ|البداية\s+والنهاية|"
    r"الاستيعاب|الإصابة|أسد\s+الغابة|فتح\s+الباري|شرح\s+\S+\s+على\s+(ال)?بخاري|الكواكب\s+الدراري|"
    r"الشاملة|hadithdb|https?://|www\.|إسناده\s+(حسن|صحيح|ضعيف)|درجة\s+(الحديث|الرواية|الخبر)|"
    r"حديث\s+(صحيح|حسن|ضعيف)|رقم\s+الحديث|\(?\d+\s*/\s*\d+\)?\s*[-—]\s*(صحيح|حسن|شاهد|ضعيف))"
)
SCREEN_KEYS = ("overlay", "caption", "text", "card", "title_card", "on_screen", "on_screen_text", "label", "subtitle", "lower_third")
PLAN_DOCS = ("script.md", "production_plan.md", "publish.json")   # وثائق الإنتاج الملزمة؛ مراجعات التحرير سرد لا خطّة
PLAN_POS = re.compile(r"(بطاقة\s+(ال)?مصادر|المصادر\s+على\s+الشاشة|مصادر\s+على\s+الشاشة|sources?\s+card|شاشة\s+(ال)?مصادر)")
NEG_BEFORE = re.compile(r"(\bلا\b|\bبلا\b|\bدون\b|ممنوع|يمنع|تمنع|\bمنع\b|بدل\s+|عوض\s+|\bحذف\w*|\bأزيل\w*|\bألغي\w*)\s*[«»\"“”(*\s]*(ال)?\w*\s*$")
NEG_AFTER = re.compile(r"^\W*(\w+\s+){0,3}(حذفت|حُذفت|أزيلت|أُزيلت|ألغيت|أُلغيت|حذفناها|ممنوعة|محذوفة)")
TABLE_ROW = re.compile(r"^\s*\|\s*([مS]\d+)\s*\|\s*([^|]+)\|")
SECTION = re.compile(r"(?m)^\s*[*#•\-]*\s*المصادر[^\n]*")


def plain(text):
    return HARAKAT.sub("", str(text or ""))


def find_source(text):
    t = plain(text)
    m = thrill_gate.CITATION.search(t) or EXTRA.search(t)
    return m.group(0) if m else None


def load(project, name):
    f = Path(project) / name
    if not f.is_file():
        return None
    return json.loads(f.read_text(encoding="utf-8"))


def screen_strings(obj, path=""):
    """نصوص الشاشة من هيكل JSON: قيم المفاتيح المعروفة فقط، حتى لا يُفحص image_prompt الداخلي."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in SCREEN_KEYS and isinstance(v, str):
                yield f"{path}/{k}", v
            elif k in SCREEN_KEYS and isinstance(v, list):
                for i, x in enumerate(v):
                    if isinstance(x, str):
                        yield f"{path}/{k}[{i}]", x
            elif isinstance(v, (dict, list)):
                yield from screen_strings(v, f"{path}/{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from screen_strings(v, f"{path}[{i}]")


def check_in_film(project):
    project = Path(project)
    errs = []

    def hit(where, text):
        m = find_source(text)
        if m:
            errs.append(f"مصدر داخل الفيلم «{m}» في {where}: المصادر والدرجة في الوصف وحده (أمر المالك 2026-10-03)")

    sets = [("blocks.json", load(project, "blocks.json") or [])]
    for f in sorted(project.glob("reels/*/blocks.json")):
        sets.append((str(f.relative_to(project)), json.loads(f.read_text(encoding="utf-8"))))
    for name, blocks in sets:
        for b in blocks:
            hit(f"{name}:{b.get('id')}", b.get("text"))
    for t in (load(project, "thumbs.json") or {}).get("thumbs", []):
        for line in t.get("text") or []:
            hit(f"thumbs.json:{t.get('file')}", line)
    for name in ("cards.json", "shotlist.json", "shots.json", "sections.json"):
        data = load(project, name)
        if data is not None:
            for where, s in screen_strings(data):
                hit(f"{name}{where}", s)
    for f in sorted(project.glob("reels/*/shots.json")) + sorted(project.glob("reels/*/shotlist.json")):
        for where, s in screen_strings(json.loads(f.read_text(encoding="utf-8"))):
            hit(f"{f.relative_to(project)}{where}", s)
    for name in PLAN_DOCS:
        f = project / name
        if not f.is_file():
            continue
        text = f.read_text(encoding="utf-8")
        for m in PLAN_POS.finditer(plain(text)):
            ctx = plain(text)
            before = ctx[max(0, m.start() - 30):m.start()]
            after = ctx[m.end():m.end() + 40]
            if not (NEG_BEFORE.search(before) or NEG_AFTER.search(after)):
                errs.append(f"خطّة تُبقي المصادر على الشاشة في {name} «{m.group(0)}»: ممنوع، المصادر في الوصف وحده")
                break
    return errs


def source_rows(project):
    rows = []
    for name in ("sources.md", "meta.md"):
        f = Path(project) / name
        if f.is_file():
            for line in f.read_text(encoding="utf-8").splitlines():
                m = TABLE_ROW.match(line)
                if m:
                    rows.append((m.group(1), m.group(2).strip()))
    return rows


def description_of(pub):
    film = pub.get("film") or {}
    return film.get("description") or pub.get("description") or ""


def core(name):
    t = re.sub(r"\([^)]*\)|\[[^\]]*\]|[«»\"]", " ", plain(name))
    t = re.sub(r"^\s*(كتاب|شرح)\s+", "", t.strip())
    words = [w for w in t.split() if w not in ("ط.", "ط")]
    return " ".join(words[:2])


def check_description(project, grade_terms):
    project = Path(project)
    pub = load(project, "publish.json")
    if pub is None:
        return ["لا publish.json: لا وصف يحمل المصادر"]
    desc = plain(description_of(pub))
    errs = []
    m = SECTION.search(desc)
    if not m:
        return ["وصف الفيلم بلا قسم «المصادر»: المصادر ودرجتها كاملة في الوصف إلزامية"]
    section = desc[m.start():]
    if not (thrill_gate.CITATION.search(section) or EXTRA.search(section.replace("المصادر", ""))):
        errs.append("قسم المصادر في الوصف لا يسمّي كتابًا ولا مرجعًا")
    if not any(term in section for term in grade_terms):
        errs.append("قسم المصادر في الوصف بلا درجة الرواية (صحيح/حسن/ضعيف/شاهد…)")
    omitted = pub.get("sources_omitted") or (pub.get("film") or {}).get("sources_omitted") or {}
    for rid, name in source_rows(project):
        key = core(name)
        if key and key not in desc and rid not in omitted:
            errs.append(f"المصدر {rid} «{key}» مُدرج في جدول المصادر ولا يرد في الوصف: أضفه بدرجته أو سجّل سبب الحذف في publish.json › sources_omitted")
    return errs


def check_on_screen(report):
    """على تقرير التصدير: on_screen_text قائمة النصوص المرئية فعلًا، وon_screen_review وصف طريقة المعاينة."""
    errs = []
    texts = report.get("on_screen_text")
    if not isinstance(texts, list) or not all(isinstance(x, str) for x in texts):
        return ["تقرير التصدير بلا on_screen_text (قائمة كل نص ظهر على الشاشة؛ فارغة إن لم يظهر نص)"]
    if not isinstance(report.get("on_screen_review"), str) or not report["on_screen_review"].strip():
        errs.append("تقرير التصدير بلا on_screen_review (كيف عوينت الشاشة: توقيتات الإطارات)")
    for t in texts:
        m = find_source(t)
        if m:
            errs.append(f"مصدر على الشاشة في النسخة المصدّرة «{m}»: المصادر في الوصف وحده")
    return errs


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print(__doc__)
        return 2
    cfg = json.loads((HERE.parent / "ops/channels/parity.json").read_text(encoding="utf-8"))
    errs = check_in_film(argv[0]) + check_description(argv[0], cfg["common"]["grade_terms"])
    for e in errs:
        print("✗", e)
    print("✅ المصادر في الوصف لا في الفيلم" if not errs else f"⛔ {len(errs)} مانع في المصادر")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
