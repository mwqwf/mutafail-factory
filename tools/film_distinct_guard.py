# -*- coding: utf-8 -*-
"""حارس تمايز الفيلم — أمرا المالك 2026-12-14 و2026-12-17.

لا يبدأ إنتاج فيلم جديد في القناتين، ولا يُنشر، إن شابه فيلمًا في سجل أفلام
القناتين (`ops/state/film_registry.json`) في الصيغة أو الزاوية أو السؤال
المركزي أو البنية أو المدة أو قالب العنوان أو فكرة المصغّرة أو مطلع الوصف أو
الموضوع، أو كسر تناوب الصيغة والبطل والعصر والمسرح وفئة المصغّرة وشكل
الافتتاحية وموضعي النداء والجسر. يكفي شبه واضح في بند واحد، أو انطباع شبه
خفيف في ثلاثة بنود مع الفيلم نفسه، ليُمنع.

المبدأ (2026-12-17): نسبة التشويق تبقى كما هي والتشويق ملزم؛ نكسر القالب
الواحد والبناء الواحد دون إفقاد المشاهد. الصيغ الست وبنياتها ومددها وحصص
لقطاتها معرّفة في `tools/format_structures.py` ومرجعها
`.agents/skills/mutafail-factory/references/format-structures.md`.

قبل قرار المراجعة (2027-01-10) أُغلقت ثغرة D2: لا `سرد_أحداث` إطلاقًا ولو
سُجّل فيلم تحقيق، وكل فيلم بصيغة متمايزة من الست عدا السرد. والصيغة لا
تتكرر في ثلاثية متتالية (الفيلم الجديد وآخر فيلمين عامّين بالقناة)، ففيلم
التحقيق لا يعود إلا بعد فيلمين بصيغتين مختلفتين عنه وعن بعضهما.

المدخل الإلزامي في الحلقة: `film_plan.json` بالحقول:
  channel (history|hikayat) · format · topic · angle · central_question
  structure (≥5 مراحل برموز قاموس الصيغة، وحدها أو «رمز: وصف»)
  duration_min · title · thumbnail_concept · description_opening
  hero · era · theatre · thumbnail_class · opening_form
  cta_position_pct · bridge_position_pct · performance {tone, rhythm} · shot_mix

يُستدعى من preproduction_gate (قبل أي صوت أو صورة) ومن yt_policy_guard.plan
(قبل الرفع)، ويُسجَّل الفيلم بعد رفعه بـ record(). لا خيار ولا متغير بيئة يتجاوزه.

الاستعمال: python tools/film_distinct_guard.py PROJECT
"""
from __future__ import annotations

import datetime as dt
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import format_structures as fs  # noqa: E402
from yt_policy_guard import _content_words, _sentences, norm, owner_exception, sim  # noqa: E402

ROOT = HERE.parent
REGISTRY = ROOT / "ops" / "state" / "film_registry.json"
PLAN = "film_plan.json"

FORMATS = tuple(fs.FORMATS)
LEGACY_FORMATS = tuple(fs.LEGACY_FORMATS)
ALL_FORMATS = FORMATS + LEGACY_FORMATS
DECISION_AT = dt.date(2026, 12, 14)
INVESTIGATION_UNTIL = dt.date(2027, 1, 10)
FIELDS = ("channel", "format", "topic", "angle", "central_question", "structure", "duration_min",
          "title", "thumbnail_concept", "description_opening",
          "hero", "era", "theatre", "thumbnail_class", "opening_form",
          "cta_position_pct", "bridge_position_pct", "performance", "shot_mix")
MIN_BEATS = 5
KHALID = "خالد بن الوليد"

# عتبات المنع الصريح (بند واحد يكفي) — كما كانت، لم تُخفف
TOPIC_SIM = 0.55
ANGLE_SIM = 0.40
QUESTION_WORDS = 0.50
TITLE_SIM = 0.45
THUMB_SIM = 0.40
DESC_SIM = 0.45
BEAT_SIM = 0.50
STRUCT_RATIO = 0.50
DURATION_BAND = 0.10
# عتبات الانطباع الخفيف (ثلاثة بنود مع فيلم واحد تكفي)
SOFT = {"title": 0.25, "angle": 0.25, "thumb": 0.25, "desc": 0.30, "struct": 0.30}
SOFT_POINTS = 3
FRAME = {"قصه", "معركه", "لماذا", "كيف", "حين", "عندما", "سر", "لغز", "الذي", "التي", "اول", "اخر", "يوم", "ليله"}


