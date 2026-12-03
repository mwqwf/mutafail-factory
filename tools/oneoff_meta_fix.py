# -*- coding: utf-8 -*-
"""تعديل لمرة واحدة لعنوان فيلم طُليحة الخاص ووصفه ووصف ريلاته الخاصة (أمر المالك 2026-12-03:
لا يُسمّى طُليحة «نبيًّا» دون وصف ينقصه). snippet فقط: لا مساس بالخصوصية ولا الموعد ولا الملف ولا المصغّرة.
يُستبدل نصٌّ محدد بنصٍّ محدد؛ إن لم يوجد النص القديم لا يُعدَّل الوصف ويُذكر ذلك. يُتحقق بعد الكتابة."""
import io, json, os, sys, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

REQ = json.load(io.open(sys.argv[1], encoding="utf-8"))
c = json.loads(os.environ["YT_OAUTH_JSON"])
yt = build("youtube", "v3", credentials=Credentials(
    None, refresh_token=c["refresh_token"], client_id=c["client_id"], client_secret=c["client_secret"],
    token_uri="https://oauth2.googleapis.com/token"), cache_discovery=False)
ch = yt.channels().list(part="id", mine=True).execute()["items"][0]["id"]
if ch != "UCda-VgyvZwAH5_Pl1elVEnw":
    raise SystemExit("⛔ قناة غير متوقعة")
report = []
for item in REQ["videos"]:
    vid = item["id"]
    v = yt.videos().list(part="snippet,status", id=vid).execute()["items"][0]
    sn, st = v["snippet"], v["status"]
    if st.get("privacyStatus") != "private" or st.get("publishAt"):
        raise SystemExit("⛔ %s ليس خاصًا بلا موعد — لا تعديل" % vid)
    new = {k: sn[k] for k in ("title", "description", "categoryId", "tags", "defaultLanguage", "defaultAudioLanguage") if k in sn}
    row = {"id": vid, "title_before": sn["title"]}
    if item.get("title"):
        new["title"] = item["title"]
    desc = sn.get("description", "")
    for old, rep in item.get("replace", []):
        if old in desc:
            desc = desc.replace(old, rep); row.setdefault("replaced", []).append(old[:40])
        else:
            row.setdefault("not_found", []).append(old[:40])
    new["description"] = desc
    if new["title"] != sn["title"] or desc != sn.get("description", ""):
        yt.videos().update(part="snippet", body={"id": vid, "snippet": new}).execute()
        for w in (0, 3, 5, 8, 13, 21):
            time.sleep(w)
            g = yt.videos().list(part="snippet,status", id=vid).execute()["items"][0]
            if g["snippet"]["title"] == new["title"] and g["snippet"].get("description", "") == desc:
                break
        else:
            raise SystemExit("⛔ لم يثبت التعديل على " + vid)
        row.update(title_after=g["snippet"]["title"], privacy_after=g["status"]["privacyStatus"],
                   publishAt_after=g["status"].get("publishAt"), verified=True)
    else:
        row["unchanged"] = True
    row["bad_words_left"] = [w for w in ("«نبيّ»", "فسقط «نبيّ»", "مع «نبيّ»") if w in desc or w in new["title"]]
    report.append(row)
    print("✅", vid, "تحقّق" if row.get("verified") else "بلا تغيير", flush=True)
os.makedirs("out", exist_ok=True)
io.open("out/meta_fix_report.json", "w", encoding="utf-8").write(json.dumps(report, ensure_ascii=False, indent=1))
