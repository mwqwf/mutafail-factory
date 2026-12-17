# -*- coding: utf-8 -*-
"""بوّابة بيانات البحث ومواعيد النشر — أمر المالك 2026-11-23، وآخر تحديث 2026-12-17.

العنوان على صيغة المفارقة/الفضول مع لفظ يُبحث به من موضوع الفيلم نفسه
(topic/hero/theatre في publish.json) أو من قائمة الألفاظ العامة؛ لا لفظ
«خالد بن الوليد» إلزاميًا. السطران الأوّلان من الوصف يتضمنان عبارة قابلة
للبحث. قائمة المصادر تبقى في الوصف. موعد العلن الافتراضي 17:30–21:00
بتوقيت الجزائر.

قاعدة المالك 2026-12-17: شاشة النهاية عنصران فقط دائمًا: زر اشتراك
و«الأفضل للمشاهد»؛ لا قائمة سلسلة ولا فيديو محدد. ولا شورت في خطة النشر
قبل قرار مراجعة تحقيق الربح بعد 2027-01-10، وبعدها لا افتراض «اليوم
التالي» لموعد الشورت.

الاستعمال: python tools/meta_gate.py <مجلد_المشروع>
"""
from __future__ import annotations

import json
import os
import re
import sys
from datetime import date, datetime, time, timezone
from zoneinfo import ZoneInfo

import cta_gate

ALGIER = ZoneInfo("Africa/Algiers")
SLOT_START = time(17, 30)
SLOT_END = time(21, 0)
# لا شورت قبل قرار مراجعة تحقيق الربح (أمر المالك 2026-12-14، مؤكد 2026-12-17)
REVIEW_DATE = date(2027, 1, 10)

# ألفاظ وعناوين يُبحث بها: الثوابت العامة + أسماء الوقائع الشائعة في أفلام القناة
SEARCH = [
    "خالد بن الوليد",
    "قصة",
    "معركة",
    "غزوة",
    "الخندق",
    "الأحزاب",
    "مؤتة",
    "اليمامة",
    "حديقة الموت",
    "الولجة",
    "أُلّيس",
    "أليس",
    "الأنبار",
    "الفراض",
    "ذات العيون",
    "اليرموك",
    "أجنادين",
    "ذات السلاسل",
    "المفازة",
    "دومة الجندل",
    "أكيدر",
    "جَرَجة",
    "جرجة",
    "الكنانة",
    "القادسية",
    "بدر",
    "أحد",
    "حطين",
    "عين جالوت",
    "الأرك",
    "الزلاقة",
    "ملاذكرد",
    "العقاب",
    "نهاوند",
]

HARAKAT = re.compile(r"[\u064B-\u0652ٰـ]")


def plain(t: str) -> str:
    return HARAKAT.sub("", t or "")


_TOPIC_STOP = {"في", "من", "إلى", "الى", "على", "عن", "يوم", "قصة", "معركة", "غزوة", "فيلم", "حلقة"}


def topic_search_terms(pub: dict) -> list[str]:
    """ألفاظ بحث صريحة من موضوع الفيلم: topic/hero/theatre في publish.json أو film.

    تُقبل العبارة كاملة وكلماتها الدالة (≥3 حروف، بلا كلمات وقف)، فلفظ
    البحث يتبع موضوع الفيلم لا اسمًا واحدًا مفروضًا على كل فيلم.
    """
    film = pub.get("film") or {}
    terms: list[str] = []
    for key in ("topic", "hero", "theatre", "theater"):
        for src in (pub, film):
            value = src.get(key)
            values = value if isinstance(value, (list, tuple)) else [value]
            for v in values:
                v = str(v or "").strip()
                if not v:
                    continue
                if len(plain(v)) >= 3:
                    terms.append(v)
                for w in re.split(r"[^\w\u0600-\u06FF]+", plain(v)):
                    if len(w) >= 3 and w not in _TOPIC_STOP:
                        terms.append(w)
    return list(dict.fromkeys(terms))


def has_search_term(text: str, extra_terms=()) -> list[str]:
    t = plain(text)
    found = []
    for term in list(SEARCH) + list(extra_terms or ()):
        if plain(term) and plain(term) in t:
            found.append(term)
    return found


def first_two_lines(desc: str) -> str:
    lines = [ln.strip() for ln in (desc or "").replace("\r\n", "\n").split("\n") if ln.strip()]
    return "\n".join(lines[:2])


def has_sources(desc: str) -> bool:
    t = plain(desc)
    return bool(re.search(r"المصادر|قائمة المصادر|المصادر والاعتماد", t))


def parse_when(value) -> datetime | None:
    if not value:
        return None
    if isinstance(value, datetime):
        dt = value
    else:
        s = str(value).strip()
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        try:
            dt = datetime.fromisoformat(s)
        except ValueError:
            return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(ALGIER)


def in_slot(dt: datetime) -> bool:
    return SLOT_START <= dt.time() <= SLOT_END


def load_pub(proj: str) -> dict:
    p = os.path.join(proj, "publish.json")
    if not os.path.exists(p):
        return {}
    with open(p, encoding="utf-8") as f:
        return json.load(f)



