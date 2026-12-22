# -*- coding: utf-8 -*-
"""حارس البصمة المرئية — أمر المالك 2026-12-14.

مراجع يوتيوب لا يرى إلا ما على الشاشة، فبحث المالك وحكمه على الروايات يجب أن يظهر في كل فيلم
طويل جديد في القناتين، بأخفّ صورة لا تُنفّر المشاهد. الصور الثقيلة جُرّبت وتُركت بالأدلة
(`ops/VISIBLE_FINGERPRINT_2026-12-14.md`): ذكر المصادر بصوت الراوي، والمنهج والوعد بالكشف في
الافتتاحية، وصيغ «قيل/يُروى»، والنفي في العنوان. فالحارس يفرض الصورة الخفيفة ويمنع الثقيلة.

المدخل الإلزامي في الحلقة: `fingerprint.json`:
  runtime_s · kind (battle|story)
  source_cards: [{at_s, dur_s, claim, book, volume, page, grade, voice, asset}]  بطاقة أسفل الشاشة
    voice: جملة حكم قصيرة يقولها الراوي داخل القصة لحظة البطاقة (≤8 كلمات، بلا اسم كتاب ولا «رواه»)
  weak_reports_kept: [نص الرواية الضعيفة المشهورة التي أُبقيت في السرد]
  comparisons: [{at_s, dur_s, reports:[أ، ب], preferred, why, asset}]
  myth_segment: {at_s, dur_s, myth, why_dropped} أو null
  maps: [{at_s, dur_s, battle, movement, asset}]
  early_visual: [{at_s, dur_s, kind}]  بصمة مرئية مبكرة قبل الدقيقة الثالثة
    بلا أي نص مصدر: kind من (خريطة/تضاريس/وثيقة/مقارنة_مشهدين)، إلزامية
    لصيغ تحقيق_روايات وإعادة_بناء_جغرافية وتحليل_قرار.

ثوابت لا تُخفَّف (أمر المالك 2026-12-17): لا مصدر ولا منهج قبل الدقيقة
الرابعة (بطاقة المصدر الصامتة بعدها كما هي)، والنص الصامت ≤4٪، وحكم
الراوي F10 كما هو. الجديد: بصمة بصرية مبكرة بلا نص مصدر، ومجموع البصمة
المرئية (بطاقات+مقارنات+خرائط+early_visual) ≥6٪ في الصيغ الثلاث،
ومقارنة روايتين إلزامية لكل صيغة قبل قرار المراجعة 2027-01-10، وحد
الخرائط ≤35٪ للصيغة الجغرافية و≤12٪ لغيرها.

يُستدعى من preproduction_gate (قبل أي صوت أو صورة)، ومن yt_policy_guard (قبل الرفع، مع مدة
الملف الفعلية ووجود كل بطاقة). لا خيار ولا متغير بيئة يتجاوزه.

الاستعمال: python tools/fingerprint_guard.py PROJECT [--publish VIDEO_SECONDS]
"""
from __future__ import annotations

import datetime as dt
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILE = "fingerprint.json"

