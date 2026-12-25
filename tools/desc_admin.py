# -*- coding: utf-8 -*-
"""أوصاف الأفلام الطويلة في قناة المعارك: قراءةٌ ثم استبدالٌ محروس.

الاستعمال: python tools/desc_admin.py ops/desc/<ملف>.json
  {"mode": "dump"}  ← يطبع وصف كل فيديو طويلٍ عامّ (JSON سطراً سطراً) في سجلّ الشوط
     "public_only": true يحصره في العامّ (السجلّ مقروء للعموم فلا يُطبع وصف خاصّ)، و"match": [...] يحصره بعناوين فيها أحد الألفاظ
  {"mode": "status", "channel": "hikayat", "ids": [...]}  ← قراءة خصوصية فيديوهات بأعيانها (channel افتراضها history)
  {"mode": "apply", "items": {"<videoId>": {"old_sha": "<sha256 الوصف الحالي>", "description": "..."}}}
  {"mode": "titles", "items": {"<videoId>": {"old_title": "...", "title": "..."}}}  ← العنوان وحده
  {"mode": "channel", "old_sha": "<sha256 وصف القناة الحالي>", "description": "..."}  ← وصف «لمحة» وحده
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
EXPECTED = {"history": "UCda-VgyvZwAH5_Pl1elVEnw", "hikayat": "UC7owFa1Z0P8vv5tSzhRYfPw"}[CMD.get("channel", "history")]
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
    cb = svc.channels().list(part="brandingSettings", id=EXPECTED).execute()["items"][0]["brandingSettings"]
    cd = cb.get("channel", {}).get("description", "")
    if not CMD.get("match"): print("CHANNEL " + json.dumps({"sha": sha(cd), "description": cd}, ensure_ascii=False), flush=True)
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
            if CMD.get("public_only") and v["status"]["privacyStatus"] != "public": continue
            if CMD.get("match") and not any(m in v["snippet"]["title"] for m in CMD["match"]): continue
            d = v["snippet"].get("description", "")
            print("DESC " + json.dumps({"id": v["id"], "title": v["snippet"]["title"],
                  "privacy": v["status"]["privacyStatus"], "sha": sha(d), "description": d}, ensure_ascii=False), flush=True)
elif CMD.get("mode") == "status":
    got = {v["id"]: v["status"]["privacyStatus"] for v in svc.videos().list(part="status", id=",".join(CMD["ids"])).execute()["items"]}
    for vid in CMD["ids"]:
        print("STATUS", vid, got.get(vid, "غير موجود"), flush=True)
elif CMD.get("mode") == "apply":
    bad = []
    for vid, it in CMD["items"].items():
        v = svc.videos().list(part="snippet", id=vid).execute()["items"][0]
        sn = v["snippet"]
        if sn.get("description", "") == it["description"].strip():
            print("⏭️ منشورٌ سلفاً:", vid, flush=True); continue
        if sha(sn.get("description", "")) != it["old_sha"]:
            bad.append(vid); print("⛔ تغيّر الوصف منذ قراءته، تُرك:", vid, flush=True); continue
        new = it["description"].strip()
        if len(new) > 5000 or "<" in new or ">" in new:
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
elif CMD.get("mode") == "titles":
    bad = []
    for vid, it in CMD["items"].items():
        sn = svc.videos().list(part="snippet", id=vid).execute()["items"][0]["snippet"]
        new = it["title"].strip()
        if sn["title"] == new:
            print("⏭️ منشورٌ سلفاً:", vid, flush=True); continue
        if sn["title"] != it["old_title"]:
            bad.append(vid); print("⛔ تغيّر العنوان منذ قراءته، تُرك:", vid, flush=True); continue
        if not new or len(new) > 100 or "<" in new or ">" in new:
            bad.append(vid); print("⛔ عنوانٌ غير صالح:", vid, flush=True); continue
        body = {"id": vid, "snippet": {k: sn[k] for k in ("description", "categoryId", "tags",
                "defaultLanguage", "defaultAudioLanguage") if k in sn}}
        body["snippet"]["title"] = new
        svc.videos().update(part="snippet", body=body).execute()
        for w in (2, 4, 8, 16):
            time.sleep(w)
            got = svc.videos().list(part="snippet", id=vid).execute()["items"][0]["snippet"]
            if got["title"] == new and got.get("description", "") == sn.get("description", ""): break
        else:
            bad.append(vid); print("⛔ لم يثبت:", vid, flush=True); continue
        print("✅", vid, "←", new, flush=True)
    if bad: raise SystemExit("⛔ لم تُعدَّل: " + ", ".join(bad))
elif CMD.get("mode") == "channel":
    item = svc.channels().list(part="brandingSettings", id=EXPECTED).execute()["items"][0]
    bs = item["brandingSettings"]
    cur = bs.get("channel", {}).get("description", "")
    new = CMD["description"].strip()
    if cur == new:
        print("⏭️ وصف القناة منشورٌ سلفاً", flush=True); raise SystemExit(0)
    if sha(cur) != CMD["old_sha"]:
        raise SystemExit("⛔ تغيّر وصف القناة منذ قراءته")
    if not new or len(new) > 1000 or "<" in new or ">" in new:
        raise SystemExit("⛔ وصف قناة غير صالح")
    bs.setdefault("channel", {})["description"] = new
    svc.channels().update(part="brandingSettings", body={"id": EXPECTED, "brandingSettings": bs}).execute()
    for w in (2, 4, 8, 16):
        time.sleep(w)
        got = svc.channels().list(part="brandingSettings", id=EXPECTED).execute()["items"][0]["brandingSettings"]
        if got.get("channel", {}).get("description", "") == new: break
    else:
        raise SystemExit("⛔ لم يثبت وصف القناة")
    print("✅ وصف القناة", len(cur), "←", len(new), flush=True)
else:
    raise SystemExit("⛔ mode: dump أو status أو apply أو titles أو channel")
