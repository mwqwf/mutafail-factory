from pathlib import Path
import base64, csv, io, json, os, subprocess, time
import requests
from PIL import Image, ImageOps

root=Path("project")
negative="visible human face, eyes, turning toward lens, profile, invented people, exposed faces, gore, blood, music, text, deformed horse, extra limbs, modern clothing, weapons closeup"
key=os.environ.get("FAL_KEY","").strip().lstrip("\ufeff").strip()
if not key: raise SystemExit("Fal credential absent")
headers={"Authorization":"Key "+key}
rows=list(csv.DictReader((root/"picture-cues.tsv").open(),delimiter="\t"))
jobs=[(int(x["shot"]), int(Path(x["image"]).stem),x["motion"],x["camera"]) for x in rows]
jobs.extend([(86,1,"Ankle chain gently settles","tight vertical"),(87,14,"Pale mane blows left","tight vertical"),(88,10,"Open hand extends a little and rests","tight vertical"),(89,27,"Wooden latch lifts slightly","tight vertical")])
assert len(jobs)==89
pro={2,7,30,42,46,48,55,64}
def price(i): return 40 if i==89 else 35 if i in pro else 21
assert sum(price(i) for i,*_ in jobs)==2000
jobs=[j for j in jobs if j[0]>=20]
assert sum(price(i) for i,*_ in jobs)+427==2000
tag="abu-mihjan-fal-work-02"
def gh(*args,**kw):
 return subprocess.run(["gh",*args],check=True,stdout=subprocess.PIPE,**kw).stdout
if subprocess.run(["gh","release","view",tag],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0:
 raise SystemExit("Animation batch already registered; resume from its encrypted receipts")
gh("release","create",tag,"--draft","--title","دفعة تحريك أبي محجن","--notes","دفعة واحدة بسقف 20 دولارا", "--target",os.environ["GITHUB_SHA"])
state={}
def checkpoint(final=False):
 data=json.dumps(state).encode()
 subprocess.run(["openssl","enc","-aes-256-cbc","-pbkdf2","-iter","200000","-pass","file:project/return.key","-out","fal-receipts.enc"],input=data,check=True)
 gh("release","upload",tag,"fal-receipts.enc","--clobber")
 if final:
  sec=Path("fal-receipts.enc").read_bytes()
  obj=gh("api","repos/"+os.environ["GH_REPO"]+"/git/blobs","--input","-","--jq",".sha",input=json.dumps({"content":base64.b64encode(sec).decode(),"encoding":"base64"}).encode())
  print("RECEIPTS",obj.decode().strip(),flush=True)
try:
 for i,img,motion,camera in jobs:
  endpoint="minimax/h3-max/image-to-video" if i==89 else "fal-ai/kling-video/v2.5-turbo/"+("pro" if i in pro else "standard")+"/image-to-video"
  image=Image.open(root/"images"/f"{img:02}.jpg")
  if i>85: image=ImageOps.fit(image,(576,1024),centering=(0.54,0.5))
  buf=io.BytesIO();image.save(buf,"JPEG",quality=86)
  prompt="Historical cinematic documentary. Animate only the existing detail in this still. Every human looks away for the entire shot. Never reveal a face or eyes. Preserve clothing, bodies, horse markings and architecture. Motion: "+motion+". Framing: "+camera+". Restrained natural movement, no new objects, no cuts."
  body={"image_url":"data:image/jpeg;base64,"+base64.b64encode(buf.getvalue()).decode(),"prompt":prompt}
  if i==89: body.update(duration=5,resolution="768P",prompt_expansion_mode="disabled")
  else: body.update(duration="5",negative_prompt=negative,cfg_scale=.65)
  state[str(i)]={"reserved":price(i),"endpoint":endpoint,"status":"sending"}
  for retry in range(25):
   resp=requests.post("https://queue.fal.run/"+endpoint,headers=headers,json=body,timeout=80)
   if resp.status_code!=429: break
   time.sleep(12)
  if not resp.ok:
   print("Provider rejected shot",i,"HTTP",resp.status_code,flush=True)
   if resp.status_code in (401,402,403,422): state[str(i)]["reserved"]=0
   state[str(i)]["status"]="http_"+str(resp.status_code)
   checkpoint()
   if resp.status_code in (401,402,403): break
   continue
  q=resp.json();state[str(i)].update(status="queued",id=q["request_id"],poll=q["status_url"],result=q["response_url"])
  print("Queued",i,"of",len(jobs),flush=True)
  if i%5==0 or i==1: checkpoint()
 checkpoint()
 for attempt in range(480):
  queued=[z for z in state.values() if z["status"]=="queued"]
  if not queued: break
  for z in queued:
   try:
    r=requests.get(z["poll"],headers=headers,timeout=18)
    if r.ok and r.json().get("status")=="COMPLETED":
     ans=requests.get(z["result"],headers=headers,timeout=30)
     if ans.ok and ans.json().get("video",{}).get("url"):
      z.update(status="done",url=ans.json()["video"]["url"])
     elif ans.status_code in (400,422): z["status"]="failed"
   except requests.RequestException: pass
  if attempt%6==0:
   print("Completed",sum(x["status"]=="done" for x in state.values()),"of",len(state),flush=True);checkpoint()
  if any(x["status"]=="queued" for x in state.values()):time.sleep(12)
finally: checkpoint(True)
