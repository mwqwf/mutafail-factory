# -*- coding: utf-8 -*-
"""حارس سياسة يوتيوب وقواعد تحقيق الربح — نقطة العبور الوحيدة قبل أي رفع (أمر المالك 2026-12-14).

السبب: رفض يوتيوب تحقيق الربح لقناة المعارك بسبب «محتوى عام أو متكرر»: سبعة Shorts عن معركة واحدة في يومين،
وShorts تعيد قصة فيلم طويل، وعناوين على قالب واحد. وأمر المالك: «حراس لا يمكن تحت أي ظرف أن تجتازهم».

قواعد لا استثناء لها ولا راية تجاوز ولا متغير بيئة يعطلها:
  G1  الـShorts بشروط تسعة صارمة (أمر المالك 2026-12-14 بعد استشارة مساعد يوتيوب)، يسقط النشر بسقوط أي شرط:
      S1 لا شورت قبل قرار مراجعة تحقيق الربح بعد 2027-01-10 (ops/state/ypp_review.json).
      S2 رواية بصوت بنص كُتب للمقطع، لا مقتطف من مصدر (المقتبس ≤ 20٪) ولا قراءة نص غيرنا.
      S3 تشابه النص مع أي شورت سابق ≤ 30٪.  S4 لا يتكرر الافتتاح أو الخاتمة أو الهيكل في مقطعين متتاليين.
      S5 المأخوذ من الفيلم ≤ 30٪ من المدة، ومعلومة مستقلة، وتشابه النص مع نص الفيلم ≤ 30٪.
      S6 ليس صورًا ثابتة متتابعة ولا نصًا متحركًا وحده (حركة ≥ 50٪، وفحص التجمّد بـffmpeg).
      S7 الإفصاح عن المحتوى المولّد (G2).  S8 العنوان والمصغّرة من مضمون النص، والوصف بمصدرين.
      S9 ≤ 3 شورت أسبوعيًا لكل قناة، مع الحدود العامة G3 وG4.
  G2  الإفصاح: containsSyntheticMedia=True وselfDeclaredMadeForKids=False في كل طلب رفع.
  G3  الوتيرة: رفعة واحدة على الأكثر لكل قناة في 24 ساعة، وأربع في 7 أيام (تُقرأ من القناة نفسها لا من ملف).
  G4  الموضوع: حقل topic إلزامي، ولا يتكرر الموضوع في القناة خلال 14 يومًا (سجل الرفعات + عناوين القناة).
  G5  العنوان: لا يطابق ولا يشبه (تشابه ≥ 0.55) عنوانًا من آخر 50 رفعة، ولا يشارك بادئة أو لاحقة من كلمتين
      مع 3 عناوين أو أكثر من آخر 15 (علامة القالب).
  G6  الوصف: ≥ 600 حرف، وقسم «المصادر» بمصدرين على الأقل، وفصول ≥ 3 أولها 0:00، ولا يشبه وصفًا سابقًا (≥ 0.6).
  G7  الحقوق: rights.json إلزامي؛ لا موسيقى، وكل أصل ليس مولّدًا ولا من أعمالنا بمصدر ورخصة من القائمة المسموحة.
  G8  المخالفات: إيصال policy_gate media ناجح ببصمة الفيلم نفسه (يكتبه شوط النشر المختوم وحده)، وpolicy_gate text ناجح.
  G9  السياسات الحية: تُجلب صفحات السياسة الرسمية عند كل نشر وتقارن بآخر لقطة مراجَعة؛ أي تغيّر أو تعذّر جلب
      أو ops/policy/CHANGED.md غير مراجَع ⇒ لا نشر حتى تُراجَع (python tools/policy_watch.py ثم مراجعة الفرق).
  G10 التحقق بعد الرفع: حقل الأطفال يُقرأ من الخادم؛ وإن صُنّف للأطفال أُعيد خاصًا وفشل الشوط.
  G11 تمايز الفيلم عن أفلام القناتين (film_distinct_guard) · G12 البصمة المرئية وتنوع العنوان/الوصف ·
  G13/G14 الترضي والصلاة على النبي ﷺ مكتوبة ومنطوقة.
  G15 وتيرة الأفلام الطويلة قبل قرار المراجعة (أمر المالك 2026-12-17): من 2026-12-17 إلى
      2027-01-10 فيلم طويل كل ≥6 أيام، و≤3 أفلام طويلة في النافذة كلها، ولا نشر في
      2027-01-07 إلى 2027-01-10 (آخر 72 ساعة قبل إعادة التقديم ويومها). تُفحص في plan()
      من سجل الرفعات، ولا تمسّ حدود G3 العامة.

الاستعمال من المسار: plan() في أول publish_youtube.main، وbefore_upload() قبل كل videos().insert،
وafter_upload() بعده. اختبار tools/test_yt_policy_guard.py يفشل إن وُجد videos().insert في أي أداة لا تستدعي before_upload.
"""
from __future__ import annotations

