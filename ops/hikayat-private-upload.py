import json, pathlib, subprocess, requests
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
d=pathlib.Path('/tmp/media')
meta=json.loads((d/'publish.json').read_text())
conf=json.loads(pathlib.Path('/tmp/tok/yt_oauth.json').read_text())
cred=Credentials(None,refresh_token=conf['refresh_token'],client_id=conf['client_id'],client_secret=conf['client_secret'],token_uri='https://oauth2.googleapis.com/token')
yt=build('youtube','v3',credentials=cred,cache_discovery=False)
cid=meta['channel_id']
assert cid=='UC7owFa1Z0P8vv5tSzhRYfPw'
assert [c['id'] for c in yt.channels().list(part='id',mine=True).execute()['items']]==[cid]
assets='abu-mihjan-final-private-20261130'
items=[('abu-mihjan',meta['film'])]+[('reel-'+str(i),v) for i,v in enumerate(meta['reels'],1)]
ids=[]
for stem,item in items:
    receipt=d/(stem+'-youtube.json')
    if receipt.exists():
        vid=json.loads(receipt.read_text())['id']
    else:
        desc=item['description']
        if ids: desc+='\n\nالفيلم الكامل https://youtu.be/'+ids[0]
        body={'snippet':{'title':item['title'],'description':desc,'defaultLanguage':'ar','defaultAudioLanguage':'ar','categoryId':'27'},'status':{'privacyStatus':'private','selfDeclaredMadeForKids':False,'containsSyntheticMedia':True}}
        result=yt.videos().insert(part='snippet,status',body=body,notifySubscribers=False,media_body=MediaFileUpload(str(d/(stem+'.mp4')),mimetype='video/mp4',chunksize=8*1024*1024,resumable=True)).execute(num_retries=4)
        vid=result['id']
        receipt.write_text(json.dumps({'id':vid}))
        subprocess.run(['gh','release','upload',assets,str(receipt)],check=True)
    ids.append(vid)
    if len(ids)==1:
        try: yt.thumbnails().set(videoId=vid,media_body=MediaFileUpload(str(d/'thumbnail.jpg'),mimetype='image/jpeg')).execute(num_retries=2)
        except Exception as e: print('Thumbnail status',getattr(e,'status_code','failed'))
v=yt.videos().list(part='snippet,status',id=','.join(ids)).execute()['items']
assert len(v)==4 and all(x['status']['privacyStatus']=='private' and x['snippet']['channelId']==cid for x in v)
print('Verified private videos',','.join(ids))
