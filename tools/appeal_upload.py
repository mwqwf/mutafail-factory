# -*- coding: utf-8 -*-
"""رفع فيديو طلب إعادة النظر غيرَ مدرج — طلب المالك 2026-12-11 («طبّق 1»).

الخطوات، وكلّ واحدة مانعة:
  1) بوّابة الاعتراض (`appeal_gate.check`) والحارس اللفظي (`lexical_guard.require_clean`) على الحمولة.
  2) حارس القناة: التفويض لقناة `channel` في الحمولة بمعرّفها في `production_review.CHANNELS`، وإلا فلا رفع.
  3) لا رفع ثانٍ: إن سجّلت `ops/state/appeal/<slug>.json` معرّفاً، أو وُجد العنوان نفسه في آخر رفعات القناة،
     يُتبنّى المعرّف ولا يُرفع ثانية (درس 2026-09-14: إعادة الشوط رفعت نسختين).
  4) الرفع خاصّاً (للأطفال: لا، وإفصاح الذكاء الاصطناعي: نعم، لأن الصوت مولَّد)، ثم تغيير الخصوصية وحدها إلى
     «غير مدرج» بخطّة `set_privacy.plan` التي تُبقي بقيّة الحقول، ثم قراءتها للتحقّق.
  ⛔ لا عامّ بحال، ولا قائمة تشغيل، ولا مصغّرة، ولا جدولة. والحالة تُكتب في `ops/state/appeal/<slug>.json`،
     و`set_privacy.py` يرفض جعل ما فيها عامّاً.

الاستعمال:  YT_OAUTH_JSON=… python tools/appeal_upload.py PROJECT
"""
from __future__ import annotations

import io
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import appeal_gate  # noqa: E402
import lexical_guard  # noqa: E402
import quota  # noqa: E402
import set_privacy  # noqa: E402
import yt_policy_guard  # noqa: E402
from production_review import CHANNELS  # noqa: E402

STATE = Path("ops") / "state" / "appeal"
TARGET = "unlisted"
WAITS = (0, 5, 10, 20)
SLEEP = time.sleep


def yt():
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    c = json.loads(os.environ["YT_OAUTH_JSON"])
    creds = Credentials(None, refresh_token=c["refresh_token"], client_id=c["client_id"],
                        client_secret=c["client_secret"], token_uri="https://oauth2.googleapis.com/token",
                        scopes=["https://www.googleapis.com/auth/youtube"])
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def state_path(slug: str) -> Path:
    return STATE / (slug + ".json")


def save_state(slug: str, record: dict) -> None:
    STATE.mkdir(parents=True, exist_ok=True)
    state_path(slug).write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")


def find_existing(svc, slug: str, title: str) -> str | None:
    """المعرّف إن رُفع الفيديو سلفاً: من الحالة أوّلاً، ثم من آخر رفعات القناة بالعنوان."""
    p = state_path(slug)
    if p.exists():
        vid = json.loads(p.read_text(encoding="utf-8")).get("video_id")
        if vid:
            return vid
    ch = svc.channels().list(part="contentDetails", mine=True).execute()
    up = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    r = svc.playlistItems().list(part="snippet", playlistId=up, maxResults=50).execute()
    quota.spend("read", "appeal")
    for item in r.get("items", []):
        if item["snippet"]["title"].strip() == title.strip():
            return item["snippet"]["resourceId"]["videoId"]
    return None