class Blocked(SystemExit):
    def __init__(self, rule: str, why: str):
        super().__init__("⛔ حارس تمايز الفيلم [%s]: %s — لا إنتاج ولا نشر. لا استثناء لهذا الحارس." % (rule, why))


def load_registry(path: Path = REGISTRY) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))["films"] if path.exists() else []


def load_plan(proj) -> dict:
    p = Path(proj) / PLAN
    if not p.exists():
        raise Blocked("D1", "لا %s في الحلقة: الصيغة والزاوية والسؤال والبنية والمدة والعنوان والمصغّرة ومطلع الوصف والبطل والعصر والمسرح وفئتا المصغّرة والافتتاحية وموضعا النداء والجسر والأداء وحصص اللقطات شرط قبل الإنتاج" % PLAN)
    return json.loads(p.read_text(encoding="utf-8"))


def _skeleton(title: str) -> tuple:
    marks = re.findall(r"…|\.\.\.|:|—|؟|\?|«", title or "")
    words = tuple(w for w in norm(title).split() if w in FRAME)
    return tuple(m.replace("...", "…").replace("?", "؟") for m in marks) + words


def _words_jaccard(a: str, b: str) -> float:
    A, B = _content_words(a), _content_words(b)
    return len(A & B) / len(A | B) if A and B else 0.0


def _struct_ratio(a: list, b: list, required=frozenset()) -> float:
    """نسبة مراحل الأقصر التي تقابلها مرحلة شبيهة بالترتيب نفسه في الأطول.

    المقارنة برموز المراحل متى وُجدت في الطرفين؛ وما لا رمز له (بنية قديمة
    حرة) يُقارن نصيًا كما كان. مراحل الصيغة الإلزامية تُستبعد من المقارنة:
    اشتراكها تعريف الصيغة لا قالب مكرر، والمقارَن هو البناء الاختياري حولها.
    """
    if not a or not b:
        return 0.0
    codes_a, codes_b = fs.stage_codes(a), fs.stage_codes(b)
    if all(codes_a) and all(codes_b) and required:
        stripped_a = [c for c in codes_a if c not in required]
        stripped_b = [c for c in codes_b if c not in required]
        if stripped_a and stripped_b:
            a, b = stripped_a, stripped_b
    short, long_ = (a, b) if len(a) <= len(b) else (b, a)
    j = hits = 0
    for beat in short:
        code = fs.stage_code(beat)
        for k in range(j, len(long_)):
            other = fs.stage_code(long_[k])
            matched = (code == other) if (code and other) else \
                (sim(str(beat), str(long_[k])) >= BEAT_SIM if not (code or other) else False)
            if matched:
                hits, j = hits + 1, k + 1
                break
    return hits / len(short)


def _opening(t: str) -> str:
    return " ".join(_sentences(t)[:2])


def _titles(f: dict) -> list[str]:
    return [t for t in [f.get("title")] + list(f.get("titles") or []) if t]


def _is_public(f: dict) -> bool:
    """فيلم عام يُحسب في نوافذ التناوب؛ المحذوف والبذرة لا، وغياب الحالة = عام."""
    if f.get("status"):
        return f["status"] == "public"
    if f.get("seed"):
        return False
    return f.get("published", True) is not False


def _same_value(a, b) -> bool:
    return bool(a) and bool(b) and norm(str(a)) == norm(str(b))


def _is_khalid(hero) -> bool:
    return bool(hero) and norm(KHALID) in norm(str(hero))


