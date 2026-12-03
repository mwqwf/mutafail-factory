# -*- coding: utf-8 -*-
"""رفع ريلزات قناة الحكايات بتفويض hikayat-upload-auth-1130.

لا يُطلب نطاق youtube الكامل: التفويض منح youtube.upload وyoutube.readonly فقط
(درس 2026-12-03: publish_youtube.py بسقوط invalid_scope قبل أي رفع).
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
from pathlib import Path

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

CHANNEL = "UC7owFa1Z0P8vv5tSzhRYfPw"
PROJ = sys.argv[1] if len(sys.argv) > 1 else "proj"


def yt():
    c = json.loads(os.environ["YT_OAUTH_JSON"])
    # بلا حقل scopes: يُجدَّد بما مُنح عند الإقرار (upload + readonly).
    creds = Credentials(
        None,
        refresh_token=c["refresh_token"],
        client_id=c["client_id"],
        client_secret=c["client_secret"],
        token_uri="https://oauth2.googleapis.com/token",
    )
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def recent_uploads(svc, limit=50):
    try:
        ch = svc.channels().list(part="contentDetails", mine=True).execute()
        up = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        r = svc.playlistItems().list(
            part="snippet", playlistId=up, maxResults=min(limit, 50)
        ).execute()
        return {
            i["snippet"]["title"].strip(): i["snippet"]["resourceId"]["videoId"]
            for i in r.get("items", [])
        }
    except Exception as e:
        print("⚠️ تعذّرت قراءةُ رفعات القناة:", e, flush=True)
        return {}


def verify(svc, vid):
    r = svc.videos().list(part="status,snippet", id=vid).execute()
    item = r["items"][0]
    st = item["status"]
    if item["snippet"]["channelId"] != CHANNEL:
        raise SystemExit("⛔ رُفع إلى قناة غير الحكايات: " + item["snippet"]["channelId"])
    kids = st.get("madeForKids")
    declared = st.get("selfDeclaredMadeForKids")
    if kids is True or declared is True:
        raise SystemExit("⛔ صُنّف للأطفال على الخادم: " + json.dumps(st, ensure_ascii=False))
    if kids is None and declared is None:
        raise SystemExit("⛔ لا حقلَ أطفالٍ في الردّ أصلاً: " + json.dumps(st, ensure_ascii=False))
    synth = st.get("containsSyntheticMedia")
    print(
        "✅ تحقّق",
        vid,
        "| للأطفال=False | الخصوصية=",
        st.get("privacyStatus"),
        "| publishAt=",
        (st.get("publishAt") or "").replace(".000", "") or None,
        "| وسم الذكاء:",
        "true" if synth is True else "أُرسل ولا تُرجعه الواجهة",
        flush=True,
    )
    return st


def reschedule(svc, vid, publish_at):
    cur = svc.videos().list(part="status", id=vid).execute()["items"][0]["status"]
    if cur.get("privacyStatus") == "public":
        print("↻", vid, "عامّ سلفاً — لا جدولة", flush=True)
        return cur
    st = {"privacyStatus": "private", "publishAt": publish_at, "selfDeclaredMadeForKids": False}
    svc.videos().update(part="status", body={"id": vid, "status": st}).execute()
    got = svc.videos().list(part="status", id=vid).execute()["items"][0]["status"]
    print("🕒 أُعيدت جدولة", vid, "إلى", (got.get("publishAt") or "").replace(".000", ""), flush=True)
    return got


def upload(svc, path, meta, public_now, publish_at):
    status = {
        "privacyStatus": "public" if public_now else "private",
        "selfDeclaredMadeForKids": False,
        "containsSyntheticMedia": True,
    }
    if publish_at:
        status["publishAt"] = publish_at
    body = {
        "snippet": {
            "title": meta["title"][:100],
            "description": meta["description"][:5000],
            "tags": meta.get("tags", [])[:60],
            "categoryId": str(meta.get("categoryId", "27")),
            "defaultLanguage": "ar",
            "defaultAudioLanguage": "ar",
        },
        "status": status,
    }
    media = MediaFileUpload(str(path), chunksize=8 * 1024 * 1024, resumable=True, mimetype="video/mp4")
    req = svc.videos().insert(part="snippet,status", body=body, media_body=media)
    res, prog = None, 0
    while res is None:
        prog, res = req.next_chunk()
        if prog:
            print("  رفع %d%%" % int(prog.progress() * 100), flush=True)
    return res["id"]


def offsets():
    env = os.environ.get("REEL_OFFSETS", "0,120,240").strip()
    if not env or env == "now":
        return [0, 0, 0]
    return [int(x) for x in env.split(",") if x.strip()]


def main():
    root = Path(PROJ)
    meta = json.loads((root / "publish.json").read_text(encoding="utf-8"))
    if meta.get("channel_id") != CHANNEL or meta.get("channel") not in (None, "hikayat", CHANNEL):
        raise SystemExit("⛔ حمولة ليست لقناة الحكايات")
    sys.path.insert(0, "tools")
    import production_review

    approval = production_review.preflight(root)
    if approval.get("channel_id") != CHANNEL:
        raise SystemExit("⛔ preflight يخالف قناة الحكايات")

    svc = yt()
    mine = svc.channels().list(part="id", mine=True).execute()["items"]
    ids = [c["id"] for c in mine]
    if ids != [CHANNEL]:
        raise SystemExit("⛔ تفويض يوتيوب لقناةٍ غير قناة الحكايات (%s) — لا رفع" % ",".join(ids))
    print("✅ القناة:", CHANNEL, flush=True)

    film_id = os.environ.get("FILM_VIDEO_ID", "").strip() or "ubwBqs0JybI"
    offs = offsets()
    t0 = dt.datetime.now(dt.timezone.utc)
    existing = recent_uploads(svc)
    reels = []
    for i, r in enumerate(meta["reels"]):
        title = (r.get("title") or "").strip()
        path = root / "reels" / r["file"]
        report = production_review.read(path.with_suffix(".review.json"))
        if report.get("format") != "reel":
            raise SystemExit("⛔ نوع تقرير المراجعة يخالف ملف الرفع: " + r["file"])
        production_review.check_export(root, path, report, CHANNEL)
        off = offs[min(i, len(offs) - 1)] if offs else 0
        publish_at = None if off <= 0 else (t0 + dt.timedelta(minutes=off)).strftime("%Y-%m-%dT%H:%M:%SZ")
        public_now = publish_at is None
        if title in existing:
            vid = existing[title]
            print("↻ موجود سلفاً — لا رفع ثانٍ:", vid, flush=True)
            if publish_at:
                reschedule(svc, vid, publish_at)
            st = verify(svc, vid)
            reels.append({"id": vid, "title": title, "file": r["file"],
                          "privacyStatus": st.get("privacyStatus"),
                          "publishAt": (st.get("publishAt") or "").replace(".000", "") or None,
                          "resumed": True})
            continue
        print("↑ رفع", r["file"], "علنيًا" if public_now else ("مجدولًا " + publish_at), flush=True)
        vid = upload(svc, path, r, public_now, publish_at)
        print("✅ رُفع:", vid, "·", title[:50], flush=True)
        st = verify(svc, vid)
        reels.append({"id": vid, "title": title, "file": r["file"],
                      "privacyStatus": st.get("privacyStatus"),
                      "publishAt": (st.get("publishAt") or "").replace(".000", "") or None})

    out = {
        "slug": meta.get("slug", "am-reels-20261203"),
        "channel_id": CHANNEL,
        "film": {"id": film_id, "publishAt": None},
        "reels": reels,
        "published_at_utc": t0.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "قيد_واجهة_غير_متاح_API": (
            "حقل «فيديو مشابه» للشورت لا تتيحه YouTube Data API؛ "
            "وُضع رابط الفيلم في وصف كل ريلز، ولا يُنسب ربطٌ لم يقع. "
            "التعليق المثبت يحتاج نطاقًا غير ممنوح لهذا التفويض فلم يُنشر آليًا."
        ),
    }
    state_dir = Path("ops/state/hikayat")
    state_dir.mkdir(parents=True, exist_ok=True)
    (state_dir / "last_publish.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(json.dumps(out, ensure_ascii=False, indent=1), flush=True)


if __name__ == "__main__":
    main()