def upload_private(svc, media: Path, meta: dict) -> str:
    from googleapiclient.http import MediaFileUpload
    film = meta["film"]
    body = {
        "snippet": {
            "title": film["title"][:100],
            "description": film["description"][:5000],
            "categoryId": film.get("categoryId", "27"),
            "defaultLanguage": meta["language"],
            "defaultAudioLanguage": meta["language"],
        },
        "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False,
                   "containsSyntheticMedia": True},
    }
    # ⛔⛔ أمر المالك 2026-12-14: حارس سياسة يوتيوب على كل رفع، ومنه رفع الاستئناف
    ch_id = svc.channels().list(part="id", mine=True).execute()["items"][0]["id"]
    topic = meta.get("topic") or film.get("topic", "")
    yt_policy_guard.check_live_policies()
    yt_policy_guard.before_upload(svc, ch_id, str(media), body, topic)
    media_body = MediaFileUpload(str(media), chunksize=8 * 1024 * 1024, resumable=True, mimetype="video/mp4")
    req = svc.videos().insert(part="snippet,status", body=body, media_body=media_body)
    res = None
    while res is None:
        prog, res = req.next_chunk()
        if prog:
            print("  رفع %d%%" % int(prog.progress() * 100), flush=True)
    yt_policy_guard.after_upload(svc, ch_id, res["id"], film["title"][:100], topic)
    quota.spend("upload", "appeal " + meta["slug"])
    print("✅ رُفع خاصّاً:", res["id"], flush=True)
    return res["id"]


def make_unlisted(svc, vid: str) -> dict:
    """الخصوصية وحدها إلى «غير مدرج»، ثم قراءةٌ للتحقّق بمهلٍ متزايدة. يعيد الحالة المقروءة."""
    st = svc.videos().list(part="status", id=vid).execute()["items"][0]["status"]
    quota.spend("read", vid)
    if st.get("madeForKids") is True or st.get("selfDeclaredMadeForKids") is True:
        raise SystemExit("⛔ صُنّف للأطفال على الخادم: " + json.dumps(st))
    body, why = set_privacy.plan(st, {"privacy": TARGET})
    if body is None and not why.startswith("على الحال"):
        raise SystemExit("⛔ " + why)
    if body is not None:
        assert body["privacyStatus"] == TARGET  # ⛔ لا عامّ بحال
        svc.videos().update(part="status", body={"id": vid, "status": body}).execute()
        quota.spend("video_update", vid)
    for w in WAITS:
        SLEEP(w)
        st = svc.videos().list(part="status", id=vid).execute()["items"][0]["status"]
        quota.spend("read", vid)
        if st.get("privacyStatus") == TARGET:
            return st
    raise SystemExit("⛔ لم تُقرأ الخصوصية «غير مدرج» بعد التحديث: %s" % st.get("privacyStatus"))


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    root = Path(argv[0])
    errs = appeal_gate.check(root)
    if errs:
        for e in errs:
            print("⛔", e)
        return 1
    lexical_guard.require_clean(root)
    meta = json.loads((root / "publish.json").read_text(encoding="utf-8"))
    svc = yt()
    ch = svc.channels().list(part="id", mine=True).execute()["items"][0]["id"]
    if ch != CHANNELS[meta["channel"]]:
        raise SystemExit("⛔ التفويض لقناةٍ غير القناة المطلوبة (%s) — لا رفع" % ch)
    print("✅ القناة:", ch, flush=True)
    slug = meta["slug"]
    vid = find_existing(svc, slug, meta["film"]["title"])
    if vid:
        print("↻ مرفوع سلفاً، لا رفع ثانٍ:", vid, flush=True)
    else:
        if not quota.can("upload")[0]:
            raise SystemExit("⛔ لا تحتمل حصّة الرفع اليوم رفعاً آخر")
        vid = upload_private(svc, root / "film.mp4", meta)
    record = {"slug": slug, "video_id": vid, "title": meta["film"]["title"], "channel": meta["channel"],
              "privacy": "private", "at": time.strftime("%FT%TZ", time.gmtime())}
    save_state(slug, record)  # يُحفظ المعرّف فور الرفع، قبل أيّ خطوة قد تسقط
    st = make_unlisted(svc, vid)
    record["privacy"] = st["privacyStatus"]
    save_state(slug, record)
    print("✅ غير مدرج: https://youtu.be/%s" % vid, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