def metadata_texts(pub: dict) -> list[tuple[str, str]]:
    """نصوص بيانات النشر التي يُفحص فيها الوعد بفيلم مقبل."""
    film = pub.get("film") or {}
    pairs = [
        ("العنوان", film.get("title") or pub.get("title") or ""),
        ("الوصف", film.get("description") or pub.get("description") or ""),
        ("التعليق المثبت", pub.get("pinned_comment") or film.get("pinned_comment") or ""),
        ("سؤال التعليق", pub.get("pinned_question") or film.get("pinned_question") or ""),
    ]
    return [(label, text) for label, text in pairs if text]


def end_screen_plan(pub: dict):
    film = pub.get("film") or {}
    for key in ("end_screen", "endscreen", "endScreen"):
        if key in pub:
            return pub[key]
        if key in film:
            return film[key]
    return None


# قاعدة المالك 2026-12-17: شاشة النهاية عنصران فقط: اشتراك + الأفضل للمشاهد.
_END_NEG = re.compile(
    r"(no[_ -]?(?:subscribe|subscription|best[_ -]?for[_ -]?viewer)"
    r"|(?:بدون|بلا|لا)\s+(?:عنصر\s+)?(?:اشتراك|الأفضل للمشاهد|الافضل للمشاهد))",
    re.I,
)
_END_SUB = re.compile(r"subscribe|subscription|اشتراك", re.I)
_END_BEST = re.compile(r"best[_ -]?for[_ -]?viewer|الأفضل للمشاهد|الافضل للمشاهد", re.I)
_END_PLAYLIST = re.compile(r"playlist|قائمة\s*(?:التشغيل|السلسلة)|سلسلة", re.I)
_END_VIDEO = re.compile(r"video|فيديو|حلقة|فيلم", re.I)


def _end_tokens_from_text(text: str) -> list[str]:
    t = _END_NEG.sub(" ", str(text or ""))
    out = []
    if _END_SUB.search(t):
        out.append("subscribe")
    if _END_BEST.search(t):
        out.append("best_for_viewer")
    if _END_PLAYLIST.search(t):
        out.append("playlist")
    elif _END_VIDEO.search(plain(t)) and "best_for_viewer" not in out:
        out.append("specific_video")
    return out


def _truthy(v) -> bool:
    return v not in (False, None, 0, "", "false", "no", "off", "لا")


def end_screen_elements(plan) -> list[str]:
    """يصنّف خطة شاشة النهاية (list/dict/str) إلى عناصرها.

    الرموز: subscribe · best_for_viewer · playlist · specific_video · unknown.
    """
    if plan is None or plan is False:
        return []
    if isinstance(plan, str):
        return _end_tokens_from_text(plan) or (["unknown"] if plan.strip() else [])
    if isinstance(plan, (list, tuple)):
        out: list[str] = []
        for item in plan:
            out.extend(end_screen_elements(item))
        return out
    if isinstance(plan, dict):
        out = []
        for key in ("elements", "items", "cards"):
            if isinstance(plan.get(key), (list, tuple)):
                for item in plan[key]:
                    out.extend(end_screen_elements(item))
        for k, v in plan.items():
            kl = str(k).strip().lower()
            if kl in ("elements", "items", "cards"):
                continue
            if kl in ("subscribe", "subscription", "اشتراك"):
                if _truthy(v):
                    out.append("subscribe")
            elif kl in ("best_for_viewer", "bestforviewer", "best", "الأفضل للمشاهد", "الافضل للمشاهد"):
                if _truthy(v):
                    out.append("best_for_viewer")
            elif kl in ("playlist", "قائمة", "قائمة السلسلة", "قائمة التشغيل"):
                if _truthy(v):
                    out.append("playlist")
            elif kl in ("type", "kind", "element", "style"):
                # {"type": "video", "style": "best_for_viewer"} عنصر «الأفضل» واحد
                if kl != "style" and _END_BEST.search(str(plan.get("style") or "")):
                    continue
                toks = _end_tokens_from_text(str(v or ""))
                if toks:
                    out.extend(toks)
                elif str(v or "").strip():
                    out.append("unknown")
            elif kl in ("video", "video_id", "videoid", "url", "link"):
                if _truthy(v):
                    toks = _end_tokens_from_text(str(v))
                    out.append("best_for_viewer" if "best_for_viewer" in toks else "specific_video")
            elif isinstance(v, (dict, list, tuple)):
                out.extend(end_screen_elements(v))
        return out
    return ["unknown"]


