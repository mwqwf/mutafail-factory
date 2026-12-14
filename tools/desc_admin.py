# -*- coding: utf-8 -*-
"""أوصاف الأفلام الطويلة في قناة المعارك: قراءةٌ ثم استبدالٌ محروس.

الاستعمال: python tools/desc_admin.py ops/desc/<ملف>.json
  {"mode": "dump"}  ← يطبع وصف كل فيديو طويلٍ عامّ (JSON سطراً سطراً) في سجلّ الشوط
  {"mode": "apply", "items": {"<videoId>": {"old_sha": "<sha256 الوصف الحالي>", "description": "..."}}}
⛔ لا يُستبدل وصفٌ تغيّر منذ قراءته (old_sha)، ولا يمسّ العنوان ولا الوسوم ولا المصغّرة ولا الخصوصيّة.
"""
import hashlib, io, json, os, re, sys, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

CMD = json.load(io.open(sys.argv[1], encoding="utf-8"))
c = json.loads(os.environ["YT_OAUTH_JSON"])
svc = build("youtube", "v3", credentials=Credentials(
    None, refresh_token=c["refresh_token"], client_id=c["client_id"],
    client_secret=c["client_secret"], token_uri="https://oauth2.googleapis.com/token",
    scopes=["https://www.googleapis.com/auth/youtube"]), cache_discovery=False)
EXPECTED = "UCda-VgyvZwAH5_Pl1elVEnw"
ch = svc.channels().list(part="id,contentDetails", mine=True).execute()["items"][0]
if ch["id"] != EXPECTED:
    raise SystemExit("⛔ تفويضٌ لقناةٍ أخرى: " + ch["id"])
sha = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()

def secs(d):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    if not m: return 0
    dd, h, mi, s = (int(x or 0) for x in m.groups())
    return dd*86400 + h*3600 + mi*60 + s

if CMD.get("mode") == "dump":
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, tok = [], None
    while True:
        r = svc.playlistItems().list(part="contentDetails", playlistId=up, maxResults=50, pageToken=tok).execute()
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        tok = r.get("nextPageToken")
        if not tok: break
    for k in range(0, len(ids), 50):
        for v in svc.videos().list(part="snippet,status,contentDetails", id=",".join(ids[k:k+50])).execute()["items"]:
            if secs(v["contentDetails"]["duration"]) < 180: continue
            d = v["snippet"].get("description", "")
            print("DESC " + json.dumps({"id": v["id"], "title": v["snippet"]["title"],
                  "privacy": v["status"]["privacyStatus"], "sha": sha(d), "description": d}, ensure_ascii=False), flush=True)
elif CMD.get("mode") == "apply":
    bad = []
    for vid, it in CMD["items"].items():
        v = svc.videos().list(part="snippet", id=vid).execute()["items"][0]
        sn = v["snippet"]
        if sha(sn.get("description", "")) != it["old_sha"]:
            bad.append(vid); print("⛔ تغيّر الوصف منذ قراءته، تُرك:", vid, flush=True); continue
        new = it["description"].strip()
        if len(new.encode("utf-8")) > 5000 or "<" in new or ">" in new:
            bad.append(vid); print("⛔ وصفٌ غير صالح:", vid, flush=True); continue
        body = {"id": vid, "snippet": {k: sn[k] for k in ("title", "categoryId", "tags",
                "defaultLanguage", "defaultAudioLanguage") if k in sn}}
        body["snippet"]["description"] = new
        svc.videos().update(part="snippet", body=body).execute()
        for w in (2, 4, 8, 16):
            time.sleep(w)
            got = svc.videos().list(part="snippet", id=vid).execute()["items"][0]["snippet"]
            if got["description"] == new and got["title"] == sn["title"]: break
        else:
            bad.append(vid); print("⛔ لم يثبت:", vid, flush=True); continue
        print("✅", vid, len(sn.get("description", "")), "←", len(new), flush=True)
    if bad: raise SystemExit("⛔ لم تُعدَّل: " + ", ".join(bad))
else:
    raise SystemExit("⛔ mode: dump أو apply")
