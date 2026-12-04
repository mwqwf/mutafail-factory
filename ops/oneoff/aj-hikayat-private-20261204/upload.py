from __future__ import annotations
import hashlib,json,os,re,subprocess as sp,sys,time
from pathlib import Path
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError

def safe_error(kind,err,tb):
 if isinstance(err,HttpError):
  code=getattr(err.resp,"status",None)
  try:
   content=json.loads(err.content); reasons=[x.get("reason") for x in content.get("error",{}).get("errors",[])]
  except Exception: reasons=[]
  allow={"quotaExceeded","uploadLimitExceeded","dailyLimitExceeded","forbidden","insufficientPermissions","invalidCategoryId","invalidTitle","invalidDescription","invalidTags","invalidPrivacyStatus","videoNotFound","channelNotFound","uploadNotAllowed","rateLimitExceeded","backendError","invalidParameter","mediaBodyRequired"}
  print("YouTube error status="+str(code)+" reason="+",".join(x for x in reasons if x in allow),flush=True)
 else: print("Private process error: "+kind.__name__,flush=True)
sys.excepthook=safe_error
chan="UC7owFa1Z0P8vv5tSzhRYfPw"
proj=Path(sys.argv[1]); out=Path(sys.argv[2])
audited={"father":28.2,"mikraz":24.4,"appeal":21.6}
expected=("father","mikraz","appeal")
def probe(p):
 q=json.loads(sp.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(p)]))
 v,a=q["streams"]
 assert (v["codec_name"],v["width"],v["height"],v["r_frame_rate"],a["codec_name"],a["sample_rate"])==("h264",1080,1920,"30/1","aac","48000")
 assert abs(float(v["duration"])-float(a["duration"]))<.04 and abs(float(q["format"]["duration"])-audited[p.stem])<.05
raw=json.loads((proj/"manifest.json").read_text())
assert tuple(m["slug"] for m in raw)==expected
assert len({m["title"] for m in raw})==3
for m in raw:
 p=proj/(m["slug"]+".mp4")
 assert len(m["title"])<=100 and len(m["description"])<=5000
 assert ("https://youtu.be/A5RFpnEe3fM" in m["description"]) and ("صحيح البخاري" in m["description"])
 with p.open("rb") as f: assert p.stat().st_size==m["bytes"] and hashlib.file_digest(f,"sha256").hexdigest()==m["sha256"]
 probe(p)
 m["tag"]="aj20261204-"+m["sha256"][:16]
 m["path"]=p
auth=json.loads(os.environ["YT_OAUTH_SEALED_JSON"])
creds=Credentials(None,refresh_token=auth["refresh_token"],client_id=auth["client_id"],client_secret=auth["client_secret"],token_uri="https://oauth2.googleapis.com/token")
svc=build("youtube","v3",credentials=creds,cache_discovery=False)
del auth
c=svc.channels().list(part="id,contentDetails",mine=True).execute().get("items",[])
if [i["id"] for i in c]!=[chan]: raise SystemExit("Wrong authenticated destination; no upload.")
uploads=c[0]["contentDetails"]["relatedPlaylists"]["uploads"]
hits={m["title"]:[] for m in raw}
token=None
for i in range(6):
 p=svc.playlistItems().list(part="snippet",playlistId=uploads,maxResults=50,**({"pageToken":token} if token else {})).execute()
 for item in p.get("items",[]):
  s=item["snippet"]
  if s.get("title") in hits:hits[s["title"]].append(s["resourceId"]["videoId"])
 token=p.get("nextPageToken")
 if not token:break
def verified(vid,m,own_response=False):
 if not isinstance(vid,str) or not re.fullmatch(r"[A-Za-z0-9_-]{11}",vid):
  print("Verify invalid ID format",flush=True)
  raise ValueError("Invalid video identifier")
 for i in range(8):
  q=svc.videos().list(part="status,snippet,fileDetails",id=vid).execute().get("items",[])
  if len(q)==1:
   s=q[0]["snippet"]; st=q[0]["status"]; info=q[0].get("fileDetails",{})
   channel_match=s.get("channelId")==chan
   title_match=s.get("title")==m["title"]
   private=st.get("privacyStatus")=="private"
   unset=not st.get("publishAt")
   tags=m["tag"] in (s.get("tags") or [])
   file_match=False
   try:
    file_match=Path(info.get("fileName","")).name==(m["slug"]+".mp4") and int(info.get("fileSize",0))==m["bytes"]
   except (ValueError,TypeError): pass
   kids=st.get("madeForKids") is True or st.get("selfDeclaredMadeForKids") is True
   print(f"Verification {m['slug']}: channel={channel_match} title={title_match} private={private} unscheduled={unset} tag={tags} file={file_match} kids={kids}",flush=True)
   if not (channel_match and private and unset): raise ValueError("Privacy or channel mismatch")
   if title_match and (tags or file_match or own_response) and not kids: return vid
  if i<7:time.sleep(3)
 raise ValueError("Video association or verification remained incomplete")
existing={}
for m in raw:
 ids=hits[m["title"]]
 if len(ids)>1: raise SystemExit("Duplicate existing title; no uploads started.")
 if ids: existing[m["slug"]]=verified(ids[0],m)
print("Pinned authenticated HIKAYAT channel; exact hashes and preflight passed.",flush=True)
receipts={}
for m in raw:
 sl=m["slug"]
 if sl in existing:
  receipts[sl]=existing[sl]
 else:
  st={"privacyStatus":"private","selfDeclaredMadeForKids":False,"containsSyntheticMedia":True}
  sn={"title":m["title"],"description":m["description"],"tags":[m["tag"]],"categoryId":"27","defaultLanguage":"ar","defaultAudioLanguage":"ar"}
  req=svc.videos().insert(part="snippet,status",body={"snippet":sn,"status":st},media_body=MediaFileUpload(str(m["path"]),chunksize=8*1024*1024,resumable=True,mimetype="video/mp4"))
  res=None
  while res is None: _,res=req.next_chunk(num_retries=0)
  receipts[sl]=verified(res["id"],m,own_response=True)
 out.write_text(json.dumps(receipts,separators=(",",":")))
 print(f"{sl}: verified private, unscheduled.",flush=True)
assert len(receipts)==3 and len(set(receipts.values()))==3
