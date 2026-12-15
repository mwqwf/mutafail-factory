"""سجل الحركة لتقرير التصدير: يعيد حساب مقاطع mont_hybrid لكل لقطة بإطاراتها."""
import json, os, sys, hashlib, subprocess as sp
P = sys.argv[1]; HF = 12; SLOW = 1.15
shots = json.load(open(os.path.join(P, 'shots.json'), encoding='utf-8'))
shots = shots['shots'] if isinstance(shots, dict) else shots
tl = json.load(open(os.path.join(P, 'timeline.json'), encoding='utf-8'))
def dur(f):
    return float(sp.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
def sha(f):
    h=hashlib.sha256(); h.update(open(f,'rb').read()); return h.hexdigest()
fst = [int(round(tl[s['id']][0]*25)) for s in shots]
total = int(sys.argv[2])
fst.append(total)
motion=[]; paid=0
for n,s in enumerate(shots):
    a,b = fst[n], fst[n+1]; nf=b-a
    kl = None
    if not s.get('still'):
        for nm in (s['id']+'_av', s['id'], s['id']+'_raw'):
            f=os.path.join(P,'clips',nm+'.mp4')
            if os.path.exists(f): kl=f; break
    if kl:
        kd=dur(kl); L=(nf+2*HF)/25
        pf = nf if L <= kd*SLOW else max(0, min(nf, int(kd*SLOW*25) - HF))
        gid='grok-imagine:'+sha(kl)
        if pf>0:
            motion.append(dict(start_frame=a,end_frame=a+pf,kind='paid',generation_id=gid,shot=s['id'])); paid+=pf
        if pf<nf:
            motion.append(dict(start_frame=a+pf,end_frame=b,kind='free',shot=s['id'],note='تكملة kb3d بعد المقطع المبطّأ ×1.15'))
    else:
        why = 'خريطة' if s.get('map') else ('kb3d: '+s.get('still_reason','بلا مقطع')) 
        motion.append(dict(start_frame=a,end_frame=b,kind='free',shot=s['id'],note=why))
print(json.dumps(dict(paid=paid,total=total,pct=round(100*paid/total,2),n=len(motion)),ensure_ascii=False))
json.dump(motion,open('/tmp/motion.json','w'),ensure_ascii=False,indent=1)
