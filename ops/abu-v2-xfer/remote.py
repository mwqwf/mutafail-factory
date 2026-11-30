import base64, hashlib, json, os, secrets, subprocess, sys, tempfile, time
from pathlib import Path
import requests
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import serialization,hashes
from cryptography.hazmat.primitives.asymmetric import padding
base=Path('ops/abu-v2-xfer')
names=['thumbnail.jpg','captions_ar.srt','abu-mihjan.mp4','reel-1.mp4','reel-2.mp4','reel-3.mp4','action-sources.zip']
tag='abu-mihjan-v2-private-1130'
priv=serialization.load_pem_private_key(os.environ['CONTENT_PRIVATE_KEY'].encode(),None)
key=priv.decrypt(base64.b64decode((base/'key.b64').read_text()),padding.OAEP(padding.MGF1(hashes.SHA256()),hashes.SHA256(),None))
aes=AESGCM(key)
def seal(v,a):
 n=secrets.token_bytes(12);return base64.b64encode(n+aes.encrypt(n,v,a)).decode()
def unseal(v,a):
 return aes.decrypt(v[:12],v[12:],a)
def view():
 r=subprocess.run(['gh','release','view',tag,'--json','isDraft,assets,body'],capture_output=True)
 return json.loads(r.stdout) if r.returncode==0 else None
info=view()
spec=json.loads((base/'job.json').read_text())
if spec['mode'] in ['prepare','expand']:
 if spec['mode']=='prepare' and info is not None: raise RuntimeError('Draft already exists')
 if spec['mode']=='expand': assert info['isDraft']
 hdr={'Authorization':'Key '+os.environ['FAL_KEY'].lstrip('\ufeff').strip(),'X-Fal-Object-Lifecycle-Preference':json.dumps({'expiration_duration_seconds':86400})}
 slots=json.loads(unseal(base64.b64decode(info['body'].strip()),b'slots')) if info else {}
 for k in names+['film-part-%02d'%i for i in range(12)]:
  if k in slots and k not in spec.get('renew',[]):continue
  r=requests.post('https://rest.fal.ai/storage/upload/initiate?storage_type=gcs',headers=hdr,json={'file_name':secrets.token_hex(16)+'.enc','content_type':'application/octet-stream'},timeout=60)
  r.raise_for_status()
  slots[k]={a:r.json()[a] for a in ['upload_url','file_url']}
 Path('/tmp/slotnotes').write_text(seal(json.dumps(slots).encode(),b'slots'))
 if info:
  subprocess.run(['gh','release','edit',tag,'--notes-file','/tmp/slotnotes'],check=True)
  sys.exit(0)
 subprocess.run(['gh','release','create',tag,'--draft','--title','أبو محجن — نسخة المراجعة الثانية','--target',os.environ['GITHUB_SHA'],'--notes-file','/tmp/slotnotes'],check=True)
else:
 assert info['isDraft']
 slots=json.loads(unseal(base64.b64decode(info['body'].strip()),b'slots'))
 for name,sha in spec['files'].items():
  assert name in names
  parts=sha.get('parts') if isinstance(sha,dict) else None
  if parts:
   assert name=='abu-mihjan.mp4' and parts==['film-part-%02d'%i for i in range(len(parts))] and 0<len(parts)<=12
   sha=sha['sha256']
  present=next((x for x in info['assets'] if x['name']==name),None)
  if present and present.get('digest')=='sha256:'+sha:continue
  target=Path('/tmp')/name
  hasher=hashlib.sha256()
  with target.open('wb') as f:
   for part in parts or [name]:
    r=requests.get(slots[part]['file_url'],timeout=240)
    if not r.ok:raise RuntimeError('Storage read status '+str(r.status_code))
    plaintext=unseal(r.content,part.encode())
    hasher.update(plaintext); f.write(plaintext)
  assert hasher.hexdigest()==sha
  subprocess.run(['gh','release','upload',tag,str(target),'--clobber'],check=True)
  target.unlink()
  print(name,sha)