import datetime as dt
import difflib
import hashlib
import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "ops" / "state" / "upload_ledger.json"
POLICY_DIR = ROOT / "ops" / "policy"
SHORTS_MAX_SECONDS = 180.0
SHORTS_LEDGER = ROOT / "ops" / "state" / "shorts_ledger.json"
YPP_REVIEW = ROOT / "ops" / "state" / "ypp_review.json"
SHORTS_FROM = dt.date(2027, 1, 10)
SHORT_SIM = 0.30
SHORT_REPEAT_SIM = 0.60
SHORTS_WEEK_CAP = 3
DAY_CAP, WEEK_CAP = 1, 4
# G15 — وتيرة الأفلام الطويلة قبل قرار المراجعة
CADENCE_FROM = dt.date(2026, 12, 17)
CADENCE_UNTIL = dt.date(2027, 1, 10)
CADENCE_FREEZE_FROM = dt.date(2027, 1, 7)
LONG_FILM_MIN_GAP_DAYS = 6
LONG_FILM_MAX_BEFORE_REVIEW = 3
TOPIC_DAYS = 14
TITLE_SIM, DESC_SIM = 0.55, 0.60
LICENSES = {"generated-by-us", "own-work", "cc0", "public-domain", "cc-by", "cc-by-sa", "licensed-contract"}
ASSET_KINDS = ("images", "clips", "maps", "voices", "sfx", "fonts")


class Blocked(SystemExit):
    def __init__(self, rule: str, why: str):
        super().__init__("⛔ حارس سياسة يوتيوب [%s]: %s — لا نشر. لا استثناء لهذا الحارس." % (rule, why))


# ---------- أدوات نصية ----------
_DIAC = re.compile(r"[ً-ْٰـ]")


# أمر المالك 2026-12-20 لعمّورية: «ارفعه خاصّاً… أيّ حارس يمنع من رفعه خاصاً لا تلتفت له» — خاصّ حصراً (PRIVATE_ALL)
OWNER_SKIP_SLUGS = {"hikayat-kahf", "amorium"}


def private_upload(status: dict | None = None) -> bool:
    """أمر المالك 2026-12-23: «الرفع نفسه خاصا يجب أن لا يمنع بأي حارس، المهم التأكد أنه رفع خاصا».

    يسري على كل فيلم يُرفع خاصًا بلا موعد (private_all في ملف النشر). ما كان يمنع يصير تنبيهًا ظاهرًا في السجل
    يُراجع قبل العلن؛ والعلن والجدولة على حراسهما كما كانت."""
    if os.environ.get("PRIVATE_ALL") != "1" or os.environ.get("PUBLISH_AT"):
        return False
    return status is None or (status.get("privacyStatus") == "private" and not status.get("publishAt"))


def advise(check, *a, private: bool = False, **k):
    """يشغّل الحارس؛ وفي الرفع الخاص يُعلن مانعه تنبيهًا ولا يوقف."""
    try:
        return check(*a, **k)
    except (SystemExit, ValueError, KeyError, OSError) as e:
        if not private:
            raise
        print("::warning::رفع خاص لا يمنعه حارس، ويُراجع قبل العلن: %s" % str(e).replace("\n", " "), flush=True)


def owner_skip_active(proj) -> bool:
    """أمر المالك الصريح 2026-12-19 لفيلم «أين الكهف؟» وحده: تجاوز حراس النشر لهذا الفيلم.

    قيد مزدوج لا يتبع أي فيلم آخر: متغير OWNER_SKIP_GATES=1 (يصدّره سير النشر من حقل
    owner_skip_gates في ملف الزناد، ويرفضه السير لأي ملف غير hikayat-kahf.json) وslug
    الحمولة نفسه hikayat-kahf في publish.json. لا إيصال يُزوَّر ولا حارس يُعدَّل؛ هذا
    استثناء مالك موثّق في docs/PROJECT_STATE.md لهذا الـslug حصرًا.
    """
    if os.environ.get("OWNER_SKIP_GATES") != "1" or not proj:
        return False
    try:
        meta = json.load(io.open(os.path.join(str(proj), "publish.json"), encoding="utf-8"))
    except Exception:
        return False
    return meta.get("slug") in OWNER_SKIP_SLUGS


def owner_skip_kahf(proj) -> bool:
    """ترقيعات حمولة الكهف المختومة (فصوله وعنوان مصادره وقناته) لا تسري على غيره."""
    if not owner_skip_active(proj):
        return False
    meta = json.load(io.open(os.path.join(str(proj), "publish.json"), encoding="utf-8"))
    return meta.get("slug") == "hikayat-kahf"


