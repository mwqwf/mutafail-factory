# -*- coding: utf-8 -*-
"""قراءة فقط: مشاهدات آخر الأيام لكل فيلم طويل في قناة المعارك (لاختيار الأفلام التي ما زالت تكتسب زخمًا).
أمر المالك 2026-12-03: الترويج لفيلم أبي محجن في الأفلام التي ما زالت تكتسب مشاهدات يومية.
لا كتابة على يوتيوب. المخرج خاصّ يُرفع إلى الإصدار المسوّد channel-stats، ولا يُطبع منه رقم في السجلّ العامّ.
الاستعمال: python tools/recent_views.py out.json"""
import datetime as dt, io, json, os, re, sys
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

c = json.loads(os.environ["YT_OAUTH_JSON"])
cred = Credentials(None, refresh_token=c["refresh_token"], client_id=c["client_id"],
                   client_secret=c["client_secret"], token_uri="https://oauth2.googleapis.com/token")
yt = build("youtube", "v3", credentials=cred, cache_discovery=False)
ya = build("youtubeAnalytics", "v2", credentials=cred, cache_discovery=False)
ch = yt.channels().list(part="id,contentDetails", mine=True).execute()["items"][0]
if ch["id"] != "UCda-VgyvZwAH5_Pl1elVEnw":
    raise SystemExit("⛔ قناة غير متوقعة")
up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
ids, tok = [], None
while True:
    p = yt.playlistItems().list(part="contentDetails", playlistId=up, maxResults=50, pageToken=tok).execute()
    ids += [i["contentDetails"]["videoId"] for i in p["items"]]
    tok = p.get("nextPageToken")
    if not tok:
        break


def secs(iso):
    m = re.fullmatch(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', iso or '')
    d, h, mi, s = (int(x or 0) for x in m.groups()) if m else (0, 0, 0, 0)
    return ((d * 24 + h) * 60 + mi) * 60 + s


vids = []
for i in range(0, len(ids), 50):
    r = yt.videos().list(part="snippet,status,contentDetails,statistics", id=",".join(ids[i:i + 50])).execute()
    for v in r["items"]:
        vids.append({"id": v["id"], "title": v["snippet"]["title"], "published": v["snippet"]["publishedAt"],
                     "privacy": v["status"]["privacyStatus"], "publishAt": v["status"].get("publishAt"),
                     "seconds": secs(v["contentDetails"]["duration"]),
                     "views_total": int(v["statistics"].get("viewCount", 0))})
today = dt.date.today()
start = (today - dt.timedelta(days=14)).isoformat()
out = {"تاريخ": dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"), "من": start, "إلى": today.isoformat(),
       "ملاحظة": "تحليلات يوتيوب تتأخر يومًا إلى ثلاثة؛ الأيام الأخيرة قد تكون ناقصة.", "الأفلام": [], "أخطاء": {}}
films = [v for v in vids if v["privacy"] == "public" and v["seconds"] > 180]
for v in films:
    try:
        r = ya.reports().query(ids="channel==MINE", startDate=start, endDate=today.isoformat(),
                               dimensions="day,insightTrafficSourceType", metrics="views,estimatedMinutesWatched",
                               filters="video==" + v["id"], sort="day").execute()
        days = {}
        for day, src, views, mins in r.get("rows", []):
            d = days.setdefault(day, {"كل": 0, "مدفوعة": 0, "دقائق": 0})
            d["كل"] += int(views); d["دقائق"] += int(mins)
            if src == "ADVERTISING":
                d["مدفوعة"] += int(views)
        v["يومي"] = days
    except Exception as e:
        out["أخطاء"][v["id"]] = str(e)[:300]
    out["الأفلام"].append(v)
out["غير_العامة"] = [v for v in vids if v["privacy"] != "public"][:40]
os.makedirs(os.path.dirname(sys.argv[1]) or ".", exist_ok=True)
io.open(sys.argv[1], "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1))
print("✅ أفلام:", len(out["الأفلام"]), "| أخطاء:", len(out["أخطاء"]))