OPENING_S = 240              # لا منهج ولا مصدر قبل الدقيقة الرابعة (أمر 2026-10-05)
CARD_MIN, CARD_MAX = 2.0, 4.0
MIN_CARDS = 3
CARD_SPACING_S = 60
CARD_EVERY_S = 90            # بطاقة واحدة على الأكثر لكل 90 ث في المتوسط
GRADES = ("ثابت", "حسن", "ضعيف مشهور")
COMPARE_MAX_S = 10.0
MYTH_FROM = 0.60
MYTH_MAX_S = 60.0
MAPS_MAX_SHARE = 0.12
MAPS_MAX_SHARE_GEO = 0.35    # الصيغة الجغرافية وحدها
SILENT_MAX_SHARE = 0.04      # كل البطاقات والمقارنات معًا ≤ 4٪ من الفيلم
VISUAL_MIN_SHARE = 0.06      # مجموع البصمة المرئية في الصيغ الثلاث ≥ 6٪
EARLY_BEFORE_S = 180         # البصمة المبكرة قبل الدقيقة الثالثة
REVIEW_DATE = dt.date(2027, 1, 10)
INVESTIGATION = "تحقيق_روايات"
GEO_FORMAT = "إعادة_بناء_جغرافية"
EARLY_FORMATS = (INVESTIGATION, GEO_FORMAT, "تحليل_قرار")
EARLY_KINDS = ("خريطة", "تضاريس", "وثيقة", "مقارنة_مشهدين")
EARLY_SOURCE_KEYS = ("book", "source", "grade", "volume", "page", "title", "caption", "text")
# F10 — تنبيه مساعد يوتيوب 2026-12-14: البطاقة الصامتة وحدها قد تُعدّ نصًا بلا تعليق.
# فيقول الراوي حكم الرواية في جملة قصيرة من القصة، والبطاقة تعرض الكتاب والجزء والصفحة.
# الحكم لا المصدر: ذكر المصادر بالصوت أطال بدر وشتّت (أمر 2026-10-03)، فيبقى ممنوعًا.
VOICE_MAX_WORDS = 8
VOICE_TOTAL_MAX = 30         # نحو 12 ثانية كلام في الفيلم كله
VOICE_BANNED = ("رواه", "أخرجه", "اخرجه", "المصدر", "مصادر", "المصادر", "صححه", "حسنه", "إسناده", "اسناده",
                "بسند", "الجزء", "صفحة", "الصفحة", "قيل", "يروى", "سنكشف", "سنحكي")
SCRIPT_FILES = ("script.md", "script_lines.txt")
NEGATIVE_TITLE = ("لم تقع", "لم يقع", "لم يحدث", "لم تحدث", "لم يثبت", "لا يصح", "لا صحة", "كذبة", "أكذوبة",
                  "خرافة", "أسطورة", "ليست حقيقية", "ليس حقيقيا", "المزيفة", "المكذوبة")
HAREKAT = re.compile("[ً-ْٰـ]")


class Blocked(SystemExit):
    def __init__(self, code: str, msg: str):
        super().__init__("⛔ حارس البصمة المرئية [%s]: %s" % (code, msg))
        self.code = code


def _n(t) -> str:
    return re.sub("[أإآٱ]", "ا", HAREKAT.sub("", str(t or ""))).strip()


