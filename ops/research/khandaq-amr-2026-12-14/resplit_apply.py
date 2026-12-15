"""ينفّذ خطة إعادة التقسيم: يقصّ مقطع كل صورة قطعاً متتالية للقطات المختارة، ويجعل المستبعدة kb3d."""
import json, os, sys, glob, shutil, subprocess as sp
P=sys.argv[1]; plan=json.load(open(sys.argv[2]))
C=os.path.join(P,'clips'); BK=os.path.join(P,'clips_bak_equal')
os.makedirs(BK,exist_ok=True)
shots=json.load(open(os.path.join(P,'shots.json')))
idx={x['id']:n for n,x in enumerate(shots)}
touched=set()
for img,pl in plan.items():
    a=0
    for sid,fr in zip(pl['shots'],pl['frames']):
        dst=os.path.join(C,sid+'.mp4')
        if os.path.exists(dst) and not os.path.exists(os.path.join(BK,sid+'.mp4')): shutil.copy2(dst,os.path.join(BK,sid+'.mp4'))
        sp.run(['ffmpeg','-v','error','-y','-i',os.path.join(C,img+'.mp4'),'-vf','trim=start_frame=%d:end_frame=%d,setpts=PTS-STARTPTS'%(a,a+fr),
                '-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r','24',dst],check=True)
        a+=fr; touched.add(sid)
    for sid in pl['dropped']:
        x=shots[idx[sid]]; x['still']=True
        x['still_reason']='أُعطي مقطع جروك لـ%s للقطات الأطول من الصورة نفسها؛ تبقى هذه بتحريك kb3d'%img
        touched.add(sid)
for sid in touched:
    for f in glob.glob(os.path.join(C,sid+'_reuse.mp4')): os.remove(f)
    for f in glob.glob(os.path.join(P,'work','seg','s%03d_*'%idx[sid])): os.remove(f)
json.dump(shots,open(os.path.join(P,'shots.json'),'w'),ensure_ascii=False,indent=1)
print('touched',len(touched))