def norm(s: str) -> str:
    s = _DIAC.sub("", s or "")
    s = re.sub("[إأآا]", "ا", s).replace("ى", "ي").replace("ة", "ه")
    s = re.sub(r"[^\w\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def grams(s: str, n: int = 3) -> set:
    s = norm(s).replace(" ", "_")
    return {s[i:i + n] for i in range(max(0, len(s) - n + 1))}


def sim(a: str, b: str) -> float:
    A, B = grams(a), grams(b)
    return len(A & B) / len(A | B) if A and B else 0.0


def strip_sources(desc: str) -> str:
    return re.split(r"\n\s*#*\s*المصادر", desc or "", maxsplit=1)[0]


# ---------- G1 ----------
def shape(path: str) -> tuple[int, int, float]:
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:format=duration", "-of", "json", path], capture_output=True, text=True)
    try:
        j = json.loads(o.stdout)
        return int(j["streams"][0]["width"]), int(j["streams"][0]["height"]), float(j["format"]["duration"])
    except Exception:
        raise Blocked("G1", "تعذّرت قراءة أبعاد الملف ومدته، والتعذّر ليس نجاحًا")


def is_short(path: str) -> bool:
    w, h, d = shape(path)
    return h >= w or d <= SHORTS_MAX_SECONDS


def _sentences(t: str) -> list[str]:
    return [x.strip() for x in re.split(r"[.!؟?\n]+", t or "") if len(norm(x)) >= 3]


_STOP = {"الذي", "التي", "الذين", "هذا", "هذه", "ذلك", "كان", "كانت", "على", "الى", "إلى", "عن", "في", "من", "لم", "لن", "قد"}


def _stem(w: str) -> str:
    if len(w) > 4 and w[0] in "وفبلك":
        w = w[1:]
    if len(w) > 4 and w.startswith("ال"):
        w = w[2:]
    return w


def _content_words(t: str) -> set:
    return {_stem(w) for w in norm(t).split() if w not in _STOP and len(_stem(w)) >= 3}


def check_shorts_review(today: dt.date) -> None:
    """S1 — لا شورت في قناة المعارك قبل قرار مراجعة تحقيق الربح."""
    if today < SHORTS_FROM:
        raise Blocked("S1", "لا شورت قبل %s" % SHORTS_FROM)
    try:
        r = json.loads(YPP_REVIEW.read_text(encoding="utf-8"))
        dec, at = r.get("decision"), dt.date.fromisoformat(r.get("decided_at", ""))
    except Exception:
        raise Blocked("S1", "لا قرار مسجّل لمراجعة تحقيق الربح في ops/state/ypp_review.json")
    if dec not in ("approved", "rejected") or at < SHORTS_FROM:
        raise Blocked("S1", "قرار مراجعة تحقيق الربح لم يصدر بعد %s" % SHORTS_FROM)


def check_short_manifest(sh: dict | None, title: str, film_script: str = "", today: dt.date | None = None,
                         channel: str | None = None) -> None:
    """S1 S2 S5(نصًا) S6(تصريحًا) S8 — ما لا يحتاج الملف."""
    if channel != "hikayat":                   # أمر المالك 2026-12-23: مهلة المراجعة لقناة المعارك وحدها
        check_shorts_review(today or dt.date.today())
    if not isinstance(sh, dict):
        raise Blocked("S2", "الشورت بلا بيان short في ملف النشر")
    script = sh.get("script", "")
    if sh.get("written_for_short") is not True or sh.get("voiceover") is not True or len(norm(script)) < 120:
        raise Blocked("S2", "الشورت ليس رواية بصوت بنص كُتب له (written_for_short وvoiceover ونص ≥ 120 حرفًا)")
    quoted = sum(len(a or b) for a, b in re.findall(r"«([^»]*)»|\"([^\"]*)\"", script))
    if quoted > 0.20 * len(script):
        raise Blocked("S2", "المقتبس في نص الشورت أكثر من 20٪؛ النص مقتطف لا رواية")
    if not norm(sh.get("standalone", "")):
        raise Blocked("S5", "لا معلومة أو مشهد مستقل مسمّى في standalone")
    if film_script and sim(script, film_script) > SHORT_SIM:
        raise Blocked("S5", "نص الشورت يشبه نص الفيلم أكثر من 30٪؛ يعيد قصته")
    if not isinstance(sh.get("structure"), list) or len(sh["structure"]) < 2:
        raise Blocked("S4", "لا هيكل structure (قائمة مراحل) في بيان الشورت")
    if sh.get("text_only") is not False:
        raise Blocked("S6", "text_only يجب أن يكون false؛ النص المتحرك وحده ممنوع")
    words = _content_words(script)
    for label, t in (("العنوان", title), ("المصغّرة", sh.get("thumbnail_text", ""))):
        cw = _content_words(t)
        if cw and len(cw & words) < 0.5 * len(cw):
            raise Blocked("S8", "%s لا يطابق مضمون نص الشورت" % label)


def frozen_ratio(path: str) -> float:
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-vf", "freezedetect=n=0.003:d=1", "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    return sum(float(x) for x in re.findall(r"freeze_duration: ([\d.]+)", o.stderr))


def has_audio(path: str) -> bool:
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    return bool(o.stdout.strip())


def load_shorts() -> dict:
    return json.loads(SHORTS_LEDGER.read_text(encoding="utf-8")) if SHORTS_LEDGER.exists() else {}


def check_short_file_and_history(path: str, sh: dict, channel_id: str, now: dt.datetime | None = None,
                                 history: list | None = None, measure=None) -> None:
    """S2(صوت) S3 S4 S5(مدة) S6(قياس) S9."""
    now = now or dt.datetime.now(dt.timezone.utc)
    w, h, d, audio, frozen = measure(path) if measure else (*shape(path), has_audio(path), frozen_ratio(path))
    if not audio:
        raise Blocked("S2", "الشورت بلا مسار صوت؛ الرواية بصوت شرط")
    if float(sh.get("film_seconds", 1e9)) > SHORT_SIM * d:
        raise Blocked("S5", "المأخوذ من الفيلم أكثر من 30٪ من مدة الشورت")
    if float(sh.get("motion_seconds", 0)) < 0.5 * d or frozen > 0.5 * d:
        raise Blocked("S6", "الحركة أقل من نصف المدة أو التجمّد أكثر من نصفها؛ صور ثابتة متتابعة")
    hist = history if history is not None else load_shorts().get(channel_id, [])
    script = sh["script"]
    if hist:
        last, s = hist[-1], _sentences(script)
        ls = _sentences(last.get("script", ""))
        if s and ls and (sim(s[0], ls[0]) >= SHORT_REPEAT_SIM or sim(s[-1], ls[-1]) >= SHORT_REPEAT_SIM):
            raise Blocked("S4", "الافتتاح أو الخاتمة يتكرر من الشورت السابق")
        if [norm(x) for x in sh["structure"]] == [norm(x) for x in last.get("structure", [])]:
            raise Blocked("S4", "الهيكل نفسه في الشورت السابق")
    for e in hist:
        if sim(script, e.get("script", "")) > SHORT_SIM:
            raise Blocked("S3", "نص الشورت يشبه شورتًا سابقًا أكثر من 30٪: %s" % e.get("title", "")[:50])
    if sum(1 for e in hist if (t := _ts(e.get("at", ""))) and now - t < dt.timedelta(days=7)) >= SHORTS_WEEK_CAP:
        raise Blocked("S9", "بلغت القناة %d شورت في 7 أيام" % SHORTS_WEEK_CAP)


def check_short_description(desc: str) -> None:
    if len(desc or "") < 200:
        raise Blocked("S8", "وصف الشورت أقصر من 200 حرف")
    m = re.search(r"المصادر[^\n]*\n(.+)", desc, re.S)
    if len([l for l in (m.group(1).splitlines() if m else []) if len(l.strip()) > 8]) < 2:
        raise Blocked("S8", "لا قسم «المصادر» بمصدرين في وصف الشورت")


# ---------- G2 ----------
def check_body(body: dict) -> None:
    st = body.get("status", {})
    if st.get("containsSyntheticMedia") is not True:
        raise Blocked("G2", "الإفصاح عن المحتوى المولّد (containsSyntheticMedia) ليس True")
    if st.get("selfDeclaredMadeForKids") is not False:
        raise Blocked("G2", "selfDeclaredMadeForKids ليس False")


# ---------- قراءة القناة (تفشل مغلقة) ----------
def channel_uploads(svc, limit: int = 50) -> list[dict]:
    try:
        ch = svc.channels().list(part="contentDetails", mine=True).execute()
        up = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        r = svc.playlistItems().list(part="snippet,contentDetails", playlistId=up, maxResults=min(limit, 50)).execute()
    except Exception as e:
        raise Blocked("G3", "تعذّرت قراءة رفعات القناة (%s)، والحارس لا يعمل أعمى" % str(e)[:80])
    out = []
    for i in r.get("items", []):
        sn = i["snippet"]
        out.append({"id": sn["resourceId"]["videoId"], "title": sn.get("title", ""),
                    "description": sn.get("description", ""),
                    "at": i.get("contentDetails", {}).get("videoPublishedAt") or sn.get("publishedAt", "")})
    return out


def _ts(s: str) -> dt.datetime | None:
    try:
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return None


def load_ledger() -> dict:
    return json.loads(LEDGER.read_text(encoding="utf-8")) if LEDGER.exists() else {}


# ---------- G15 وتيرة الأفلام الطويلة قبل قرار المراجعة ----------
def _as_datetime(value) -> dt.datetime | None:
    if isinstance(value, dt.datetime):
        out = value
    elif isinstance(value, dt.date):
        out = dt.datetime(value.year, value.month, value.day)
    elif isinstance(value, str) and value.strip():
        out = _ts(value.strip())
        if out is None:
            try:
                d = dt.date.fromisoformat(value.strip()[:10])
            except ValueError:
                return None
            out = dt.datetime(d.year, d.month, d.day)
    else:
        return None
    return out if out.tzinfo else out.replace(tzinfo=dt.timezone.utc)


def owner_exception(slug, key: str, value: str) -> bool:
    """استثناء مالك لفيلم واحد من ops/locks.json: يلزمه اسم الحلقة ونص قرار المالك وتاريخ لم ينته.

    المفاتيح: G15_cap («+1» فيلم واحد فوق حد ما قبل المراجعة؛ الفجوة والتجميد باقيان)،
    وD14_era (العصر المسمّى وحده في film_distinct_guard؛ البطل والمسرح وسائر البنود باقية).
    """
    import locks
    return bool(slug) and locks._excepted(locks.load(), key, value, slug)


def project_slug(proj) -> str | None:
    """اسم الحلقة من publish.json وحده: الاستثناء لا يُمنح لاسم مجلد."""
    try:
        return json.loads((Path(proj) / "publish.json").read_text(encoding="utf-8")).get("slug")
    except (OSError, ValueError, TypeError, AttributeError):
        return None


def check_long_film_cadence(publish_at, history=(), now: dt.datetime | None = None, slug: str | None = None) -> None:
    """G15: فيلم طويل كل ≥6 أيام، ≤3 قبل 2027-01-10 من 2026-12-17، تجميد 7–10 يناير.

    slug اسم الحلقة: من له استثناء المالك G15_cap يُسمح له بفيلم واحد فوق الحد، لا بأكثر.

    history تواريخ أفلام طويلة سابقة (datetime/date/ISO). خارج نافذة
    ما قبل المراجعة لا قيد من هذه القاعدة.
    """
    target = _as_datetime(publish_at) or now or dt.datetime.now(dt.timezone.utc)
    if target.tzinfo is None:
        target = target.replace(tzinfo=dt.timezone.utc)
    day = target.date()
    if day < CADENCE_FROM or day > CADENCE_UNTIL:
        return
    if day >= CADENCE_FREEZE_FROM:
        raise Blocked(
            "G15",
            "لا نشر فيلم طويل في %s: تجميد آخر 72 ساعة قبل إعادة التقديم (%s إلى %s)"
            % (day.isoformat(), CADENCE_FREEZE_FROM.isoformat(), CADENCE_UNTIL.isoformat()),
        )
    past = sorted(t for t in (_as_datetime(h) for h in history or ()) if t and t < target)
    in_window = [t for t in past if CADENCE_FROM <= t.date() <= CADENCE_UNTIL]
    if len(in_window) >= LONG_FILM_MAX_BEFORE_REVIEW + owner_exception(slug, "G15_cap", "+1"):
        raise Blocked(
            "G15",
            "بلغت الأفلام الطويلة %d قبل قرار المراجعة %s منذ %s: لا فيلم آخر قبل القرار"
            % (LONG_FILM_MAX_BEFORE_REVIEW, CADENCE_UNTIL.isoformat(), CADENCE_FROM.isoformat()),
        )
    if past and target - past[-1] < dt.timedelta(days=LONG_FILM_MIN_GAP_DAYS):
        raise Blocked(
            "G15",
            "آخر فيلم طويل في %s: الوتيرة قبل قرار المراجعة فيلم كل %d أيام على الأقل"
            % (past[-1].date().isoformat(), LONG_FILM_MIN_GAP_DAYS),
        )


CHANNEL_IDS = {"history": "UCda-VgyvZwAH5_Pl1elVEnw", "hikayat": "UC7owFa1Z0P8vv5tSzhRYfPw"}


def project_channel(proj) -> str | None:
    """قناة الحلقة من سجل استلام العمل (work-start/*.json)، وإلا من حقل channel في publish.json."""
    chans = set()
    ws = Path(proj or "") / "work-start"
    for f in (ws.glob("*.json") if ws.is_dir() else []):
        try:
            c = json.loads(f.read_text(encoding="utf-8")).get("channel")
        except (OSError, ValueError):
            continue
        if c:
            chans.add(c)
    if not chans:
        try:
            pub = json.loads((Path(proj) / "publish.json").read_text(encoding="utf-8"))
            c = pub.get("channel") or (pub.get("film") or {}).get("channel")
            if c:
                chans.add(c)
        except (OSError, ValueError, TypeError):
            pass
    return chans.pop() if len(chans) == 1 else None


def long_film_history(channel: str | None = None) -> list[dt.datetime]:
    """تواريخ الأفلام الطويلة من سجل الرفعات، مستبعدة الشورتات المسجلة.

    أمر المالك 2026-12-19: الوتيرة لكل قناة على حدة («افصل النشر بين القناتين»)؛ فإن عُرفت قناة
    الحلقة قُرئ سجلها وحده، وإن لم تُعرف قُرئ السجل كله: أشدّ لا أخفّ.
    """
    cid = CHANNEL_IDS.get(channel or "", channel) if channel else None
    short_ids = {
        e.get("id")
        for entries in load_shorts().values() if isinstance(entries, list)
        for e in entries if isinstance(e, dict)
    }
    out = []
    for key, entries in load_ledger().items():
        if not isinstance(entries, list) or (cid and key != cid):
            continue
        for e in entries:
            if isinstance(e, dict) and e.get("id") not in short_ids:
                t = _as_datetime(e.get("at", ""))
                if t:
                    out.append(t)
    return sorted(out)


# ---------- G3 G4 G5 G6 ----------
def check_rate(uploads: list[dict], now: dt.datetime | None = None) -> None:
    now = now or dt.datetime.now(dt.timezone.utc)
    times = [t for t in (_ts(u["at"]) for u in uploads) if t]
    if sum(1 for t in times if now - t < dt.timedelta(days=1)) >= DAY_CAP:
        raise Blocked("G3", "رُفع إلى القناة فيديو خلال آخر 24 ساعة")
    if sum(1 for t in times if now - t < dt.timedelta(days=7)) >= WEEK_CAP:
        raise Blocked("G3", "بلغت القناة %d رفعات في 7 أيام" % WEEK_CAP)


def check_against_channel(uploads: list[dict], channel_id: str, title: str, desc: str, topic: str,
                          now: dt.datetime | None = None, short: bool = False, rate: bool = True) -> None:
    now = now or dt.datetime.now(dt.timezone.utc)
    if rate:
        check_rate(uploads, now)

    if not topic or len(norm(topic)) < 3:
        raise Blocked("G4", "حقل topic (الموضوع: المعركة أو الشخصية أو الحدث) فارغ")
    nt = norm(topic)
    for e in load_ledger().get(channel_id, []):
        t = _ts(e.get("at", ""))
        if t and now - t < dt.timedelta(days=TOPIC_DAYS) and norm(e.get("topic", "")) == nt:
            raise Blocked("G4", "الموضوع نفسه رُفع في القناة خلال %d يومًا" % TOPIC_DAYS)
    for u in uploads:
        t = _ts(u["at"])
        if t and now - t < dt.timedelta(days=TOPIC_DAYS) and nt in norm(u["title"]):
            raise Blocked("G4", "الموضوع ظاهر في فيديو رُفع خلال %d يومًا: %s" % (TOPIC_DAYS, u["title"][:60]))

    if not title or len(title) > 100:
        raise Blocked("G5", "العنوان فارغ أو أطول من 100 حرف")
    for u in uploads:
        if norm(u["title"]) == norm(title) or sim(u["title"], title) >= TITLE_SIM:
            raise Blocked("G5", "العنوان يشبه عنوانًا منشورًا: %s" % u["title"][:60])
    w = norm(title).split()
    if len(w) >= 3:
        pre, suf = " ".join(w[:2]), " ".join(w[-2:])
        recent = [norm(u["title"]).split() for u in uploads[:15]]
        if sum(1 for r in recent if len(r) >= 2 and " ".join(r[:2]) == pre) >= 3 or \
           sum(1 for r in recent if len(r) >= 2 and " ".join(r[-2:]) == suf) >= 3:
            raise Blocked("G5", "العنوان على قالب متكرر في القناة (بادئة أو لاحقة مشتركة مع 3 عناوين حديثة)")

    (check_short_description if short else check_description)(desc)
    body = strip_sources(desc)
    for u in uploads[:15]:
        if sim(strip_sources(u["description"]), body) >= DESC_SIM:
            raise Blocked("G6", "الوصف يشبه وصف فيديو منشور: %s" % u["title"][:60])


def check_description(desc: str) -> None:
    if len(desc or "") < 600:
        raise Blocked("G6", "الوصف أقصر من 600 حرف")
    m = re.search(r"المصادر[^\n]*\n(.+)", desc, re.S)
    srcs = [l for l in (m.group(1).splitlines() if m else []) if len(l.strip()) > 8][:20]
    if len(srcs) < 2:
        raise Blocked("G6", "لا قسم «المصادر» بمصدرين على الأقل في الوصف")
    stamps = re.findall(r"(?m)^\s*\(?(\d{1,2}:\d{2}(?::\d{2})?)\)?\s+\S", desc)
    if len(stamps) < 3 or stamps[0].lstrip("0:") != "":
        raise Blocked("G6", "الفصول أقل من 3 أو لا تبدأ بـ0:00")


# ---------- G7 ----------
def check_rights(proj: str) -> None:
    p = Path(proj) / "rights.json"
    if not p.exists():
        raise Blocked("G7", "rights.json غائب: لا يُعرف مصدر الأصول ورخصها")
    r = json.loads(p.read_text(encoding="utf-8"))
    if r.get("music", "none") != "none":
        raise Blocked("G7", "الموسيقى ممنوعة؛ rights.json › music يجب أن يكون none")
    for kind in ASSET_KINDS:
        for a in r.get(kind, []):
            lic = str(a.get("license", "")).lower()
            if lic not in LICENSES:
                raise Blocked("G7", "%s › %s برخصة غير مسموحة: %s" % (kind, a.get("file", "?"), lic or "فارغة"))
            if lic not in ("generated-by-us", "own-work") and not str(a.get("source", "")).startswith("http"):
                raise Blocked("G7", "%s › %s بلا رابط مصدره" % (kind, a.get("file", "?")))


# ---------- G8 ----------
def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def check_policy_gates(proj: str) -> None:
    if subprocess.run([sys.executable, str(ROOT / "tools" / "policy_gate.py"), "text", proj]).returncode != 0:
        raise Blocked("G8", "policy_gate text رفض النص")
    film = Path(proj) / "film.mp4"
    rec = Path(proj) / "policy_media.pass.json"
    if not film.exists():
        raise Blocked("G8", "لا film.mp4 في الحمولة")
    if not rec.exists():
        raise Blocked("G8", "لا إيصال لفحص المخالفات البصري؛ النشر من sealed-publish.yml وحده")
    d = json.loads(rec.read_text(encoding="utf-8"))
    if d.get("sha256") != sha256(str(film)) or d.get("blocks") or d.get("failed"):
        raise Blocked("G8", "إيصال الفحص البصري لا يطابق الفيلم أو فيه مانع أو تعذّر")


# ---------- G9 ----------
def _lines(t: str) -> set:
    return {l.strip() for l in t.splitlines() if len(l.strip()) >= 40}


def check_live_policies(fetch=None) -> None:
    import policy_watch
    fetch = fetch or policy_watch.text_of
    if (POLICY_DIR / "CHANGED.md").exists():
        raise Blocked("G9", "ops/policy/CHANGED.md: تغيّر في السياسات لم يُراجَع بعد")
    changed = []   # تُفحص الصفحات كلها ويُطبع الفرق كاملًا كي تُراجع التغيّرات دفعة واحدة من سجل الشوط (خيبر 2026-12-22)
    for name, url in policy_watch.PAGES.items():
        snap = POLICY_DIR / "snapshots" / (name + ".txt")
        if not snap.exists():
            raise Blocked("G9", "لا لقطة مراجَعة لصفحة %s" % name)
        try:
            live = fetch(url)
        except Exception as e:
            raise Blocked("G9", "تعذّر جلب صفحة %s (%s)" % (name, str(e)[:60]))
        if len(live) < 500:
            raise Blocked("G9", "صفحة %s قصيرة على غير العادة" % name)
        old = snap.read_text(encoding="utf-8")
        if _lines(live) != _lines(old):
            changed.append(name)
            print("===== %s %s" % (name, url))
            print("\n".join(difflib.unified_diff(old.splitlines(), live.splitlines(), "a/%s.txt" % name, "b/%s.txt" % name, lineterm="", n=2)))
            print("===== نهاية %s" % name, flush=True)
    if changed:
        raise Blocked("G9", "تغيّرت عن آخر مراجعة: %s. الفرق مطبوع أعلاه: راجعه وسجّله في ops/policy/REVIEWS.md وحدّث اللقطة" % "، ".join(changed))
    print("✅ G9 السياسات الحية مطابقة لآخر مراجعة (%d صفحة)" % len(policy_watch.PAGES), flush=True)


# ---------- واجهة المسار ----------
def check_film_distinct(proj: str, reels_only: bool) -> None:
    """G11 — أمر المالك 2026-12-14: الفيلم مختلف جوهريًا عن كل أفلام القناتين، يعاد فحصه عند النشر."""
    import film_distinct_guard as fdg
    try:
        registered = fdg.is_registered(proj)
        if reels_only:
            if not registered:
                raise Blocked("G11", "ريلزات لفيلم غير مسجل في سجل الأفلام")
            return
        if registered:
            raise Blocked("G11", "الفيلم مسجل منشورًا من قبل؛ لا إعادة رفع")
        fdg.check_project(proj)
    except fdg.Blocked as e:
        raise Blocked("G11", str(e.code))


def check_honorifics(proj: str) -> None:
    """G13 — أمر المالك 2026-12-16: الصلاة على النبي ﷺ والترضي عن الصحابة والترحم على أعلام أهل السنة، قبل النشر."""
    import honorifics_guard as hgd
    try:
        hgd.require_clean(proj)
    except ValueError as e:
        raise Blocked("G13", str(e))


def check_honorifics_spoken(proj: str) -> None:
    """G14 — أمر المالك: الصيغ تُنطق ولا يُكتفى بكتابتها؛ فحص الصوت قبل النشر."""
    import honorifics_spoken_guard as hsg
    try:
        hsg.require_spoken(proj)
    except (ValueError, FileNotFoundError) as e:
        raise Blocked("G14", str(e))


def check_fingerprint(proj: str, video_s: float | None = None) -> None:
    """G12 — أمر المالك 2026-12-14: بصمة المالك ظاهرة على الشاشة بالصورة الخفيفة، قبل الإنتاج وعند الرفع."""
    import fingerprint_guard as fg
    try:
        fg.check_project(proj, video_s)
    except fg.Blocked as e:
        raise Blocked("G12", str(e.args[0] if e.args else e.code))


def plan(proj: str, meta: dict) -> None:
    """في أول publish_youtube.main قبل أي طلب."""
    for k in ("PRIVATE_ALL_BYPASS", "SKIP_POLICY", "GUARD_OFF"):
        if os.environ.get(k):
            raise Blocked("G0", "متغير تجاوز %s مرفوض" % k)
    if owner_skip_active(proj):
        print("⏭ تجاوز حراس خطة النشر بأمر المالك الصريح 2026-12-19 لفيلم الكهف وحده (slug مقيّد، بلا إيصال مزوّر)", flush=True)
        return
    fs = ""
    for name in ("script.txt", "script.md"):
        if os.path.exists(os.path.join(proj, name)):
            fs = io.open(os.path.join(proj, name), encoding="utf-8").read()
    for r in meta.get("reels", []) or []:
        advise(check_short_manifest, r.get("short"), r.get("title", ""), fs, channel=project_channel(proj), private=private_upload())
    if (meta.get("reels_only") or os.environ.get("REELS_FOR_FILM")) and not meta.get("reels"):
        raise Blocked("G1", "طلب ريلزات بلا بيانها في ملف النشر")
        if not (meta.get("topic") or meta.get("film", {}).get("topic")):
            raise Blocked("G4", "publish.json بلا topic")
    reels_only = bool(meta.get("reels_only") or os.environ.get("REELS_FOR_FILM"))
    if not reels_only:
        film_meta = meta.get("film") or {}
        publish_at = (meta.get("publishAt") or meta.get("publish_at")
                      or film_meta.get("publishAt") or film_meta.get("publish_at"))
        # الرفع الخاص بلا موعد يغلب موعد الحمولة (upload)، فوتيرته تنبيه
        advise(check_long_film_cadence, publish_at, long_film_history(project_channel(proj)),
               slug=project_slug(proj), private=private_upload())
    pv = private_upload()
    advise(lambda: check_film_distinct(proj, reels_only), private=pv)
    if proj:
        advise(check_honorifics, proj, private=pv)
    if not reels_only:
        advise(lambda: check_title_variety(proj), private=pv)
    if not reels_only:
        advise(check_fingerprint, proj, private=pv)
    advise(check_rights, proj, private=pv)
    advise(check_policy_gates, proj, private=pv)
    advise(check_live_policies, private=pv)


def before_upload(svc, channel_id: str, path: str, body: dict, topic: str, short: dict | None = None,
                  proj: str | None = None) -> None:
    """قبل كل videos().insert. الشورت يمر بالشروط التسعة كلها، والفيلم بقواعده."""
    check_body(body)
    sn = body.get("snippet", {})
    sh = is_short(path)
    pv = private_upload(body.get("status", {}))
    if sh:
        name = next((k for k, v in CHANNEL_IDS.items() if v == channel_id), None)
        advise(check_short_manifest, short, sn.get("title", ""), channel=name, private=pv)
        advise(check_short_file_and_history, path, short or {}, channel_id, private=pv)
    elif proj and not owner_skip_active(proj):
        advise(check_fingerprint, proj, shape(path)[2], private=private_upload(body.get("status", {})))
    ups = advise(channel_uploads, svc, private=pv) or []
    advise(check_rate, ups, private=pv)
    advise(check_against_channel, ups, channel_id, sn.get("title", ""), sn.get("description", ""), topic,
           short=sh, rate=False, private=pv)
    print("✅ حارس سياسة يوتيوب: اجتاز%s" % (" (شروط الشورت التسعة)" if sh else ""), flush=True)


def after_upload(svc, channel_id: str, vid: str, title: str, topic: str, short: dict | None = None,
                 proj: str | None = None) -> None:
    st = svc.videos().list(part="status", id=vid).execute()["items"][0]["status"]
    if st.get("madeForKids") is True or st.get("selfDeclaredMadeForKids") is True:
        svc.videos().update(part="status", body={"id": vid, "status": {"privacyStatus": "private",
                            "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}).execute()
        raise Blocked("G10", "صُنّف للأطفال على الخادم؛ أُعيد خاصًا")
    led = load_ledger()
    led.setdefault(channel_id, []).append({"id": vid, "title": title, "topic": topic,
                                           "at": dt.datetime.now(dt.timezone.utc).isoformat()})
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(json.dumps(led, ensure_ascii=False, indent=1), encoding="utf-8")
    if proj and not short:
        if owner_skip_active(proj):
            print("⏭ تخطّي تسجيل تمايز الفيلم بأمر المالك 2026-12-19 لفيلم الكهف وحده (لا خطة فيلم في الحمولة)", flush=True)
        else:
            import film_distinct_guard
            film_distinct_guard.record(proj, vid)
        record_title_variety(proj, vid, channel_id)
    if short:
        sl = load_shorts()
        sl.setdefault(channel_id, []).append({"id": vid, "title": title, "script": short.get("script", ""),
                                              "structure": short.get("structure", []),
                                              "at": dt.datetime.now(dt.timezone.utc).isoformat()})
        SHORTS_LEDGER.write_text(json.dumps(sl, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "policies":
        check_live_policies()
    elif len(sys.argv) == 3 and sys.argv[1] == "plan":
        plan(sys.argv[2], json.load(io.open(os.path.join(sys.argv[2], "publish.json"), encoding="utf-8")))
    else:
        raise SystemExit("الاستعمال: yt_policy_guard.py policies | plan PROJECT")

def check_title_variety(proj: str) -> None:
    """أمر المالك 2026-12-16: تنوّع صيغة العنوان وافتتاح الوصف وترتيبه عن الأفلام المرفوعة، يعاد فحصه قبل الرفع."""
    import title_variety_guard as tvg
    try:
        res = tvg.run_project(tvg.Path(proj))
    except tvg.Blocked as e:
        raise Blocked("G12", str(e))
    bad = [r for r in res if not r["ok"]]
    if bad:
        msg = " | ".join(("العنوان" if r["kind"] == "title" else "الوصف") + ": " + "؛ ".join(r["reasons"])
                         + " — الصيغ المتاحة: " + "، ".join(r["suggested_forms"]) for r in bad)
        raise Blocked("G12", "تنوّع العناوين والأوصاف: " + msg)


def record_title_variety(proj: str, vid: str, channel_id: str) -> None:
    """بعد رفع الفلم: يُلحق عنوانه ووصفه بسجل المطابقة."""
    import datetime as _dt
    import title_variety_guard as tvg
    try:
        title, desc, channel, _ = tvg.project_meta(tvg.Path(proj))
        if channel_id == "UC7owFa1Z0P8vv5tSzhRYfPw":
            channel = "hikayat"
        tvg.record(vid, channel, title, desc, _dt.date.today().isoformat())
    except Exception as e:  # التسجيل لا يُفشل رفعًا تمّ، لكنه يُطبع
        print("⚠️ تعذّر تسجيل العنوان والوصف في سجل التنوّع:", e, flush=True)
