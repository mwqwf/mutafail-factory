import json,re,sys,difflib
from faster_whisper import WhisperModel
mp3,blocks_path,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
T=re.compile(r'[ً-ْٰـ]')
def norm(s):
    s=T.sub('',s);s=re.sub('[إأآا]','ا',s);s=s.replace('ة','ه').replace('ى','ي')
    return re.sub(r'[^ء-ي ]',' ',s).split()
ref=[w for x in json.load(open(blocks_path))[a:b] for w in norm(x['text'])]
m=WhisperModel('large-v3',device='cpu',compute_type='int8',cpu_threads=4)
import subprocess,numpy as np
pcm=subprocess.run(['ffmpeg','-loglevel','error','-i',mp3,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True,check=True).stdout
audio=np.frombuffer(pcm,np.float32)
segs,_=m.transcribe(audio,language='ar',beam_size=5,vad_filter=False,condition_on_previous_text=False,temperature=0.0)
hyp=[w for s in segs for w in norm(s.text)]
sm=difflib.SequenceMatcher(None,ref,hyp,autojunk=False)
print('ref',len(ref),'hyp',len(hyp),'ratio %.3f'%sm.ratio())
for op,i1,i2,j1,j2 in sm.get_opcodes():
    if op!='equal': print(op,' '.join(ref[i1:i2]),'=>',' '.join(hyp[j1:j2]))
