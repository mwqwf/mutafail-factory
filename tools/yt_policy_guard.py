# -*- coding: utf-8 -*-
"""حارس سياسة يوتيوب وقواعد تحقيق الربح — نقطة العبور الوحيدة قبل أي رفع (أمر المالك 2026-12-14).

السبب: رفض يوتيوب تحقيق الربح لقناة المعارك بسبب «محتوى عام أو متكرر»: سبعة Shorts عن معركة واحدة في يومين،
وShorts تعيد قصة فيلم طويل، وعناوين على قالب واحد. وأمر المالك: «حراس لا يمكن تحت أي ظرف أن تجتازهم».

قواعد لا استثناء لها ولا راية تجاوز ولا متغير بيئة يعطلها:
  G1  لا Shorts: لا يُرفع ملف عمودي أو مربع أو مدته ≤ 180 ث، ولا حمولة فيها ريلزات أو reels_only.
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

الاستعمال من المسار: plan() في أول publish_youtube.main، وbefore_upload() قبل كل videos().insert،
وafter_upload() بعده. اختبار tools/test_yt_policy_guard.py يفشل إن وُجد videos().insert في أي أداة لا تستدعي before_upload.
"""
from __future__ import annotations

import datetime as dt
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
DAY_CAP, WEEK_CAP = 1, 4
TOPIC_DAYS = 14
TITLE_SIM, DESC_SIM = 0.55, 0.60
LICENSES = {"generated-by-us", "own-work", "cc0", "public-domain", "cc-by", "cc-by-sa", "licensed-contract"}
ASSET_KINDS = ("images", "clips", "maps", "voices", "sfx", "fonts")


class Blocked(SystemExit):
    def __init__(self, rule: str, why: str):
        super().__init__("⛔ حارس سياسة يوتيوب [%s]: %s — لا نشر. لا استثناء لهذا الحارس." % (rule, why))


# ---------- أدوات نصية ----------
_DIAC = re.compile(r"[ً-ْٰـ]")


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


def check_not_short(path: str) -> None:
    w, h, d = shape(path)
    if h >= w or d <= SHORTS_MAX_SECONDS:
        raise Blocked("G1", "الملف يُصنَّف Shorts (%dx%d · %.0f ث). الـShorts موقوفة بأمر المالك 2026-12-14" % (w, h, d))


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


# ---------- G3 G4 G5 G6 ----------
def check_against_channel(uploads: list[dict], channel_id: str, title: str, desc: str, topic: str,
                          now: dt.datetime | None = None) -> None:
    now = now or dt.datetime.now(dt.timezone.utc)
    times = [t for t in (_ts(u["at"]) for u in uploads) if t]
    if sum(1 for t in times if now - t < dt.timedelta(days=1)) >= DAY_CAP:
        raise Blocked("G3", "رُفع إلى القناة فيديو خلال آخر 24 ساعة")
    if sum(1 for t in times if now - t < dt.timedelta(days=7)) >= WEEK_CAP:
        raise Blocked("G3", "بلغت القناة %d رفعات في 7 أيام" % WEEK_CAP)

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

    check_description(desc)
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
        if _lines(live) != _lines(snap.read_text(encoding="utf-8")):
            raise Blocked("G9", "صفحة %s تغيّرت عن آخر مراجعة: شغّل policy_watch وراجع الفرق" % name)
    print("✅ G9 السياسات الحية مطابقة لآخر مراجعة (%d صفحة)" % len(policy_watch.PAGES), flush=True)


# ---------- واجهة المسار ----------
def plan(proj: str, meta: dict) -> None:
    """في أول publish_youtube.main قبل أي طلب."""
    for k in ("PRIVATE_ALL_BYPASS", "SKIP_POLICY", "GUARD_OFF"):
        if os.environ.get(k):
            raise Blocked("G0", "متغير تجاوز %s مرفوض" % k)
    if meta.get("reels") or meta.get("reels_only") or os.environ.get("REELS_FOR_FILM"):
        raise Blocked("G1", "الحمولة فيها ريلزات؛ الـShorts موقوفة بأمر المالك 2026-12-14")
    if not (meta.get("topic") or meta.get("film", {}).get("topic")):
        raise Blocked("G4", "publish.json بلا topic")
    check_rights(proj)
    check_policy_gates(proj)
    check_live_policies()


def before_upload(svc, channel_id: str, path: str, body: dict, topic: str) -> None:
    """قبل كل videos().insert."""
    check_body(body)
    check_not_short(path)
    sn = body.get("snippet", {})
    check_against_channel(channel_uploads(svc), channel_id, sn.get("title", ""), sn.get("description", ""), topic)
    print("✅ حارس سياسة يوتيوب G1–G6: اجتاز", flush=True)


def after_upload(svc, channel_id: str, vid: str, title: str, topic: str) -> None:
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


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "policies":
        check_live_policies()
    elif len(sys.argv) == 3 and sys.argv[1] == "plan":
        plan(sys.argv[2], json.load(io.open(os.path.join(sys.argv[2], "publish.json"), encoding="utf-8")))
    else:
        raise SystemExit("الاستعمال: yt_policy_guard.py policies | plan PROJECT")
