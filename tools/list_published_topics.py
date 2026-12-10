# -*- coding: utf-8 -*-
"""جرد كل فيديو على القنوات التي يملكها التفويض، ثم العامّ من قناة الحكايات إن غابت.

يُشغَّل في أكشنز بسرّ YT_OAUTH_JSON. لا يطبع السرّ ولا وصف الفيديو.
المخرج: معرّف، عنوان، نوع (قصير ≤ 180 ث أو طويل)، مشاهدات، تاريخ النشر، الخصوصية.
الاستعمال: python tools/list_published_topics.py <out.json>
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

SHORT_MAX = 180
# قناة الحكايات: إن لم تكن ضمن قنوات التفويض تُقرأ رفعاتها العامّة فقط
EXTRA_PUBLIC = ("UC7owFa1Z0P8vv5tSzhRYfPw",)


def seconds(iso: str) -> int:
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return ((d * 24 + h) * 60 + mi) * 60 + s


def client():
    c = json.loads(os.environ["YT_OAUTH_JSON"])
    cred = Credentials(
        None,
        refresh_token=c["refresh_token"],
        client_id=c["client_id"],
        client_secret=c["client_secret"],
        token_uri="https://oauth2.googleapis.com/token",
    )
    return build("youtube", "v3", credentials=cred, cache_discovery=False)


def pages(req):
    items, tok = [], None
    while True:
        r = req(pageToken=tok).execute()
        items += r.get("items", [])
        tok = r.get("nextPageToken")
        if not tok:
            return items


def owned(yt):
    return pages(lambda pageToken=None: yt.channels().list(
        part="contentDetails,snippet", mine=True, maxResults=50, pageToken=pageToken))


def public_channel(yt, channel_id):
    r = yt.channels().list(part="contentDetails,snippet", id=channel_id).execute()
    return r.get("items") or []


def video_rows(yt, playlist_id, channel_id, channel_title, scope):
    ids = []
    for it in pages(lambda pageToken=None: yt.playlistItems().list(
            part="contentDetails", playlistId=playlist_id, maxResults=50, pageToken=pageToken)):
        vid = (it.get("contentDetails") or {}).get("videoId")
        if vid:
            ids.append(vid)
    ids = list(dict.fromkeys(ids))
    rows = []
    for i in range(0, len(ids), 50):
        got = yt.videos().list(
            part="snippet,contentDetails,statistics,status", id=",".join(ids[i:i + 50])).execute()
        for v in got.get("items", []):
            st = v.get("status") or {}
            sn = v.get("snippet") or {}
            stat = v.get("statistics") or {}
            sec = seconds((v.get("contentDetails") or {}).get("duration"))
            rows.append({
                "id": v["id"],
                "title": sn.get("title") or "",
                "type": "short" if sec and sec <= SHORT_MAX else "long",
                "seconds": sec,
                "views": int(stat.get("viewCount") or 0),
                "published": sn.get("publishedAt") or "",
                "privacy": st.get("privacyStatus") or "",
                "publishAt": (st.get("publishAt") or "").replace(".000", "") or None,
                "channel_id": channel_id,
                "channel_title": channel_title,
                "scope": scope,
            })
    return rows


def main(out: str) -> None:
    yt = client()
    notes = []
    channels = []
    videos = []
    seen = set()
    for ch in owned(yt):
        cid = ch["id"]
        title = ch["snippet"]["title"]
        up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
        rows = video_rows(yt, up, cid, title, "owned")
        channels.append({"id": cid, "title": title, "scope": "owned", "count": len(rows)})
        for row in rows:
            if row["id"] not in seen:
                seen.add(row["id"])
                videos.append(row)
        print("قناة مملوكة:", cid, "|", len(rows), flush=True)
    owned_ids = {c["id"] for c in channels}
    for cid in EXTRA_PUBLIC:
        if cid in owned_ids:
            continue
        got = public_channel(yt, cid)
        if not got:
            notes.append("تعذّرت قراءة القناة " + cid)
            continue
        ch = got[0]
        up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
        title = ch["snippet"]["title"]
        try:
            rows = video_rows(yt, up, cid, title, "public_only")
        except Exception as e:
            notes.append("رفع القناة %s غير مقروء: %s" % (cid, str(e)[:160]))
            continue
        notes.append("قناة %s ليست ضمن تفويض mine: العامّ فقط، والخاصّ غير ظاهر" % cid)
        channels.append({"id": cid, "title": title, "scope": "public_only", "count": len(rows)})
        for row in rows:
            if row["id"] not in seen:
                seen.add(row["id"])
                videos.append(row)
        print("قناة عامّة:", cid, "|", len(rows), flush=True)
    videos.sort(key=lambda r: (r["channel_id"], r["published"]))
    rep = {
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "rule": "short = مدة ≤ 180 ثانية (حدّ أداة الإحصاء). publishAt يعني جدولة والفيديو يبقى private حتى الموعد.",
        "channels": channels,
        "notes": notes,
        "count": len(videos),
        "videos": videos,
    }
    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("المجموع:", len(videos), flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "published_topics.json")