def validate(plan: dict) -> None:
    missing = [k for k in FIELDS if plan.get(k) in (None, "", [], {})]
    if missing:
        raise Blocked("D1", "حقول ناقصة في %s: %s" % (PLAN, "، ".join(missing)))
    if plan["channel"] not in ("history", "hikayat"):
        raise Blocked("D1", "القناة history أو hikayat")
    if plan["format"] not in ALL_FORMATS:
        raise Blocked("D2", "صيغة غير معروفة؛ المعرّفة: " + "، ".join(FORMATS) +
                      " (والقديمة تاريخيًا: " + "، ".join(LEGACY_FORMATS) + ")")
    spec = fs.spec_for(plan["format"])
    if not isinstance(plan["structure"], list) or len(plan["structure"]) < MIN_BEATS:
        raise Blocked("D1", "البنية قائمة مراحل لا تقل عن %d" % MIN_BEATS)
    codes = fs.stage_codes(plan["structure"])
    free = [str(b) for b, c in zip(plan["structure"], codes) if c is None]
    if free:
        raise Blocked("D13", "مراحل بكلمات حرة لا رموز قاموس: %s — البنية رموز مراحل الصيغة وحدها أو «رمز: وصف»" % "؛ ".join(free[:3]))
    outside = [c for c in codes if c not in spec["stages"]]
    if outside:
        raise Blocked("D13", "مراحل خارج قاموس صيغة %s: %s" % (plan["format"], "، ".join(dict.fromkeys(outside))))
    lacking = [c for c in spec["required_stages"] if c not in codes]
    if lacking:
        raise Blocked("D13", "بنية %s تنقصها مراحل إلزامية: %s" % (plan["format"], "، ".join(lacking)))
    if not isinstance(plan["duration_min"], (int, float)) or isinstance(plan["duration_min"], bool) \
            or plan["duration_min"] <= 0:
        raise Blocked("D1", "duration_min رقم بالدقائق")
    lo, hi = spec["duration_min_range"]
    if not lo <= plan["duration_min"] <= hi:
        raise Blocked("D10", "مدة %s خارج نطاق صيغتها %s–%s دقيقة" % (plan["duration_min"], lo, hi))
    if plan["thumbnail_class"] not in fs.THUMBNAIL_CLASSES:
        raise Blocked("D15", "فئة مصغّرة غير معروفة؛ المسموح: " + "، ".join(fs.THUMBNAIL_CLASSES))
    if plan["thumbnail_class"] not in spec["thumbnail_classes"]:
        raise Blocked("D15", "فئة المصغّرة %s لا تناسب صيغة %s؛ مسموحها: %s"
                      % (plan["thumbnail_class"], plan["format"], "، ".join(spec["thumbnail_classes"])))
    if plan["opening_form"] not in fs.OPENING_FORMS:
        raise Blocked("D15", "شكل افتتاحية غير معروف؛ المسموح: " + "، ".join(fs.OPENING_FORMS))
    if plan["opening_form"] not in spec["opening_forms"]:
        raise Blocked("D15", "شكل الافتتاحية %s لا يناسب صيغة %s؛ مسموحه: %s"
                      % (plan["opening_form"], plan["format"], "، ".join(spec["opening_forms"])))
    for field, window, label in (("cta_position_pct", fs.CTA_WINDOW_PCT, "موضع النداء"),
                                 ("bridge_position_pct", fs.BRIDGE_WINDOW_PCT, "موضع الجسر")):
        v = plan[field]
        if not isinstance(v, (int, float)) or isinstance(v, bool):
            raise Blocked("D16", "%s نسبة مئوية من مدة الفيلم" % label)
        if not window[0] <= v <= window[1]:
            raise Blocked("D16", "%s %s٪ خارج نافذته %s–%s٪" % (label, v, window[0], window[1]))
    if plan["duration_min"] * plan["cta_position_pct"] / 100 <= fs.CTA_AFTER_MIN:
        raise Blocked("D16", "النداء قبل الدقيقة الرابعة: %s٪ من %s دقيقة"
                      % (plan["cta_position_pct"], plan["duration_min"]))
    perf = plan["performance"]
    if not isinstance(perf, dict) or not perf.get("tone") or not perf.get("rhythm"):
        raise Blocked("D1", "performance قاموس فيه tone (النبرة) وrhythm (الإيقاع)")
    mix = plan["shot_mix"]
    if not isinstance(mix, dict) or not mix:
        raise Blocked("D17", "shot_mix قاموس حصص لقطات مئوية")
    unknown = [k for k in mix if k not in fs.SHOT_CLASSES]
    if unknown:
        raise Blocked("D17", "فئات لقطات غير معروفة: %s؛ المسموح: %s"
                      % ("، ".join(unknown), "، ".join(fs.SHOT_CLASSES)))
    if any(not isinstance(v, (int, float)) or isinstance(v, bool) or v < 0 for v in mix.values()):
        raise Blocked("D17", "حصص اللقطات أرقام مئوية غير سالبة")
    total = sum(mix.values())
    if not 95 <= total <= 105:
        raise Blocked("D17", "مجموع حصص اللقطات %s٪ لا 100٪" % total)
    short = ["%s %s٪ دون حدها %s٪" % (k, mix.get(k, 0), v)
             for k, v in spec["shot_mix_min"].items() if mix.get(k, 0) < v]
    if short:
        raise Blocked("D17", "حصص لقطات صيغة %s ناقصة: %s" % (plan["format"], "؛ ".join(short)))