def _json(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def _span(e: dict, code: str, lo: float | None = None, hi: float | None = None) -> tuple[float, float]:
    try:
        at, d = float(e["at_s"]), float(e["dur_s"])
    except Exception:
        raise Blocked(code, "عنصر بلا at_s أو dur_s رقميين")
    if at < 0 or d <= 0:
        raise Blocked(code, "توقيت غير صالح عند %s" % at)
    if lo is not None and d < lo:
        raise Blocked(code, "عنصر عند %.0f ث أقصر من %.0f ث فلا يُقرأ" % (at, lo))
    if hi is not None and d > hi:
        raise Blocked(code, "عنصر عند %.0f ث أطول من %.0f ث فيقطع القصة" % (at, hi))
    return at, d


def _need(e: dict, keys: tuple, code: str) -> None:
    miss = [k for k in keys if not str(e.get(k) or "").strip()]
    if miss:
        raise Blocked(code, "عنصر عند %s ث ينقصه: %s" % (e.get("at_s"), "، ".join(miss)))


def _publish_meta(proj: Path) -> tuple[str, str]:
    pub = _json(proj / "publish.json") or {}
    film = pub.get("film", pub) if isinstance(pub, dict) else {}
    plan = _json(proj / "film_plan.json") or {}
    title = " ".join(str(x) for x in (film.get("title"), plan.get("title")) if x)
    return title, str(film.get("description", ""))


def check(fp: dict, fmt: str = "", title: str = "", description: str = "",
          video_s: float | None = None, assets_root: Path | None = None,
          today: dt.date | None = None) -> list[str]:
    """يرفع Blocked عند أول مخالفة، ويعيد ملخصًا عند النجاح."""
    if not isinstance(fp, dict):
        raise Blocked("F1", "fingerprint.json غائب أو تالف")
    try:
        runtime = float(fp["runtime_s"])
    except Exception:
        raise Blocked("F1", "runtime_s مفقود")
    if runtime < 300:
        raise Blocked("F1", "الحارس للأفلام الطويلة؛ المدة أقل من 5 دقائق")
    kind = fp.get("kind")
    if kind not in ("battle", "story"):
        raise Blocked("F1", "kind يجب أن يكون battle أو story")
    if video_s is not None:
        if abs(video_s - runtime) > 0.15 * runtime:
            raise Blocked("F9", "مدة الملف %.0f ث تخالف المخطط %.0f ث؛ حدّث fingerprint.json على المونتاج" % (video_s, runtime))
        runtime = video_s
    investigation = _n(fmt) == _n(INVESTIGATION)
    early_format = _n(fmt) in {_n(f) for f in EARLY_FORMATS}
    geo_format = _n(fmt) == _n(GEO_FORMAT)
    before_review = (today or dt.date.today()) < REVIEW_DATE
    silent = 0.0

    # F11 — بصمة مرئية مبكرة قبل الدقيقة الثالثة، بلا نص مصدر (الثابت: لا مصدر قبل الرابعة)
    early = fp.get("early_visual") or []
    if early_format and not early:
        raise Blocked("F11", "صيغة %s بلا early_visual: بصمة مرئية قبل الدقيقة الثالثة بلا نص مصدر إلزامية" % fmt)
    early_total = 0.0
    visual_spans: list[tuple[float, float]] = []
    for e in early:
        if not isinstance(e, dict):
            raise Blocked("F11", "عنصر early_visual ليس كائنًا {at_s, dur_s, kind}")
        at, d = _span(e, "F11", 2.0, 10.0)
        early_kind = re.sub(r"\s+", "_", str(e.get("kind") or "").strip())
        if early_kind == "وثيقة_بلا_عنوان":
            early_kind = "وثيقة"
        if early_kind not in EARLY_KINDS:
            raise Blocked("F11", "نوع بصمة مبكرة «%s» غير معروف؛ الأنواع: %s" % (e.get("kind"), "، ".join(EARLY_KINDS)))
        if at >= EARLY_BEFORE_S:
            raise Blocked("F11", "بصمة مبكرة عند %.0f ث؛ مكانها قبل الدقيقة الثالثة" % at)
        for key in EARLY_SOURCE_KEYS:
            if str(e.get(key) or "").strip():
                raise Blocked("F11", "بصمة مبكرة عند %.0f ث فيها %s: لا نص مصدر قبل الدقيقة الرابعة" % (at, key))
        if at + d > runtime:
            raise Blocked("F11", "بصمة مبكرة عند %.0f ث بعد نهاية الفيلم" % at)
        early_total += d
        visual_spans.append((at, at + d))

    # F2/F3 — بطاقة المصدر وحكمه في بطاقة صامتة واحدة
    cards = fp.get("source_cards") or []
    if len(cards) < MIN_CARDS:
        raise Blocked("F3", "أقل من %d بطاقات مصدر؛ البصمة لا تُرى" % MIN_CARDS)
    if len(cards) > max(MIN_CARDS, int(runtime // CARD_EVERY_S)):
        raise Blocked("F3", "بطاقات المصدر أكثر من واحدة لكل %d ث؛ تكثر فتشتت" % CARD_EVERY_S)
    desc = _n(description)
    if "المصادر" not in desc:
        raise Blocked("F3", "الوصف بلا قسم «المصادر»")
    prev = None
    for c in sorted(cards, key=lambda c: float(c.get("at_s", 0))):
        at, d = _span(c, "F3", CARD_MIN, CARD_MAX)
        _need(c, ("claim", "book", "volume", "page", "grade"), "F3")
        if at < OPENING_S:
            raise Blocked("F2", "بطاقة مصدر عند %.0f ث؛ لا مصدر قبل الدقيقة الرابعة" % at)
        if at + d > runtime:
            raise Blocked("F3", "بطاقة عند %.0f ث بعد نهاية الفيلم" % at)
        if c["grade"] not in GRADES:
            raise Blocked("F3", "درجة «%s» ليست من: %s" % (c["grade"], "، ".join(GRADES)))
        if _n(c["book"]) not in desc:
            raise Blocked("F3", "الكتاب «%s» ليس في مصادر الوصف" % c["book"])
        if prev is not None and at - prev < CARD_SPACING_S:
            raise Blocked("F3", "بطاقتان بينهما أقل من %d ث (عند %.0f)" % (CARD_SPACING_S, at))
        prev = at
        silent += d
        visual_spans.append((at, at + d))

    # F10 — حكم البطاقة بصوت الراوي في جملة قصيرة
    vwords = 0
    for c in cards:
        v = _n(c.get("voice"))
        if not v:
            raise Blocked("F10", "بطاقة عند %s ث بلا جملة حكم يقولها الراوي (voice)" % c.get("at_s"))
        n = len(v.split())
        if n > VOICE_MAX_WORDS:
            raise Blocked("F10", "جملة الحكم %d كلمات؛ الحد %d حتى لا يطول الفيلم" % (n, VOICE_MAX_WORDS))
        toks = set(v.split())
        toks |= {t[1:] for t in toks if t[:1] in "وف" and len(t) > 3}
        for w in VOICE_BANNED:
            if _n(w) in toks:
                raise Blocked("F10", "جملة الحكم فيها «%s»؛ الحكم يُقال والمصدر يُرى" % w)
        vwords += n
    if vwords > VOICE_TOTAL_MAX:
        raise Blocked("F10", "جمل الحكم %d كلمة؛ الحد %d في الفيلم كله" % (vwords, VOICE_TOTAL_MAX))

    # F4 — كل رواية ضعيفة أُبقيت تُرى درجتها
    claims = [(_n(c.get("claim")), c.get("grade")) for c in cards]
    for w in fp.get("weak_reports_kept") or []:
        wn = _n(w)
        if not any(g == "ضعيف مشهور" and (wn in cn or cn in wn) for cn, g in claims if cn):
            raise Blocked("F4", "رواية ضعيفة أُبقيت بلا بطاقة «ضعيف مشهور»: %s" % str(w)[:60])

    # F5 — مقارنة الروايات
    comps = fp.get("comparisons") or []
    cmax = 4 if investigation else 2
    if investigation and not comps:
        raise Blocked("F5", "صيغة التحقيق بلا مقارنة روايات")
    if before_review and not comps:
        raise Blocked("F5", "لا مقارنة روايتين: إلزامية لكل صيغة قبل قرار المراجعة %s" % REVIEW_DATE.isoformat())
    if len(comps) > cmax:
        raise Blocked("F5", "أكثر من %d مقارنات" % cmax)
    for c in comps:
        at, d = _span(c, "F5", 3.0, COMPARE_MAX_S)
        _need(c, ("preferred", "why"), "F5")
        if len([r for r in c.get("reports") or [] if str(r).strip()]) < 2:
            raise Blocked("F5", "مقارنة عند %.0f ث بلا روايتين" % at)
        if at < OPENING_S:
            raise Blocked("F2", "مقارنة عند %.0f ث؛ لا منهج قبل الدقيقة الرابعة" % at)
        silent += d
        visual_spans.append((at, at + d))

    # F6 — ما شاع ولم يثبت: بعد ذروة القصة، ولا نفي في العنوان
    myth = fp.get("myth_segment")
    if investigation and not myth:
        raise Blocked("F6", "صيغة التحقيق بلا فقرة «ما شاع ولم يثبت»")
    if myth:
        at, d = _span(myth, "F6", None, MYTH_MAX_S)
        _need(myth, ("myth", "why_dropped"), "F6")
        if at < MYTH_FROM * runtime:
            raise Blocked("F6", "فقرة ما شاع عند %.0f ث؛ مكانها بعد %d٪ من الفيلم لا في أوله" % (at, MYTH_FROM * 100))
    t = _n(title)
    for w in NEGATIVE_TITLE:
        if _n(w) in t:
            raise Blocked("F6", "نفي في العنوان «%s»: يقلل النقر في أرقام القناة الخاصة" % w)

    # F7 — خريطة خاصة بالمعركة
    maps = fp.get("maps") or []
    if kind == "battle" and not maps:
        raise Blocked("F7", "فيلم معركة بلا خريطة خاصة بها")
    mtot = 0.0
    for m in maps:
        at, d = _span(m, "F7")
        _need(m, ("battle", "movement"), "F7")
        mtot += d
        visual_spans.append((at, at + d))
    maps_cap = MAPS_MAX_SHARE_GEO if geo_format else MAPS_MAX_SHARE
    if mtot > maps_cap * runtime:
        raise Blocked("F7", "الخرائط %.0f ث أكثر من %d٪ من الفيلم" % (mtot, maps_cap * 100))

    # F8 — خفّة المجموع
    if silent > SILENT_MAX_SHARE * runtime:
        raise Blocked("F8", "البطاقات والمقارنات %.0f ث أكثر من %d٪ من الفيلم" % (silent, SILENT_MAX_SHARE * 100))

    # F11 — حد أدنى لمجموع البصمة المرئية في الصيغ الثلاث
    # اتحاد الفترات لا مجموعها: التداخل لا يُحتسب مرتين نحو الحد الأدنى
    visual_total = 0.0
    span_end = None
    for lo, hi in sorted(visual_spans):
        if span_end is None or lo > span_end:
            visual_total += hi - lo
            span_end = hi
        elif hi > span_end:
            visual_total += hi - span_end
            span_end = hi
    if early_format and visual_total < VISUAL_MIN_SHARE * runtime:
        raise Blocked(
            "F11",
            "مجموع البصمة المرئية %.0f ث (%.1f٪) دون %d٪ في صيغة %s: بطاقات ومقارنات وخرائط وبصمة مبكرة"
            % (visual_total, 100.0 * visual_total / runtime, VISUAL_MIN_SHARE * 100, fmt),
        )

    # F9 — عند النشر: كل بطاقة صُنعت فعلًا
    if assets_root is not None:
        for e in [*cards, *comps, *maps]:
            a = str(e.get("asset") or "").strip()
            if not a or not (assets_root / a).is_file():
                raise Blocked("F9", "عنصر عند %s ث بلا ملفه في الحلقة (asset)" % e.get("at_s"))
        for e in early:
            a = str(e.get("asset") or "").strip()
            if a and not (assets_root / a).is_file():
                raise Blocked("F9", "بصمة مبكرة عند %s ث ملفها المعلن غائب (asset)" % e.get("at_s"))

    return ["بطاقات مصدر: %d" % len(cards), "مقارنات: %d" % len(comps),
            "ما شاع: %s" % ("نعم" if myth else "لا"), "خرائط: %d" % len(maps),
            "بصمة مبكرة: %d" % len(early),
            "بصمة مرئية: %.1f٪" % (100.0 * visual_total / runtime),
            "زمن البطاقات: %.0f ث من %.0f" % (silent, runtime)]


def check_project(proj, video_s: float | None = None) -> list[str]:
    proj = Path(proj)
    plan = _json(proj / "film_plan.json") or {}
    title, desc = _publish_meta(proj)
    fp = _json(proj / FILE)
    script = " ".join(_n((proj / f).read_text(encoding="utf-8")) for f in SCRIPT_FILES if (proj / f).is_file())
    if script and isinstance(fp, dict):
        for c in fp.get("source_cards") or []:
            v = _n(c.get("voice"))
            if v and " ".join(v.split()) not in " ".join(script.split()):
                raise Blocked("F10", "جملة الحكم «%s» ليست في السيناريو" % c.get("voice"))
    # بعد الصوت تُقاس المدة منه لا من تقدير الكلمات: خيبر كُتبت 600 ث وفيلمها 708، فكان F9 سيرفضها عند الرفع وحده
    measured = video_s
    if measured is None and (proj / "blocks.json").is_file():
        import cta_gate
        film = cta_gate.film_blocks(cta_gate.attach_measured(proj, _json(proj / "blocks.json")))
        if film and all("_t" in b for b in film):
            measured = film[-1]["_end"]
    return check(_json(proj / FILE), plan.get("format", ""), title, desc, measured,
                 proj if video_s is not None else None)


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print(__doc__)
        return 2
    video_s = None
    if "--publish" in argv:
        i = argv.index("--publish")
        video_s = float(argv[i + 1])
        del argv[i:i + 2]
    try:
        out = check_project(argv[0], video_s)
    except Blocked as e:
        print(e.args[0] if e.args else e.code)
        return 1
    print("✅ البصمة المرئية: " + " · ".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
