"""احتراق أبراج عكا برجاً بعد برج مع كلام الراوي، من الصورة الثابتة c04i وحدها (تعذّر على جروك).

    python3 ops/research/ajaib3/towers.py <الصورة> <المقطع الناتج>
أزمنة الاشتعال T0 مأخوذة من سكتات الكتلة c04_9."""
import numpy as np,cv2,subprocess as sp,sys
im=cv2.imread(sys.argv[1]);im=cv2.resize(im,(1080,1920),interpolation=cv2.INTER_CUBIC)
H,W=im.shape[:2];N=int(6*30);rng=np.random.default_rng(3)
b,g,r=[im[...,k].astype(np.float32) for k in range(3)]
m=np.clip((r-b-60)/90,0,1)*(r>110);m=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9))),(0,0),9);m[:300]*=1;m[1330:]=0
def noise(h,w,cell):
    n=rng.random((h//cell+3,w//cell+3)).astype(np.float32);return cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC)-.5
TH=H*2;na=np.vstack([noise(TH//2,W,70)]*2)[:TH];nb=np.vstack([noise(TH//2,W,34)]*2)[:TH]
P=TH//2;X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
S=rng.random((420,5))
xs=[190+0,0]
src=im
pr=sp.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -crf 14 -preset veryfast -pix_fmt yuv420p {sys.argv[2]}'.split(),stdin=sp.PIPE)
idx=np.arange(H)
T0=[.15,2.55,4.05];XR=[(0,.375),(.375,.685),(.685,1.01)]
small=im.astype(np.float32)
row=np.median(small[:,:55],axis=1).astype(np.float32);full=np.median(small[:420],axis=1).astype(np.float32);row[:420]=full;row[420:]+= (full[-40:].mean(0)-row[420:460].mean(0))*np.linspace(1,0,H-420,dtype=np.float32)[:,None];row=cv2.GaussianBlur(row[:,None,:],(1,0+61),20)[:,0]
sky=np.repeat(row[:,None,:],W,1)+rng.normal(0,2.2,(H,W,1)).astype(np.float32)
lum=cv2.GaussianBlur(small.mean(2),(0,0),1);det=np.minimum(lum,46+.12*lum)[...,None]*np.float32([.40,.45,.52])
poly=np.zeros((H,W),np.uint8)
for q in ([(166,622),(316,632),(352,1300),(92,1300)],[(462,592),(620,605),(660,1300),(434,1300)],[(790,556),(952,566),(1004,1300),(750,1300)]): cv2.fillPoly(poly,[np.int32(q)],255)
poly=cv2.GaussianBlur(poly,(0,0),2)[...,None]/255.
gm=np.clip((Y-990)/90,0,1)[...,None]                 # المدينة والأرض تبقيان معتمتين تحت الأفق
ground=np.minimum(small,34+.10*small)*np.float32([1.1,.95,.75])
bg=sky*(1-gm)+ground*gm
dark=(bg*(1-poly)+det*poly).clip(0,255).astype(np.uint8)
def lit(t):
    w=np.zeros((H,W),np.float32)
    for (a,b),t0 in zip(XR,T0):
        p=(t-t0)/.75
        if p<=0: continue
        front=1330-p*1200                          # تصعد النار من العجلات إلى القمة
        v=np.clip((Y+na[:H]*160-front)/90,0,1)
        v[Y>1300]=min(1,p*2)
        xa=np.clip((X-a*W)/50+.5,0,1)*np.clip((b*W-X)/50+.5,0,1) if a>0 else np.clip((b*W-X)/50+.5,0,1)
        w=np.maximum(w,v*xa)
    return w
glow=cv2.GaussianBlur(cv2.resize((im*(m[...,None])).astype(np.uint8),(W//4,H//4)),(0,0),14)
tow=[(.22,.33),(.52,.32),(.83,.29)]
for f in range(N):
    t=f/30
    a=na[(idx+int(t*420))%P];c=nb[(idx+int(t*700))%P]
    dx=(a*15+c*9)*m;dy=(np.abs(a)*30+c*16)*m
    o=cv2.remap(src,X+dx,Y+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    fl=1+.10*np.sin(t*11)+.07*np.sin(t*17.3+1)
    k=(c*1.1+ (fl-1)*1.3)*m
    o=np.clip(o*(1+k[...,None]),0,255).astype(np.uint8)
    o=cv2.addWeighted(o,1,cv2.resize(glow,(W,H)),max(0,.28+(fl-1)*1.8),0)
    w=cv2.GaussianBlur(cv2.resize(lit(t),(W//4,H//4)),(0,0),2);w=cv2.resize(w,(W,H))[...,None]
    o=(o*w+dark*(1-w)).astype(np.uint8)
    sp_=np.zeros((H,W,3),np.uint8)
    for q in S:
        cx,cy=tow[int(q[0]*3)];life=((t*(.25+.35*q[1])+q[2])%1)
        if t-T0[int(q[0]*3)]<.5+life*1.6: continue
        x=cx*W+(q[3]-.5)*150+np.sin(t*3+q[4]*9)*30*life+(q[3]-.5)*220*life;y=cy*H-life*640+q[4]*200
        if life<.95: cv2.circle(sp_,(int(x),int(y)),1+int(q[4]*2.4*(1-life)+.5),(25,int(95+75*(1-life)),255),-1,cv2.LINE_AA)
    o=cv2.add(o,sp_)
    z=1+.10*(f/N);w2,h2=W/z,H/z;x0=(W-w2)/2;y0=(H-h2)*.35
    o=cv2.warpAffine(o,np.float32([[z,0,-x0*z],[0,z,-y0*z]]),(W,H),flags=cv2.INTER_LINEAR)
    pr.stdin.write(o.tobytes())
pr.stdin.close();pr.wait()
