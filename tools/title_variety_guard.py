# -*- coding: utf-8 -*-
"""حارس تنوّع صيغ العناوين والأوصاف — أمر المالك 2026-12-16.

«أضف قاعدة مع حارس يلزم بتنوّع صيغها عن جميع الأفلام التي رُفعت» و«الأوصاف وكذا العناوين»،
و«لا تكفي القواعد والحراس بشكل عشوائي أو بشكل يستحيل معها تطبيقها».

سياسة يوتيوب للمحتوى غير الأصيل أو المتكرر تشمل البيانات الوصفية:
https://support.google.com/youtube/answer/1311392

العنوان — صيغ محدودة ست، تُصنَّف بأول مطابقة بهذا الترتيب:
  سؤال            : ينتهي بـ«؟» أو فيه «؟» ثم تتمة قصيرة.
  اقتباس_أولاً     : يبدأ باقتباس بين «».
  اسم_أولاً        : يبدأ باسم المعركة أو المكان أو البطل متبوعًا بنقطتين أو شرطة أو فاصلة.
  زمن_أو_مكان_أولاً : يبدأ بسنة أو تاريخ أو حرف جر للمكان أو الزمان (في، يوم، سنة، عند…).
  خطّاف_ثم_تتمة    : فيه «…» أو «...» أو « | » بين خطّاف وتتمة.
  خبرية           : جملة خبرية لا تحمل شيئًا مما سبق.
يُرفض العنوان إذا:
  T1 صيغته هي صيغة أحد آخر 3 أفلام رُفعت في القناة نفسها.
  T2 نسبة صيغته بين أفلام القناة نفسها بعد إضافته تتجاوز 40٪ (تُحسب إذا كان في القناة 5 أفلام فأكثر).
  T3 نصه قريب من عنوان فلم مرفوع على أي من القناتين (تشابه المقاطع الثلاثية ≥ 0.60).
لا تُمنع صيغة إلى الأبد: T1 نافذة متحركة، وT2 نسبة، ومع ست صيغ يبقى دائمًا ثلاث صيغ على الأقل
لا تصادم آخر 3 أفلام، وثلاث على الأقل لا تتجاوز النسبة، فيبقى خيار مقبول دائمًا (يُثبته الاختبار).

الوصف — صيغ افتتاح محدودة ست، بأول مطابقة:
  اقتباس، سؤال (في أول جملة)، زمن_أو_مكان، تعريف_بالموضوع (يبدأ باسم الموضوع ثم نقطتين)،
  مشهد_سردي (يبدأ بفعل ماضٍ)، خبرية.
ويُصنَّف ترتيب أقسامه: ترتيب ظهور (الفصول، المصادر، درجة الروايات) في رموز مثل ف-م-د.
يُرفض الوصف إذا:
  D1 صيغة افتتاحه هي افتتاح أحد آخر 3 أوصاف في القناة نفسها.
  D2 نسبة صيغة افتتاحه في القناة بعد إضافته تتجاوز 40٪ (من 5 أفلام فأكثر).
  D3 ترتيب أقسامه هو ترتيب آخر وصفين في القناة نفسها معًا.
  D4 افتتاحه (ما قبل الفصول والمصادر) قريب من افتتاح وصف مرفوع على أي من القناتين (≥ 0.55).
  D5 فيه عبارة طويلة (≥ 7 كلمات متتالية) منقولة من وصف مرفوع، خارج الأجزاء الثابتة المشروعة:
     قسم المصادر ودرجات الروايات، والفصول بتوقيتاتها، وروابط القناة والتطبيق والوسوم، وسطر السلسلة.
وعند تعديل فلم مرفوع يُستثنى الفلم نفسه من المقارنة، ولا تُحسب T1/D1/D3 إلا على ما رُفع قبله.

كل فحص يُلحق سطرًا بسجل ops/state/title_desc_variety_log.jsonl: التاريخ، والفلم، والمفحوص،
والصيغة، والأقرب السابق ونسبة التشابه، والقرار، والصيغ المقترحة.
عند الرفض يذكر السبب والصيغ المتاحة التي تجتاز الفحص. لا مفتاح ولا متغير بيئة يتجاوزه.

الاستعمال:
  python tools/title_variety_guard.py PROJECT            # يفحص عنوان الفلم ووصفه من publish.json
  python tools/title_variety_guard.py --title "..." --desc-file F --channel history [--video-id ID]
  python tools/title_variety_guard.py --audit            # يصنّف كل السجل ويعرض توزيع الصيغ
  python tools/title_variety_guard.py --record VIDEO_ID --channel history --title "..." --desc-file F --date YYYY-MM-DD
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "ops" / "state" / "published_metadata_catalog.json"
LOG = ROOT / "ops" / "state" / "title_desc_variety_log.jsonl"

TITLE_FORMS = ("سؤال", "اقتباس_أولاً", "اسم_أولاً", "زمن_أو_مكان_أولاً", "خطّاف_ثم_تتمة", "خبرية")
OPEN_FORMS = ("اقتباس", "سؤال", "زمن_أو_مكان", "تعريف_بالموضوع", "مشهد_سردي", "خبرية")
RECENT = 3
SHARE_CAP = 0.40
SHARE_MIN_FILMS = 5
TITLE_SIM = 0.60
OPEN_SIM = 0.55
LONG_RUN = 7

_DIAC = re.compile(r"[\u064B-\u0652\u0670\u0640]")


class Blocked(SystemExit):
    def __init__(self, why: str):
        super().__init__("⛔ حارس تنوّع العناوين والأوصاف: " + why)


def norm(s: str) -> str:
    s = _DIAC.sub("", s or "")
    s = re.sub("[إأآا]", "ا", s).replace("ى", "ي").replace("ة", "ه")
    s = re.sub(r"[^\w\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def _grams(s: str, n: int = 3) -> set:
    s = norm(s).replace(" ", "_")
    return {s[i:i + n] for i in range(max(0, len(s) - n + 1))}


def sim(a: str, b: str) -> float:
    A, B = _grams(a), _grams(b)
    return len(A & B) / len(A | B) if A and B else 0.0


# ---------------------------------------------------------------- التصنيف
def classify_title(t: str) -> str:
    s = (t or "").strip()
    if s.startswith(("«", '"', "“")):
        return "اقتباس_أولاً"
    if s.endswith(("؟", "?")):
        return "سؤال"
    m = re.search(r"[؟?]", s)
    first_word = norm(s).split()[:1]
    if m and len(s[m.end():].strip()) <= 45 and first_word and first_word[0] in _QUESTION_START:
        return "سؤال"
    # عقد الطابور (Q4) يمنع علامات الترقيم، فكان السؤال بلا «؟» يُعدّ خبراً، ولا يبقى عنوان يقبله الحارسان معاً بعد ثلاثة
    # أفلام بصيغ مختلفة (الهرمزان 2026-12-23). هذه الأدوات لا تفتتح إلا سؤالاً
    if first_word and first_word[0] in {"هل", "كيف", "لماذا"}:
        return "سؤال"
    m = _SEP.search(s)
    if m and 0 < len(s[:m.start()].split()) <= 6 and "«" not in s[:m.start()]:
        head = norm(s[:m.start()]).split()
        if _is_time_place_head(head):
            return "زمن_أو_مكان_أولاً"
        return "اسم_أولاً"
    first = norm(s).split()[:1]
    # «علي» اسمٌ لا حرف جر: التطبيع يسوّي الياء بالألف المقصورة فعُدّ «علي بن أبي طالب…» زمناً أو مكاناً (خيبر 2026-12-22)
    named = re.sub("[\u064b-\u0652]", "", s).split()[:1] in (["علي"], ["عليّ"])
    if named:
        return "اسم_أولاً"
    if first and (first[0] in _TIME_PLACE_START or re.match(r"^\d", first[0])):
        return "زمن_أو_مكان_أولاً"
    if "…" in s or "..." in s or " | " in s:
        return "خطّاف_ثم_تتمة"
    return "خبرية"


_SEP = re.compile(r"[:：|—–]")
_PLACES = {"حطين", "بدر", "اليس", "قراقر", "عسفان", "دمشق", "تبوك", "خيبر", "مكة", "مكه", "الشام", "العراق"}
_TIME_WORDS = {"يوم", "سنه", "عام", "صيف", "شتاء", "ليله", "في", "عند", "قبل", "بعد", "رمضان", "صباح"}


def _is_time_place_head(words: list[str]) -> bool:
    """رأس العنوان قبل الفاصل زمن أو مكان: يبدأ بظرف أو سنة، أو هو اسم مكان معروف."""
    if not words:
        return False
    if words[0] in _TIME_WORDS or re.match(r"^\d", words[0]):
        return True
    core = [w[1:] if w.startswith("و") and len(w) > 3 else w for w in words]
    return bool(core) and all(w in _PLACES or w == "و" for w in core)


_QUESTION_START = {"هل", "كيف", "لماذا", "لما", "من", "ما", "ماذا", "اين", "متي", "كم", "اي"}
_TIME_PLACE_START = {"في", "يوم", "سنه", "عام", "عند", "علي", "قبل", "بعد", "صيف", "شتاء", "ليله",
                     "شمال", "جنوب", "شرق", "غرب", "ابان", "حين", "منذ", "رمضان", "صباح", "مساء"}

_PAST_START = re.compile(r"^(و|ف)?(خرج|جاء|كتب|مات|قاتل|رفض|دعا|سال|سالوا|وقف|راي|راي|قال|سار|عبر|فتح|بدا|انطلق|حاصر|اجتمع|سقط|ارسل|طلب|انتظر|دخل|عاد|لقي|لقي|لقي)")


def _first_paragraph(desc: str) -> str:
    for p in re.split(r"\n\s*\n", desc or ""):
        if p.strip():
            return p.strip()
    return ""


def classify_opening(desc: str) -> str:
    p = _first_paragraph(desc)
    first_line = p.split("\n", 1)[0].strip()
    if first_line.startswith(("«", '"', "“")):
        return "اقتباس"
    first_sentence = re.split(r"[.؟!]", p, maxsplit=1)
    if "؟" in p[:220] and (p.find("؟") < (p.find(".") if "." in p else 10**6)):
        return "سؤال"
    n = norm(first_line)
    w = n.split()
    if w and (w[0] in _TIME_PLACE_START or re.match(r"^\d", w[0]) or w[0] in {"اب", "ايلول", "اغسطس"}):
        return "زمن_أو_مكان"
    head = re.split(r"[:：]", first_line, maxsplit=1)
    if len(head) == 2 and 0 < len(head[0].split()) <= 6:
        return "تعريف_بالموضوع"
    if w and _PAST_START.match(w[0]):
        return "مشهد_سردي"
    return "خبرية"


_CHAP = re.compile(r"(?m)^\s*\(?\d{1,2}:\d\d(?::\d\d)?\)?\s+\S")
_SRC_HEAD = re.compile(r"(المصادر|مراجع|مواضع النقل|الكتب التي رجعنا|من أين أخذنا|أصول الخبر|الكتب التي)")
_GRADE_HEAD = re.compile(r"(درجة|الدرجات|ما ثبت|ما يصح|ميزان الأخبار|قوّة الروايات|قوة الروايات|في الروايات|بين مؤرّخي|أخبار القادسية|ما في الصحيحين|أخطاءٌ شائعة|عن الأعداد|ما رواه الإخباريون)")


def structure(desc: str) -> str:
    """ترتيب أقسام الوصف: ف=الفصول، م=المصادر، د=درجة الروايات، ب=قائمة محاور بلا توقيت."""
    marks = []
    lines = (desc or "").split("\n")
    pos = 0
    seen = set()
    for line in lines:
        s = line.strip()
        if "ف" not in seen and _CHAP.match(line):
            marks.append((pos, "ف")); seen.add("ف")
        if "م" not in seen and len(s) < 60 and _SRC_HEAD.search(s) and (s.endswith(":") or len(s) < 30):
            marks.append((pos, "م")); seen.add("م")
        if "د" not in seen and _GRADE_HEAD.search(s) and len(s) < 400 and not s.startswith(("•", "-", "١", "1")):
            marks.append((pos, "د")); seen.add("د")
        pos += len(line) + 1
    return "-".join(k for _, k in sorted(marks)) or "بلا_أقسام"


# ---------------------------------------------------------------- الأجزاء الثابتة في الوصف
_GRADE_WORDS = re.compile(r"(إسناد|اسناد|درجة|الدرجة|ما ثبت|ما يصح|يُروى|يروى|الروايات|المصادر|مصدر|محقق|المحققين|المحقّقين)")
_FIXED_LINE = re.compile(
    r"^\s*(\(?\d{1,2}:\d\d|#|https?://|📖|قناتنا الأخرى|شاهد أيضاً|شاهد أيضًا|الحلقة (السابقة|التالية|القادمة)|"
    r"ومن حلقات|ومن اليرموك|وقبلها بسنوات|الصورة الكاملة|القصة الكاملة|«أخت|الحلقة .{1,12} من سلسلة)")


def variable_text(desc: str) -> str:
    """نص الوصف بلا الأجزاء الثابتة المشروعة: المصادر ودرجاتها، والفصول، والروابط والوسوم."""
    out, in_sources = [], False
    for line in (desc or "").split("\n"):
        s = line.strip()
        if _FIXED_LINE.match(line) or "http" in s or "youtu" in s:
            continue
        if s and len(s) < 60 and (_SRC_HEAD.search(s) or _GRADE_HEAD.search(s)) and not s.startswith(("•", "-")):
            in_sources = True
            continue
        if in_sources:
            # ينتهي قسم المصادر عند سطر فارغ يتبعه قسم آخر غير مصدري، ونعدّ سطور المصادر نفسها ثابتة
            if not s:
                in_sources = False
            continue
        if s.startswith(("•", "-", "▫️", "١", "٢", "٣", "١.", "*")):
            continue
        if _GRADE_WORDS.search(s):
            continue  # فقرات درجة الروايات ومنهج الحكم عليها: جزء ثابت مشروع لا يُعاد صوغه
        out.append(s)
    return "\n".join(out)


def opening_text(desc: str) -> str:
    """الافتتاح: النص قبل أول فصل أو قسم مصادر."""
    lines = []
    for line in (desc or "").split("\n"):
        s = line.strip()
        if _CHAP.match(line) or (s and len(s) < 60 and (_SRC_HEAD.search(s) or s.startswith("⏱"))):
            break
        lines.append(line)
    return "\n".join(lines).strip()


def longest_shared_run(a: str, b: str) -> tuple[int, str]:
    A, B = norm(a).split(), norm(b).split()
    if not A or not B:
        return 0, ""
    prev = [0] * (len(B) + 1)
    best, end = 0, 0
    for i in range(1, len(A) + 1):
        cur = [0] * (len(B) + 1)
        for j in range(1, len(B) + 1):
            if A[i - 1] == B[j - 1]:
                cur[j] = prev[j - 1] + 1
                if cur[j] > best:
                    best, end = cur[j], i
        prev = cur
    return best, " ".join(A[end - best:end])


# ---------------------------------------------------------------- السجل
def load_catalog(path: Path = CATALOG) -> list[dict]:
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))["films"]


def _channel_films(catalog: list[dict], channel: str, exclude: str | None) -> list[dict]:
    fs = [f for f in catalog if f.get("channel") == channel and f.get("video_id") != exclude]
    return sorted(fs, key=lambda f: (f.get("upload_date") or "", f.get("video_id") or ""))


def _before(films: list[dict], video_id: str | None, catalog: list[dict]) -> list[dict]:
    """عند تعديل فلم مرفوع: ما رُفع قبله فقط."""
    if not video_id:
        return films
    me = next((f for f in catalog if f.get("video_id") == video_id), None)
    if not me:
        return films
    key = (me.get("upload_date") or "", me.get("video_id") or "")
    return [f for f in films if (f.get("upload_date") or "", f.get("video_id") or "") < key]


def log_line(entry: dict, path: Path = LOG) -> None:
    entry = {"at": dt.datetime.now().astimezone().isoformat(timespec="seconds"), **entry}
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- الفحص
def _share_ok(forms: list[str], form: str) -> bool:
    n = len(forms) + 1
    if n < SHARE_MIN_FILMS:
        return True
    return (forms.count(form) + 1) / n <= SHARE_CAP + 1e-9


def check_title(title: str, channel: str, catalog: list[dict], video_id: str | None = None) -> dict:
    form = classify_title(title)
    ch = _channel_films(catalog, channel, video_id)
    prev = _before(ch, video_id, catalog)
    reasons = []
    recent = [classify_title(f["title"]) for f in prev[-RECENT:]]
    if form in recent:
        reasons.append("T1 صيغة «%s» استُعملت في آخر %d أفلام للقناة" % (form, RECENT))
    forms_all = [classify_title(f["title"]) for f in ch]
    if not _share_ok(forms_all, form):
        reasons.append("T2 صيغة «%s» ستتجاوز %d٪ من عناوين القناة" % (form, int(SHARE_CAP * 100)))
    best, best_sim = None, 0.0
    for f in catalog:
        if f.get("video_id") == video_id:
            continue
        cands = [f.get("title", "")] + list(f.get("alt_titles") or [])
        for c in cands:
            s = sim(title, c)
            if s > best_sim:
                best, best_sim = (f, c), s
    if best and best_sim >= TITLE_SIM:
        reasons.append("T3 قريب نصيًا (%.2f) من عنوان مرفوع: «%s»" % (best_sim, best[1]))
    allowed = [g for g in TITLE_FORMS if g not in recent and _share_ok(forms_all, g)]
    return {"kind": "title", "form": form, "ok": not reasons, "reasons": reasons,
            "closest": best[1] if best else None, "closest_id": best[0].get("video_id") if best else None,
            "similarity": round(best_sim, 3), "suggested_forms": allowed}


def check_description(desc: str, channel: str, catalog: list[dict], video_id: str | None = None) -> dict:
    form = classify_opening(desc)
    st = structure(desc)
    ch = _channel_films(catalog, channel, video_id)
    prev = _before(ch, video_id, catalog)
    reasons = []
    recent = [classify_opening(f.get("description", "")) for f in prev[-RECENT:]]
    if form in recent:
        reasons.append("D1 افتتاح بصيغة «%s» استُعمل في آخر %d أوصاف للقناة" % (form, RECENT))
    forms_all = [classify_opening(f.get("description", "")) for f in ch]
    if not _share_ok(forms_all, form):
        reasons.append("D2 صيغة الافتتاح «%s» ستتجاوز %d٪ من أوصاف القناة" % (form, int(SHARE_CAP * 100)))
    last2 = [structure(f.get("description", "")) for f in prev[-2:]]
    if len(last2) == 2 and last2[0] == last2[1] == st:
        reasons.append("D3 ترتيب الأقسام «%s» هو ترتيب آخر وصفين معًا" % st)
    op = opening_text(desc)
    best, best_sim = None, 0.0
    for f in catalog:
        if f.get("video_id") == video_id:
            continue
        s = sim(op, opening_text(f.get("description", "")))
        if s > best_sim:
            best, best_sim = f, s
    if best and best_sim >= OPEN_SIM:
        reasons.append("D4 الافتتاح قريب (%.2f) من افتتاح وصف مرفوع: %s" % (best_sim, best.get("title", "")[:60]))
    var = variable_text(desc)
    run_best, run_txt, run_f = 0, "", None
    for f in catalog:
        if f.get("video_id") == video_id:
            continue
        n, txt = longest_shared_run(var, variable_text(f.get("description", "")))
        if n > run_best:
            run_best, run_txt, run_f = n, txt, f
    if run_best >= LONG_RUN:
        reasons.append("D5 عبارة طويلة (%d كلمات) مكررة من وصف مرفوع (%s): «%s»" % (
            run_best, run_f.get("video_id"), run_txt))
    allowed = [g for g in OPEN_FORMS if g not in recent and _share_ok(forms_all, g)]
    return {"kind": "description", "form": form, "structure": st, "ok": not reasons, "reasons": reasons,
            "closest": best.get("title") if best else None, "closest_id": best.get("video_id") if best else None,
            "similarity": round(best_sim, 3), "longest_shared_run": run_best, "suggested_forms": allowed}


def project_meta(proj: Path) -> tuple[str, str, str, str | None]:
    pub = json.loads((proj / "publish.json").read_text(encoding="utf-8")) if (proj / "publish.json").exists() else {}
    plan = json.loads((proj / "film_plan.json").read_text(encoding="utf-8")) if (proj / "film_plan.json").exists() else {}
    film = pub.get("film") or {}
    title = film.get("title") or pub.get("title") or plan.get("title") or ""
    desc = film.get("description") or pub.get("description") or ""
    channel = pub.get("channel") or plan.get("channel") or "history"
    if channel not in ("history", "hikayat"):
        channel = "history"
    return title, desc, channel, pub.get("video_id") or film.get("video_id")


def _is_temp_project(proj: Path) -> bool:
    import tempfile
    try:
        Path(proj).resolve().relative_to(Path(tempfile.gettempdir()).resolve())
        return True
    except ValueError:
        return False


def run_project(proj: Path, catalog_path: Path = CATALOG, log_path: Path = LOG, write_log: bool = True) -> list[dict]:
    title, desc, channel, vid = project_meta(proj)
    cat = load_catalog(catalog_path)
    res = []
    if title:
        res.append(check_title(title, channel, cat, vid))
    if desc and not (proj / "reels.json").exists() and not json.loads((proj / "publish.json").read_text(encoding="utf-8")).get("reels_only"):
        res.append(check_description(desc, channel, cat, vid))
    # مشاريع الاختبار المؤقتة (مجلدات tempfile) لا تُسجَّل في السجل الدائم حتى لا تختلط بفحوص الأفلام الحقيقية
    if write_log and _is_temp_project(proj):
        write_log = False
    for r in res:
        if write_log:
            log_line({"film": proj.name, "video_id": vid, "channel": channel, "kind": r["kind"],
                      "checked": title if r["kind"] == "title" else opening_text(desc)[:300],
                      "form": r["form"], "closest": r["closest"], "similarity": r["similarity"],
                      "decision": "قبول" if r["ok"] else "رفض", "reasons": r["reasons"],
                      "suggested_forms": r["suggested_forms"]}, log_path)
    return res


def report(res: list[dict]) -> int:
    bad = 0
    for r in res:
        label = "العنوان" if r["kind"] == "title" else "الوصف"
        if r["ok"]:
            print("✅ %s: الصيغة «%s»%s" % (label, r["form"], (" — الترتيب " + r["structure"]) if r["kind"] == "description" else ""))
        else:
            bad += 1
            print("⛔ %s: الصيغة «%s»" % (label, r["form"]))
            for x in r["reasons"]:
                print("   - " + x)
            print("   الصيغ المتاحة الآن: " + "، ".join(r["suggested_forms"]))
    return 1 if bad else 0


def record(video_id: str, channel: str, title: str, desc: str, date: str, catalog_path: Path = CATALOG) -> None:
    data = json.loads(catalog_path.read_text(encoding="utf-8")) if catalog_path.exists() else {"films": []}
    data["films"] = [f for f in data["films"] if f.get("video_id") != video_id] + [
        {"video_id": video_id, "channel": channel, "title": title, "description": desc, "upload_date": date, "kind": "film"}]
    data["updated"] = dt.date.today().isoformat()
    catalog_path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", nargs="?")
    ap.add_argument("--title")
    ap.add_argument("--desc-file")
    ap.add_argument("--channel", default="history")
    ap.add_argument("--video-id")
    ap.add_argument("--audit", action="store_true")
    ap.add_argument("--record")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--no-log", action="store_true")
    a = ap.parse_args(argv)
    cat = load_catalog()
    if a.audit:
        from collections import Counter
        for chn in ("history", "hikayat"):
            fs = _channel_films(cat, chn, None)
            print("==", chn, len(fs))
            print("  العناوين:", dict(Counter(classify_title(f["title"]) for f in fs)))
            print("  افتتاح الأوصاف:", dict(Counter(classify_opening(f.get("description", "")) for f in fs)))
            for f in fs:
                print("   ", f["upload_date"], f["video_id"], classify_title(f["title"]), "|",
                      classify_opening(f.get("description", "")), structure(f.get("description", "")), "|", f["title"])
        return 0
    if a.record:
        desc = Path(a.desc_file).read_text(encoding="utf-8") if a.desc_file else ""
        record(a.record, a.channel, a.title or "", desc, a.date)
        print("✅ سُجّل", a.record)
        return 0
    if a.title or a.desc_file:
        res = []
        if a.title:
            res.append(check_title(a.title, a.channel, cat, a.video_id))
        if a.desc_file:
            res.append(check_description(Path(a.desc_file).read_text(encoding="utf-8"), a.channel, cat, a.video_id))
        if not a.no_log:
            for r in res:
                log_line({"film": a.video_id or "(مرشح)", "video_id": a.video_id, "channel": a.channel, "kind": r["kind"],
                          "checked": a.title if r["kind"] == "title" else opening_text(Path(a.desc_file).read_text(encoding="utf-8"))[:300],
                          "form": r["form"], "closest": r["closest"], "similarity": r["similarity"],
                          "decision": "قبول" if r["ok"] else "رفض", "reasons": r["reasons"],
                          "suggested_forms": r["suggested_forms"]})
        return report(res)
    if not a.project:
        ap.print_help()
        return 2
    return report(run_project(Path(a.project), write_log=not a.no_log))


if __name__ == "__main__":
    sys.exit(main())
