# -*- coding: utf-8 -*-
"""حارس تمايز الفيلم — أمر المالك 2026-12-14.

لا يبدأ إنتاج فيلم جديد في القناتين، ولا يُنشر، إن شابه أي فيلم في سجل أفلام القناتين
(`ops/state/film_registry.json`) في الصيغة أو الزاوية أو السؤال المركزي أو البنية أو المدة أو
قالب العنوان أو فكرة المصغّرة أو مطلع الوصف أو الموضوع. يكفي شبه واضح في بند واحد، أو
انطباع شبه خفيف في ثلاثة بنود مع الفيلم نفسه، ليُمنع.

المدخل الإلزامي في الحلقة: `film_plan.json` بالحقول:
  channel (history|hikayat) · format · topic · angle · central_question · structure (قائمة ≥ 5 مراحل)
  duration_min · title · thumbnail_concept · description_opening

قرار المالك 2026-12-14: الفيلم الجديد قبل 2027-01-10 صيغته «تحقيق_روايات» (تحقيق في الروايات
المختلفة)، ما لم يُسجَّل فيلم بهذه الصيغة منذ القرار.

يُستدعى من preproduction_gate (قبل أي صوت أو صورة) ومن yt_policy_guard.plan (قبل الرفع)،
ويُسجَّل الفيلم بعد رفعه بـ record(). لا خيار ولا متغير بيئة يتجاوزه.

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
from yt_policy_guard import _content_words, _sentences, norm, sim  # noqa: E402

ROOT = HERE.parent
REGISTRY = ROOT / "ops" / "state" / "film_registry.json"
PLAN = "film_plan.json"

FORMATS = ("تحقيق_روايات", "سرد_أحداث", "سيرة_شخصية", "حوار_ومناظرة", "مقارنة")
DECISION_AT = dt.date(2026, 12, 14)
INVESTIGATION_UNTIL = dt.date(2027, 1, 10)
FIELDS = ("channel", "format", "topic", "angle", "central_question", "structure", "duration_min",
          "title", "thumbnail_concept", "description_opening")
MIN_BEATS = 5

# عتبات المنع الصريح (بند واحد يكفي)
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
        raise Blocked("D1", "لا %s في الحلقة: الصيغة والزاوية والسؤال والبنية والمدة والعنوان والمصغّرة ومطلع الوصف شرط قبل الإنتاج" % PLAN)
    return json.loads(p.read_text(encoding="utf-8"))


def _skeleton(title: str) -> tuple:
    marks = re.findall(r"…|\.\.\.|:|—|؟|\?|«", title or "")
    words = tuple(w for w in norm(title).split() if w in FRAME)
    return tuple(m.replace("...", "…").replace("?", "؟") for m in marks) + words


def _words_jaccard(a: str, b: str) -> float:
    A, B = _content_words(a), _content_words(b)
    return len(A & B) / len(A | B) if A and B else 0.0


def _struct_ratio(a: list, b: list) -> float:
    """نسبة مراحل الأقصر التي تقابلها مرحلة شبيهة بالترتيب نفسه في الأطول."""
    if not a or not b:
        return 0.0
    short, long_ = (a, b) if len(a) <= len(b) else (b, a)
    j = hits = 0
    for beat in short:
        for k in range(j, len(long_)):
            if sim(str(beat), str(long_[k])) >= BEAT_SIM:
                hits, j = hits + 1, k + 1
                break
    return hits / len(short)


def _opening(t: str) -> str:
    return " ".join(_sentences(t)[:2])


def _titles(f: dict) -> list[str]:
    return [t for t in [f.get("title")] + list(f.get("titles") or []) if t]


def validate(plan: dict) -> None:
    missing = [k for k in FIELDS if not plan.get(k)]
    if missing:
        raise Blocked("D1", "حقول ناقصة في %s: %s" % (PLAN, "، ".join(missing)))
    if plan["channel"] not in ("history", "hikayat"):
        raise Blocked("D1", "القناة history أو hikayat")
    if plan["format"] not in FORMATS:
        raise Blocked("D2", "صيغة غير معروفة؛ المسموح: " + "، ".join(FORMATS))
    if not isinstance(plan["structure"], list) or len(plan["structure"]) < MIN_BEATS:
        raise Blocked("D1", "البنية قائمة مراحل لا تقل عن %d" % MIN_BEATS)
    if not isinstance(plan["duration_min"], (int, float)) or plan["duration_min"] <= 0:
        raise Blocked("D1", "duration_min رقم بالدقائق")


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
    others = films
    # D2: قرار اليوم
    if today < INVESTIGATION_UNTIL and plan["format"] != "تحقيق_روايات":
        done = any(f.get("format") == "تحقيق_روايات" and str(f.get("at", ""))[:10] >= DECISION_AT.isoformat() for f in films)
        if not done:
            raise Blocked("D2", "قرار المالك 2026-12-14: الفيلم القادم قبل %s صيغته تحقيق_روايات" % INVESTIGATION_UNTIL)
    same_ch = [f for f in others if f.get("channel") == plan["channel"]]
    last = same_ch[-1] if same_ch else None
    # D3: صيغتان متتاليتان في القناة
    if last and last.get("format") == plan["format"]:
        raise Blocked("D3", "الصيغة نفسها في آخر فيلم بالقناة (%s): %s" % (last.get("slug"), plan["format"]))
    angle = plan["angle"] + " " + plan["central_question"]
    for f in others:
        name = f.get("slug") or "?"
        if f.get("topic") and sim(plan["topic"], f["topic"]) >= TOPIC_SIM:
            raise Blocked("D4", "الموضوع يكرر «%s»" % name)
        f_angle = " ".join(str(f.get(k) or "") for k in ("angle", "central_question")).strip()
        a = sim(angle, f_angle) if f_angle else 0.0
        if a >= ANGLE_SIM or (f.get("central_question") and
                              _words_jaccard(plan["central_question"], f["central_question"]) >= QUESTION_WORDS):
            raise Blocked("D5", "الزاوية أو السؤال المركزي يشبه «%s» (%.2f)" % (name, a))
        s = _struct_ratio(plan["structure"], f.get("structure") or [])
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
        if near and f is last:
            raise Blocked("D10", "المدة ضمن ±10٪ من آخر فيلم بالقناة (%s)" % name)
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
    """بعد رفع الفيلم: يُضاف إلى السجل ليقارَن به كل فيلم بعده."""
    plan = load_plan(proj)
    entry = {k: plan[k] for k in FIELDS}
    entry.update(slug=plan.get("slug") or Path(proj).resolve().name, video_id=video_id,
                 thumbnails=[plan["thumbnail_concept"]], published=True, at=dt.datetime.now(dt.timezone.utc).isoformat())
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
