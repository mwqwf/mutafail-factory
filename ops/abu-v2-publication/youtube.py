import json
import hashlib
import os
import pathlib
import subprocess
import time

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

media = pathlib.Path('/tmp/media')
channel_id = 'UC7owFa1Z0P8vv5tSzhRYfPw'
release = 'abu-mihjan-v2-private-1130'
meta = json.loads(pathlib.Path('ops/abu-v2-publication/arabic.json').read_text())
proof = json.loads(pathlib.Path('ops/abu-v2-publication/digests.json').read_text())
for name, expected in proof.items():
    with (media / name).open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != expected:
            raise RuntimeError('Content mismatch: ' + name)

config = json.loads(pathlib.Path('/tmp/tok/yt_oauth.json').read_text())
creds = Credentials(None, refresh_token=config['refresh_token'], client_id=config['client_id'],
                    client_secret=config['client_secret'], token_uri='https://oauth2.googleapis.com/token')
yt = build('youtube', 'v3', credentials=creds, cache_discovery=False)
channels = yt.channels().list(part='id,contentDetails',mine=True).execute()['items']
if [c['id'] for c in channels] != [channel_id]:
    raise RuntimeError('Stories channel does not match')
playlist = channels[0]['contentDetails']['relatedPlaylists']['uploads']
recent = yt.playlistItems().list(part='contentDetails',playlistId=playlist,maxResults=35).execute()['items']
prior_ids = [v['contentDetails']['videoId'] for v in recent]
prior = yt.videos().list(part='id,snippet,status',id=','.join(prior_ids)).execute()['items'] if prior_ids else []
results = []
for index, (filename, item) in enumerate(meta.items()):
    marker = 'mutafail-am2-' + proof[filename][:20]
    matches = [x['id'] for x in prior if marker in x['snippet'].get('tags', [])]
    receipt = media / (filename + '-youtube.json')
    if receipt.exists():
        matches.append(json.loads(receipt.read_text())['id'])
    if len(set(matches)) > 1:
        raise RuntimeError('Multiple IDs for ' + filename)
    if matches:
        video_id = matches[0]
    else:
        desc = item['description']
        if index:
            desc += '\n\nشاهد الفيلم كاملًا https://youtu.be/' + results[0]
        snippet = dict(title=item['title'],description=desc,tags=['أبو محجن الثقفي','القادسية',marker],categoryId='27',defaultLanguage='ar',defaultAudioLanguage='ar')
        body = dict(snippet=snippet,status=dict(privacyStatus='private',selfDeclaredMadeForKids=False,containsSyntheticMedia=True))
        req = yt.videos().insert(part='snippet,status',body=body,notifySubscribers=False,
                media_body=MediaFileUpload(str(media / filename),mimetype='video/mp4',chunksize=8388608,resumable=True))
        resp = None
        while resp is None:
            _, resp = req.next_chunk(num_retries=4)
        video_id = resp['id']
    if not receipt.exists():
        receipt.write_text(json.dumps({'id':video_id,'sha256':proof[filename]}))
        subprocess.run(['gh','release','upload',release,str(receipt)],check=True)
    results.append(video_id)
    print('Private asset uploaded:', filename, flush=True)
    if index == 0:
        yt.thumbnails().set(videoId=video_id,media_body=MediaFileUpload(str(media/'thumbnail.jpg'),mimetype='image/jpeg')).execute(num_retries=3)
for retry in range(40):
    rows = yt.videos().list(part='snippet,status,processingDetails',id=','.join(results)).execute(num_retries=3)['items']
    if len(rows)!=4 or any(r['snippet']['channelId']!=channel_id or r['status']['privacyStatus']!='private' for r in rows):
        raise RuntimeError('Private verification failed')
    states = [r['status']['uploadStatus'] for r in rows]
    if any(s in ('failed','rejected','deleted') for s in states):
        raise RuntimeError('Processing failure: '+str(states))
    if all(s=='processed' for s in states):break
    time.sleep(12)
else:
    raise RuntimeError('YouTube processing still pending')
import base64
pubkey = pathlib.Path('/tmp/receipt-pub.pem')
pubkey.write_text("-----BEGIN PUBLIC KEY-----\nMIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAoBNo5hZgJzqP7UOVwMjH\neGn/2qVHUw0EmBvQU1fLVzmJyhRhgjGeb3nydIpyHVJuMr9XCPq4WgmDppCFWwUf\nm82Mz8+3LDZwUpmCRC3zDqP4zIQbNBfHgkWDSyErh57HGutuh0nR5r6l5L5J1QUX\nC2N1Vg94ygpvYQ6w+Ly0+vP/a/xZhe+bmmmbdQcH5l2nPqkBte1KFZvl6zWXZQPi\n9PWycDONbRgC0NN+lKc5EMGhqhzrqxKW38PJnKu4cjcXkCcmZUsK2Fap2leM8rrh\nhBZSOSuDSLO4/SOU+kZT9l8GKHX8p45GzqqsuYmhWdCb/NcED5nZr8L0gZ+SSQUU\n+wIDAQAB\n-----END PUBLIC KEY-----\n")
sealed = subprocess.run(['openssl','pkeyutl','-encrypt','-pubin','-inkey',str(pubkey),'-pkeyopt','rsa_padding_mode:oaep'],input=','.join(results).encode(),capture_output=True,check=True).stdout
print('VERIFIED_PRIVATE_PROCESSED', base64.b64encode(sealed).decode(), flush=True)
