"""خطة إعادة تقسيم مقاطع الصور على لقطاتها لتعظيم الإطارات المدفوعة (منطق mont_hybrid: مقبض 12 وإبطاء ≤1.15)."""
import json, os, sys, itertools, subprocess as sp
P=sys.argv[1]; TOTAL=int(sys.argv[2]); HF=12; SL=1.15; FPS_IN=24
s=json.load(open(os.path.join(P,'shots.json'))); tl=json.load(open(os.path.join(P,'timeline.json')))
fst=[int(round(tl[x['id']][0]*25)) for x in s]+[TOTAL]
NF={x['id']:fst[n+1]-fst[n] for n,x in enumerate(s)}
def dur(f): return float(sp.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
def nframes(f): return int(sp.run(['ffprobe','-v','error','-count_packets','-select_streams','v:0','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True).stdout)
def paid(nf,kd):
    L=(nf+2*HF)/25
    return nf if L<=kd*SL else max(0,min(nf,int(kd*SL*25)-HF))
groups={}
for x in s:
    if x.get('map') or x['file'][0]!='I': continue
    groups.setdefault(x['file'],[]).append(x)
plan={}; tot_old=0; tot_new=0
for img,xs in groups.items():
    f=os.path.join(P,'clips',img+'.mp4')
    if not os.path.exists(f): continue
    nfr=nframes(f)                     # إطارات المصدر 24/ث
    ids=[x['id'] for x in xs if not (x.get('still') and 'حدّ المحاولات' in x.get('still_reason','') )]
    ids=[i for i in ids if not any(x['id']==i and x.get('still') and 'visual_guard' in x.get('still_reason','') for x in xs)]
    if not ids: continue
    best=None
    for r in range(1,len(ids)+1):
        for sub in itertools.combinations(ids,r):
            need=[(NF[i]+2*HF)/25/SL for i in sub]           # ثوانٍ من المصدر لتغطية كاملة
            tot=sum(need)
            if tot<=nfr/FPS_IN:
                fr=[int(round(n*FPS_IN))+1 for n in need]
                extra=nfr-sum(fr)
                if extra<0: fr[-1]+=extra
                else:
                    for k in range(extra): fr[k%len(fr)]+=1
            else:
                fr=[int(nfr*n/tot) for n in need]; fr[-1]+=nfr-sum(fr)
            pv=sum(paid(NF[i],fr[k]/FPS_IN) for k,i in enumerate(sub))
            if best is None or pv>best[0]: best=(pv,sub,fr)
    old=sum(paid(NF[i],nfr/FPS_IN/len(ids)) for i in ids)
    tot_old+=old; tot_new+=best[0]
    plan[img]=dict(nframes=nfr,shots=list(best[1]),frames=best[2],dropped=[i for i in ids if i not in best[1]],paid_new=best[0],paid_equal=old)
    print(img,nfr,'equal',old,'->',best[0],list(zip(best[1],best[2])),'drop',plan[img]['dropped'])
print('gain',tot_new-tot_old,'new_clip_paid',tot_new)
json.dump(plan,open('/tmp/resplit_plan.json','w'),indent=1)