def _rotation(plan: dict, recent: list[dict], today: dt.date) -> None:
    """تناوب ضد آخر فيلمين عامّين بالقناة (recent الأحدث آخرًا)."""
    last2 = recent[-2:]
    # D3: لا صيغة تتكرر في ثلاثية متتالية (الجديد وآخر فيلمين)
    for f in last2:
        if f.get("format") == plan["format"]:
            raise Blocked("D3", "الصيغة %s ظهرت في آخر فيلمين بالقناة (%s): لا تتكرر في ثلاثية متتالية"
                          % (plan["format"], f.get("slug")))
    # D14: البطل والعصر والمسرح لا تتكرر في آخر فيلمين، وخالد واحد من آخر ثلاثة قبل المراجعة
    for field, label in (("hero", "البطل"), ("era", "العصر"), ("theatre", "المسرح")):
        if field == "era" and owner_exception(plan.get("slug"), "D14_era", plan["era"]):
            continue   # قرار مالك مسمّى ومؤرّخ في ops/locks.json
        for f in last2:
            if _same_value(plan[field], f.get(field)):
                raise Blocked("D14", "%s «%s» تكرر من آخر فيلمين بالقناة (%s)"
                              % (label, plan[field], f.get("slug")))
    if today < INVESTIGATION_UNTIL and _is_khalid(plan["hero"]) and \
            any(_is_khalid(f.get("hero")) for f in last2):
        raise Blocked("D14", "خالد بطلًا في أكثر من فيلم من آخر ثلاثة قبل المراجعة")
    # D15: فئة المصغّرة وشكل الافتتاحية لا يتكرران في آخر فيلمين
    for field, label in (("thumbnail_class", "فئة المصغّرة"), ("opening_form", "شكل الافتتاحية")):
        for f in last2:
            if _same_value(plan[field], f.get(field)):
                raise Blocked("D15", "%s «%s» تكررت من آخر فيلمين بالقناة (%s)"
                              % (label, plan[field], f.get("slug")))
    # D16: موضعا النداء والجسر يختلفان عن آخر فيلمين بمقدار ≥5 نقاط مئوية
    for field, label in (("cta_position_pct", "موضع النداء"), ("bridge_position_pct", "موضع الجسر")):
        for f in last2:
            other = f.get(field)
            if isinstance(other, (int, float)) and abs(plan[field] - other) < fs.POSITION_MIN_DIFF_PCT:
                raise Blocked("D16", "%s %s٪ قريب من موضعه في «%s» (%s٪): الفارق ≥%s نقاط مئوية"
                              % (label, plan[field], f.get("slug"), other, fs.POSITION_MIN_DIFF_PCT))
    # D10: المدة لا ضمن ±10٪ من آخر فيلمين
    for f in last2:
        dur = f.get("duration_min")
        if dur and abs(plan["duration_min"] - dur) <= DURATION_BAND * dur:
            raise Blocked("D10", "المدة ضمن ±10٪ من أحد آخر فيلمين بالقناة (%s: %s دقيقة)"
                          % (f.get("slug"), dur))


