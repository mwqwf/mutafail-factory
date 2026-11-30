import base64,json,os,subprocess,time
from pathlib import Path
import requests
endpoint='fal-ai/kling-video/v3/pro/image-to-video'
tag='hikayat-action-1130-v2-clips'
if subprocess.run(['gh','release','view',tag],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0:
    raise SystemExit('This paid batch was already opened; resume only via receipts.')
subprocess.run(['gh','release','create',tag,'--draft','--title','مواد حركة القادسية الجديدة','--notes','مواد المشروع المشفرة','--target',os.environ['GITHUB_SHA']],check=True)
key=os.environ['FAL_KEY'].strip().lstrip('\ufeff').strip()
hdr={'Authorization':'Key '+key}
common='One continuous live-action historical film take, realistic motion at normal speed. Preserve the start frame, the same rider, cloak, horse coat and camera side. Keep every person back-facing throughout, preserve any cropped heads outside the frame. No reverse angle or turn toward the camera. '
neg='visible human face, turning around, extra limbs, duplicated horse, impossible physics, cartoon, blood, injury, body on ground, text, modern objects, camera shake, slow motion'
shots=[
(1,'In this broad frame from the high fort the soundless drama begins: a moving knot of mounted figures recedes across the dusty plain, hoof impacts lift a low rolling dust wake, wind sweeps cloak hems. Restrained forward camera creep keeps the relationship between wall and field readable.'),
(2,'Follow the mounted man from behind as the dapple horse surges forward at a gallop between the shield-bearing figures; horses and people keep their separation, shoulders turn away and a length of open ground is revealed ahead. The rider is actually displaced across the scene.'),
(3,'A sudden single wooden shield-to-shield knock in foreground makes the horseman’s cloak flake dust; the shields recoil and settle apart, with the horse continuing past in the background. Camera stays tightly on the shield surfaces, no faces.'),
(4,'A handful of distant shield-bearers yield and move apart as the rider passes them. Their shields pitch back, dirt rises from retreating feet and open ground appears behind the departing horse. No one falls. Keep the rider and extras facing away.'),
(5,'The marked mare gallops in a clear even rhythm, its pale mane sweeping back and tack moving in time. A short parallel tracking move isolates its distinctive gait and dapple pattern, keep heads of people out of shot.'),
(6,'From behind the observer above the arena, he leans suddenly toward the rider below, his fingers close firmly against the parapet and then go still. Fine dust drifts across the distant moving field. Hold still for a clear beat of recognition. No turn toward the camera.'),
(2,'Keep the viewpoint low and behind the horse. It accelerates rapidly away from the lens down the opening in the shield ranks; its rust-cloaked rider recedes in a wake of bright dust, the closest shields sweep past the edges of frame, no one falls. Strong lateral parallax and natural gallop rhythm.'),
(5,'Track the dapple gray horse moving parallel to camera. A sudden burst of speed carries it through the frame, the recognizable mane streams and a veil of dust sweeps across the sunlit ground behind it. The camera remains on the horse details; never pan to a human head.')
]
price_mills=560
assert sum(price_mills for _ in shots)<=6000
state={}
last_sha=None
def record():
    global last_sha
    data=json.dumps(state).encode()
    subprocess.run(['openssl','enc','-aes-256-cbc','-pbkdf2','-iter','200000','-pass','file:input/return.key','-out','result.enc'],input=data,check=True)
    subprocess.run(['gh','release','upload',tag,'result.enc','--clobber'],check=True,stdout=subprocess.DEVNULL)
    # Store only the encrypted state so the editor can ingest every ready clip.
    payload=base64.b64encode(Path('result.enc').read_bytes()).decode()
    fields={'message':'تقدم تحريك اللقطات [skip ci]','branch':'hikayat-action-repair-1130','content':payload}
    if last_sha:fields['sha']=last_sha
    out=subprocess.run(['gh','api','-X','PUT','repos/'+os.environ['GH_REPO']+'/contents/ops/revision-action/result.enc','--input','-','--jq','.content.sha'],input=json.dumps(fields).encode(),check=True,stdout=subprocess.PIPE)
    last_sha=out.stdout.decode().strip()
def poll():
    for z in state.values():
        if z['status']!='queued': continue
        try:
            r=requests.get(z['poll'],headers=hdr,timeout=20)
            if r.ok and r.json().get('status')=='COMPLETED':
                v=requests.get(z['response'],headers=hdr,timeout=30)
                if v.ok and v.json().get('video',{}).get('url'):
                    z.update(status='done',url=v.json()['video']['url']); record()
                elif v.status_code in (400,422):z.update(status='error');record()
        except requests.RequestException: pass
try:
    for i,(idx,act) in enumerate(shots,1):
        k=str(i)
        img=Path('input',f'{idx:02}.jpg').read_bytes()
        body={'duration':'5','generate_audio':False,'start_image_url':'data:image/jpeg;base64,'+base64.b64encode(img).decode(),'prompt':common+act,'negative_prompt':neg}
        state[k]={'status':'reserved','model':endpoint,'usd':price_mills/1000,'duration':5};record()
        for retry in range(70):
            r=requests.post('https://queue.fal.run/'+endpoint,headers=hdr,json=body,timeout=90)
            if r.status_code!=429:break
            poll();time.sleep(10)
        if not r.ok:
            state[k]['status']='rejected-'+str(r.status_code);record()
            if r.status_code in (401,402,403,422):break
            continue
        q=r.json();state[k].update(status='queued',id=q['request_id'],poll=q['status_url'],response=q['response_url'])
        record(); print('Accepted shot',i,flush=True)
    for cycle in range(180):
        poll()
        if all(z['status']!='queued' for z in state.values()):break
        time.sleep(12)
finally:
    record()
    print('Complete:',sum(z['status']=='done' for z in state.values()),'of',len(shots),flush=True)