def check_end_screen(plan) -> list[str]:
    """أخطاء خطة شاشة النهاية إن وُجدت خطة؛ بلا خطة لا خطأ هنا."""
    if plan is None:
        return []
    elements = end_screen_elements(plan)
    errs = []
    if "playlist" in elements:
        errs.append(
            "خطّة شاشة النهاية فيها قائمة سلسلة (قاعدة المالك 2026-12-17): "
            "الشاشة عنصران فقط: اشتراك + الأفضل للمشاهد"
        )
    if "specific_video" in elements:
        errs.append(
            "خطّة شاشة النهاية فيها فيديو محدد (قاعدة المالك 2026-12-17): "
            "الشاشة عنصران فقط: اشتراك + الأفضل للمشاهد"
        )
    if "subscribe" not in elements:
        errs.append("خطّة شاشة النهاية بلا عنصر اشتراك (قاعدة المالك 2026-12-17): الشاشة اشتراك + الأفضل للمشاهد فقط")
    if "best_for_viewer" not in elements:
        errs.append("خطّة شاشة النهاية بلا عنصر «الأفضل للمشاهد» (قاعدة المالك 2026-12-17): الشاشة اشتراك + الأفضل للمشاهد فقط")
    if len(elements) > 2 and not errs:
        errs.append("خطّة شاشة النهاية فيها أكثر من عنصرين (قاعدة المالك 2026-12-17): اشتراك + الأفضل للمشاهد فقط")
    elif "unknown" in elements and not errs:
        errs.append("خطّة شاشة النهاية فيها عنصر غير معروف (قاعدة المالك 2026-12-17): اشتراك + الأفضل للمشاهد فقط")
    return errs


def check_pub(pub: dict) -> tuple[list[str], list[str]]:

    errs, warns = [], []
    film = pub.get("film") or {}
    title = film.get("title") or pub.get("title") or ""
    desc = film.get("description") or pub.get("description") or ""

    for label, text in metadata_texts(pub):
        if cta_gate.FUTURE_PROMISE.search(cta_gate.plain(text)):
            errs.append(
                "وعد بفيلم أو حلقة قادمة في %s (أمر المالك 2026-11-27): "
                "لا يُوعَد بفيلم مقبل إلا إن استوفى شروط النجاح وأذن المالك به صراحة"
                % label
            )
    errs.extend(check_end_screen(end_screen_plan(pub)))

    topic_terms = topic_search_terms(pub)
    if title and not has_search_term(title, topic_terms):
        errs.append(
            "العنوان بلا لفظ يُبحث به من موضوع الفيلم (topic/hero/theatre) ولا من قائمة الألفاظ العامة"
        )
    if desc:
        head = first_two_lines(desc)
        if not has_search_term(head, topic_terms):
            errs.append(
                "السطران الأوّلان من الوصف بلا عبارة قابلة للبحث من موضوع الفيلم أو قائمة الألفاظ العامة"
            )
        if not has_sources(desc):
            errs.append("الوصف بلا قائمة مصادر — المصادر تبقى في الوصف (أمر المالك 2026-11-23)")
        if "{CHAPTERS}" not in desc:
            # يفحصها precheck أيضاً؛ هنا تنبيه لا مانع إضافي إن غاب في استدعاء منفرد
            warns.append("الوصف بلا موضع {CHAPTERS} للفصول")

    when = parse_when(pub.get("publishAt") or film.get("publishAt"))
    if when and not in_slot(when):
        errs.append(
            "موعد علن الفيلم %s خارج الفترة الافتراضية 17:30–21:00 بتوقيت الجزائر"
            % when.strftime("%Y-%m-%d %H:%M")
        )
    # لا شورت قبل قرار المراجعة بعد 2027-01-10؛ وبعدها لا افتراض يوم تالٍ
    # (شروط الشورت التسعة في yt_policy_guard هي الحاكمة لمواعيده).
    for i, reel in enumerate(pub.get("reels") or [], 1):
        if not isinstance(reel, dict):
            errs.append("شورت %s في خطة النشر بلا بيان" % i)
            continue
        raw = reel.get("publishAt") or reel.get("publish_at")
        name = reel.get("file") or i
        if not raw:
            if when is None or when.date() < REVIEW_DATE:
                errs.append(
                    "شورت %s في خطة النشر بلا موعد بعد قرار المراجعة %s: لا شورت قبل القرار"
                    % (name, REVIEW_DATE.isoformat())
                )
            else:
                warns.append("شورت %s بلا موعد نشر" % name)
            continue
        rd = parse_when(raw)
        if not rd:
            errs.append("موعد شورت %s غير قابل للقراءة: %s" % (name, raw))
        elif rd.date() < REVIEW_DATE:
            errs.append(
                "شورت %s مجدول في %s قبل قرار مراجعة تحقيق الربح بعد %s: مرفوض في خطة النشر"
                % (name, rd.strftime("%Y-%m-%d"), REVIEW_DATE.isoformat())
            )
    if not when and pub.get("publicNow"):
        warns.append("علن فوري بلا publishAt — الفترة الافتراضية 17:30–21:00 بتوقيت الجزائر إن أمكن الجدولة")
    return errs, warns


def check_proj(proj: str) -> tuple[list[str], list[str]]:
    return check_pub(load_pub(proj))


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print(__doc__)
        return 2
    errs, warns = check_proj(argv[0])
    for w in warns:
        print("⚠️", w)
    for e in errs:
        print("✗", e)
    if errs:
        print("⛔ بوّابة البيانات والمواعيد: %d مانع" % len(errs))
        return 1
    print("✅ بوّابة البيانات والمواعيد: تجتاز")
    return 0


if __name__ == "__main__":
    sys.exit(main())