def check(plan: dict, films: list[dict], today: dt.date | None = None) -> None:
    today = today or dt.date.today()
    validate(plan)
    slug = plan.get("slug")
    same = [f for f in films if slug and f.get("slug") == slug]
    if same:
        # الحلقة نفسها بعد نشر فيلمها (لريلزاتها مثلًا): تمر فقط إن طابقت خطتها المسجلة حرفًا.
        if any(plan.get(k) != same[-1].get(k) for k in FIELDS):
            raise Blocked("D12", "المعرّف «%s» لفيلم منشور؛ الفيلم الجديد حلقة جديدة بمعرّف جديد" % slug)
        return
    # D2 مغلقة الثغرة: قبل قرار المراجعة لا سرد أحداث إطلاقًا، وكل فيلم بصيغة
    # متمايزة من الست عدا السرد، ولو سُجّل فيلم تحقيق بعد قرار 2026-12-14.
    if today < INVESTIGATION_UNTIL and plan["format"] not in fs.PRE_REVIEW_FORMATS:
        raise Blocked("D2", "قبل %s لا سرد_أحداث ولا صيغة قديمة إطلاقًا؛ كل فيلم بصيغة متمايزة من: %s"
                      % (INVESTIGATION_UNTIL, "، ".join(fs.PRE_REVIEW_FORMATS)))
    recent = [f for f in films if f.get("channel") == plan["channel"] and _is_public(f)]
    _rotation(plan, recent, today)
    angle = plan["angle"] + " " + plan["central_question"]
    for f in films:
        name = f.get("slug") or "?"
        if f.get("topic") and sim(plan["topic"], f["topic"]) >= TOPIC_SIM:
            raise Blocked("D4", "الموضوع يكرر «%s»" % name)
        f_angle = " ".join(str(f.get(k) or "") for k in ("angle", "central_question")).strip()
        a = sim(angle, f_angle) if f_angle else 0.0
        if a >= ANGLE_SIM or (f.get("central_question") and
                              _words_jaccard(plan["central_question"], f["central_question"]) >= QUESTION_WORDS):
            raise Blocked("D5", "الزاوية أو السؤال المركزي يشبه «%s» (%.2f)" % (name, a))
        s = _struct_ratio(plan["structure"], f.get("structure") or [],
                          frozenset(fs.spec_for(plan["format"])["required_stages"]))
        if s >= STRUCT_RATIO:
            raise Blocked("D6", "البنية تطابق «%s» في %d٪ من المراحل" % (name, round(s * 100)))
        t = max([sim(plan["title"], x) for x in _titles(f)] or [0.0])
        sk = _skeleton(plan["title"])
        if t >= TITLE_SIM or (len(sk) >= 2 and any(_skeleton(x) == sk for x in _titles(f))):
            raise Blocked("D7", "العنوان أو قالبه يشبه «%s» (%.2f)" % (name, t))
        th = max([sim(plan["thumbnail_concept"], str(x)) for x in (f.get("thumbnails") or [])] or [0.0])
        if th >= THUMB_SIM:
            raise Blocked("D8", "فكرة المصغّرة تشبه «%s» (%.2f)" % (name, th))
        d = sim(_opening(plan["description_opening"]), _opening(f["description_opening"])) if f.get("description_opening") else 0.0
        if d >= DESC_SIM:
            raise Blocked("D9", "مطلع الوصف يشبه «%s» (%.2f)" % (name, d))
        dur = f.get("duration_min")
        near = bool(dur) and abs(plan["duration_min"] - dur) <= DURATION_BAND * dur
        points = [k for k, v in (("format", 1.0 if f.get("format") == plan["format"] else 0.0),
                                 ("duration", 1.0 if near else 0.0)) if v] + \
                 [k for k, v in (("title", t), ("angle", a), ("thumb", th), ("desc", d), ("struct", s)) if v >= SOFT[k]]
        if len(points) >= SOFT_POINTS:
            raise Blocked("D11", "انطباع تشابه مع «%s» في: %s" % (name, "، ".join(points)))


def check_project(proj, today: dt.date | None = None, registry: Path = REGISTRY) -> None:
    plan = load_plan(proj)
    plan.setdefault("slug", Path(proj).resolve().name)
    check(plan, load_registry(registry), today)


def is_registered(proj, registry: Path = REGISTRY) -> bool:
    slug = load_plan(proj).get("slug") or Path(proj).resolve().name
    return any(f.get("slug") == slug for f in load_registry(registry))


def record(proj, video_id: str, registry: Path = REGISTRY) -> None:
    """بعد رفع الفيلم: يُضاف إلى السجل بحقول خطته كلها وحالة public، ليقارَن به كل فيلم بعده."""
    plan = load_plan(proj)
    entry = {k: plan[k] for k in FIELDS}
    entry.update(slug=plan.get("slug") or Path(proj).resolve().name, video_id=video_id,
                 thumbnails=[plan["thumbnail_concept"]], published=True, status="public",
                 at=dt.datetime.now(dt.timezone.utc).isoformat())
    data = json.loads(registry.read_text(encoding="utf-8")) if registry.exists() else {"films": []}
    data["films"] = [f for f in data["films"] if f.get("slug") != entry["slug"]] + [entry]
    registry.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    try:
        check_project(argv[0])
    except Blocked as e:
        print(e.code)
        return 1
    print("✅ حارس تمايز الفيلم: مختلف جوهريًا عن كل أفلام القناتين")
    return 0


if __name__ == "__main__":
    sys.exit(main())
