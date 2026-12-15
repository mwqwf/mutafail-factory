# -*- coding: utf-8 -*-
"""ريلز دعائيّ «قويّ» من لقطات الفيلم المتحرّكة نفسها — الجيل الثاني (عين جالوت 2026-09-29).
أمر المالك: «الريلزات يجب أن تكون أقوى وأكثر جاذبية من السابقة». ما أُضيف على الجيل الأوّل:
  ① خطّافٌ مكتوبٌ كبيرٌ في أوّل 1.6 ث (hook) — أوّل ثانيتين تقرّران البقاء
  ② قطعٌ سريعٌ كلّ ~1.7 ث (لا لقطةً واحدةً لستّ ثوانٍ) مع اقترابٍ تدريجيّ وومضةٍ خاطفة عند كلّ قطع
  ③ ترجمةٌ كلمةً بكلمة: الكلمة المنطوقة تضيء ذهبيّاً (karaoke)
  ④ شريطُ تقدّمٍ ذهبيٌّ أعلى الشاشة (يُبقي المشاهد إلى النهاية)
  ⑤ طبقةُ مؤثّراتٍ طبيعيّة تحت الصوت (assets/sfx/<sfx>_*.ogg) — ⛔ بلا موسيقى
  ⑥ بلا بطاقة ختام: الريل قصّة تامّة تختم بجوابها (تصحيح المالك 2026-12-11)
الاستعمال: python mkreel_film.py <proj> <reelId>
reels.json: {"id":"r1","event":"...","title":"...","hook":"...","sfx":"battle","blocks":["r_001",...],"shots":["F020",...]}
يحتاج film.mp4 وtimeline.json (mont_hybrid.py) وصوت الكتل في audio/."""
import glob, json, math, os, re, sys, subprocess as sp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import envpaths
from PIL import Image, ImageDraw
from envpaths import ar

PROJ, RID = os.path.abspath(sys.argv[1]), sys.argv[2]
P = lambda *a: os.path.join(PROJ, *a)
FF, FP, FB = envpaths.FF, envpaths.FP, envpaths.font(bold=True)
W, H, GAP, CUT = 1080, 1920, 0.25, 1.7
FG_H, FG_Y = 1350, 330                              # الإطار الأفقي مكبَّراً في الوسط (يملأ 70٪ من الشاشة)
GOLD, WHITE = (247, 199, 74, 255), (255, 255, 255, 255)
R = {r['id']: r for r in json.load(open(P('reels.json'), encoding='utf-8'))}[RID]
TL = json.load(open(P('timeline.json'), encoding='utf-8'))
TXT = {b['id']: b['text'] for b in json.load(open(P('blocks.json'), encoding='utf-8'))}
WORK = P('reelwork', RID); os.makedirs(WORK, exist_ok=True); os.makedirs(P('reels'), exist_ok=True)
SFX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'sfx')
dur = lambda f: float(sp.run([FP, '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', f],
                             capture_output=True, text=True).stdout.strip())
run = lambda cmd: sp.run([FF, '-v', 'error', '-y'] + cmd, check=True)

# ① الصوت: الكتل متتابعة بفاصلٍ قصير، مسرَّعة 1.05 كالفيلم؛ وتوقيت كل كتلة للترجمة
sil = os.path.join(WORK, 'sil.wav')
run(['-f', 'lavfi', '-i', 'anullsrc=r=24000:cl=mono', '-t', str(GAP), sil])
times, t = [], 0.0
with open(os.path.join(WORK, 'a.txt'), 'w', encoding='utf-8') as fh:
    for b in R['blocks']:
        a = P('audio', b + '.wav'); d = dur(a) / 1.05
        times.append((b, t, d)); t += d + GAP / 1.05
        fh.write("file '%s'\nfile '%s'\n" % (a, sil))
voice = os.path.join(WORK, 'v.wav')
# معالجة الصوت نفسها التي اختارها مختبر الأصوات للفيلم (publish.json: voice_filter) — لا يختلف صوت الريلز عن صوت فيلمه
try:
    VF = json.load(open(P('publish.json'), encoding='utf-8')).get('voice_filter') or 'atempo=1.05,adeclick,dynaudnorm'
except (OSError, ValueError):
    VF = 'atempo=1.05,adeclick,dynaudnorm'
run(['-f', 'concat', '-safe', '0', '-i', os.path.join(WORK, 'a.txt'), '-filter:a', VF, '-ar', '48000', voice])
VD = dur(voice) + 0.15                              # نَفَسٌ قصير بعد آخر كلمة، والريل تامّ بلا بطاقة ختام (تصحيح 2026-12-11)

# ② الصورة: قطعٌ كلّ CUT ثانية يدور على اللقطات؛ وفي كلّ دورةٍ جزءٌ آخر من اللقطة نفسها (حركةٌ جديدة لا تكرار)
n = max(1, math.ceil(VD / CUT)); per = VD / n; shots = R['shots']; segs = []
# الفيلم بلا كتابته المحروقة (mont_hybrid: work/video_clean.mp4) — قصُّ الإطار العموديّ لا يبتر نصّاً (الأرك 2026-10-04)
SRC = P('work', 'video_clean.mp4') if os.path.exists(P('work', 'video_clean.mp4')) else P('film.mp4')
# ⛔ فحص مؤتة 2026-10-07: الفيلم 25 إطاراً/ث، وzoompan (d=1) يُخرج إطاراً لكلّ إطارٍ داخل ويَسِمه بـ30 ⇒ كلّ قطعةٍ 1.40 ث لا 1.65،
#    ولم يمدّها tpad، فقصر fg.mp4 عن الصوت وتجمّدت الصورة في آخر كلّ ريلز 5–7 ث. الإصلاح: fps=30 قبل zoompan، وعددُ إطاراتٍ
#    محسوبٌ لكلّ قطعة فمجموعها مدّةُ الصوت بالضبط، وفضلةٌ في المدخل وtpad احتياطاً إن نفد المصدر
FPS = 30
# ⭐ أمر المالك 2026-12-15 (ريل عكرمة، حارس التزامن): reels.json › "cut": "blocks" ⇒ قطعٌ عند حدود الجمل لا كلّ CUT ثانية.
#    (أو الوسيط --cut-blocks دون تعديل reels.json بعد بوابة ما قبل الإنتاج) لكلّ كتلة مقطعُ لقطتها في shots.json (clips/<id>.mp4 أو <id>_reuse.mp4) من أوّله، ونافذتُه من بدء جملته إلى بدء التالية
#    بإطاراتٍ محسوبة على 30 ⇒ لا قطع داخل جملة، ولا تتأخّر الصورة عن جملتها. ويُكتب reelwork/<id>/shots_av.json لجدول التزامن.
BLOCK_CUT = R.get('cut') == 'blocks' or '--cut-blocks' in sys.argv[3:]
if BLOCK_CUT:
    _owner = {}
    for _s in json.load(open(P('shots.json'), encoding='utf-8')):
        for _b in _s['blocks']:
            _owner.setdefault(_b, _s['id'])
    _starts = [st for _, st, _ in times] + [VD]
    AV_SHOTS = []
    for k, (b, st, d_) in enumerate(times):
        sid = _owner[b]
        src = next(f for f in (P('clips', sid + '.mp4'), P('clips', sid + '_reuse.mp4')) if os.path.exists(f))
        f0, f1 = round(_starts[k] * FPS), round(_starts[k + 1] * FPS); nf = f1 - f0; per = nf / FPS
        out = os.path.join(WORK, 's%03d.mp4' % k)
        z = "zoompan=z='1.0+0.0022*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=%dx%d:fps=%d" % (W, FG_H, FPS)
        # الإطار الأول للريل (غلافه في Shorts) صورةُ المشهد لا ومضةٌ بيضاء: الومضة عند القطع التالية فقط
        flash = 'fade=t=in:st=0:d=0.12:color=white,' if k else ''
        run(['-t', '%.3f' % (per + 0.5), '-i', src, '-an', '-vf',
             'fps=%d,scale=-2:%d,crop=%d:%d,%s,%stpad=stop_mode=clone:stop_duration=%.2f'
             % (FPS, FG_H, W, FG_H, z, flash, per),
             '-frames:v', str(nf), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out])
        segs.append(out)
        AV_SHOTS.append({'id': sid, 'start': f0 / FPS, 'end': f1 / FPS, 'kind': 'clip', 'clip_dur': round(dur(src), 3),
                         'blocks': [b], 'asset': os.path.relpath(src, PROJ)})
    json.dump({'blocks': [{'id': b, 'start': st, 'end': st + d_} for b, st, d_ in times], 'shots': AV_SHOTS, 'VD': VD},
              open(os.path.join(WORK, 'shots_av.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k in range(0 if BLOCK_CUT else n):
    sid = shots[k % len(shots)]; st, span = TL[sid]; rep = k // len(shots)
    s0 = st + min(max(0.0, span - per - 0.1), 0.3 + rep * per)
    nf = round((k + 1) * per * FPS) - round(k * per * FPS)
    out = os.path.join(WORK, 's%03d.mp4' % k)
    z = "zoompan=z='1.0+0.0022*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=%dx%d:fps=%d" % (W, FG_H, FPS)
    run(['-ss', '%.3f' % s0, '-t', '%.3f' % (per + 0.5), '-i', SRC, '-an', '-vf',
         'fps=%d,scale=-2:%d,crop=%d:%d,%s,fade=t=in:st=0:d=0.12:color=white,tpad=stop_mode=clone:stop_duration=%.2f'
         % (FPS, FG_H, W, FG_H, z, per),
         '-frames:v', str(nf), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out])
    segs.append(out)
open(os.path.join(WORK, 'v.txt'), 'w').write(''.join("file '%s'\n" % s for s in segs))
fg = os.path.join(WORK, 'fg.mp4')
run(['-f', 'concat', '-safe', '0', '-i', os.path.join(WORK, 'v.txt'), '-c', 'copy', fg])


# ③ الطبقات الثابتة: العنوان أعلى والشعار أسفل، والخطّاف، وبطاقة الختام
# ⛔ أمر المالك 2026-10-04: «حتى البطاقات المكتوبة اتركها لكوديكس» — العنوان والخطّاف والسؤال وعبارتا الختام
#    بطاقاتٌ من كوديكس (tools/cards.py: rtitle · rhook) تُقصّ وتُحجَّم هنا فقط، والغائبة تُترك. لا بطاقة سؤال ولا دعوة (تصحيح 2026-12-11).
import cards, kinetic  # noqa: E402
RC = {k: kinetic.card(PROJ, c['key']) for k, c in cards.reel_cards(R).items()}


def put(canvas, im, cy, maxw, maxh):
    if im is None:
        return cy
    im = kinetic.fit(im, maxw, maxh)
    canvas.alpha_composite(im, ((W - im.width) // 2, int(cy)))
    return cy + im.height


top = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(top)
put(top, RC['title'], 100, W - 80, 330)
lg = Image.open(envpaths.logo()).convert('RGBA').resize((110, 110))
m = Image.new('L', (110, 110), 0); ImageDraw.Draw(m).ellipse([2, 2, 108, 108], fill=255); top.paste(lg, ((W - 110) // 2, H - 150), m)
top.save(os.path.join(WORK, 'top.png'))

# ⭐ الجيل الثالث (الأرك 2026-10-04 — «ريلزات بقوة لم يسبق لنا مثلها»): الخطّاف فوق الحركة نفسها بلا تعتيمٍ يحجبها،
#    وارتجاجٌ في أوّل 0.7 ث يجعل الثانية الأولى ضربةً لا عنواناً ساكناً
hook = Image.new('RGBA', (W, H), (0, 0, 0, 0))
if RC['hook'] is not None:
    hi = kinetic.fit(RC['hook'], W - 100, 560)
    hook.alpha_composite(hi, ((W - hi.width) // 2, (H - hi.height) // 2))
hook.save(os.path.join(WORK, 'hook.png'))


# ④ الترجمة كلمةً بكلمة: ثلاث كلماتٍ في السطر، والكلمة المنطوقة ذهبيّة — صورٌ متتابعة بمُددها في مسارٍ واحد
DIAC = re.compile('[ً-ْٰ]')
fc = envpaths.arfont(76, path=FB); frames = []
blank = os.path.join(WORK, 'cap_blank.png'); Image.new('RGBA', (W, 300), (0, 0, 0, 0)).save(blank)
tcur = 0.0
for b, st, d_ in times:
    if st > tcur: frames.append((blank, st - tcur)); tcur = st
    words = DIAC.sub('', TXT[b]).replace('…', ' ').split()
    chunks = [words[i:i + 3] for i in range(0, len(words), 3)]
    total = sum(len(w) + 1 for w in words)
    for ci, ch in enumerate(chunks):
        for wi, w in enumerate(ch):
            wd = d_ * (len(w) + 1) / total
            im = Image.new('RGBA', (W, 300), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
            # يُرسم السطر كلمةً كلمةً من اليمين (ar() لكلّ كلمة) فتلوَّن المنطوقةُ وحدها
            parts = [ar(x) for x in ch]; sp_ = dd.textlength(' ', font=fc)
            widths = [dd.textlength(p, font=fc) for p in parts]; tw = sum(widths) + sp_ * (len(parts) - 1)
            x = (W + tw) / 2
            for j, p in enumerate(parts):
                x -= widths[j]
                dd.text((x, 80), p, font=fc, fill=GOLD if j == wi else WHITE, stroke_width=6, stroke_fill=(0, 0, 0, 255))
                x -= sp_
            f = os.path.join(WORK, 'cap_%s_%d_%d.png' % (b, ci, wi)); im.save(f)
            frames.append((f, wd)); tcur += wd
frames.append((blank, max(0.1, VD - tcur)))
with open(os.path.join(WORK, 'caps.txt'), 'w', encoding='utf-8') as fh:
    for f, dd_ in frames: fh.write("file '%s'\nduration %.3f\n" % (f, max(0.04, dd_)))
    fh.write("file '%s'\n" % frames[-1][0])

# ⑤ المؤثّرات تحت الصوت (مكتبة CC0) — ⛔ لا موسيقى؛ ثمّ تسوية الجهارة بمرحلتين إلى −14 LUFS كالفيلم (mont_hybrid: LN)
#    فحص مؤتة 2026-10-07: كانت الريلزات بين −16.5 و−18.3 LUFS بلا تسوية، ويوتيوب لا يرفع الخافت فتُسمع أخفت من غيرها
cands = sorted(glob.glob(os.path.join(SFX, R.get('sfx', 'battle') + '_*.ogg')))
mix = os.path.join(WORK, 'mix.wav')
if cands:
    run(['-i', voice, '-stream_loop', '-1', '-i', cands[0], '-filter_complex',
         '[0:a]volume=1.0[vo];[1:a]atrim=0:%.3f,volume=0.22,afade=t=out:st=%.3f:d=0.8[fx];[vo][fx]amix=inputs=2:duration=first:normalize=0,apad=whole_dur=%.3f[au]'
         % (VD, VD - 0.8, VD), '-map', '[au]', '-ar', '48000', '-c:a', 'pcm_s16le', mix])
else:
    run(['-i', voice, '-af', 'apad=whole_dur=%.3f' % VD, '-ar', '48000', '-c:a', 'pcm_s16le', mix])
LN = 'loudnorm=I=-14:TP=-1.0:LRA=11'
o = sp.run([FF, '-hide_banner', '-nostats', '-i', mix, '-af', LN + ':print_format=json', '-f', 'null', '-'],
           capture_output=True, text=True).stderr
try:
    mj = json.loads(o[o.rindex('{'):o.rindex('}') + 1])
    LN += (':measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true'
           % (mj['input_i'], mj['input_tp'], mj['input_lra'], mj['input_thresh'], mj['target_offset']))
except (ValueError, KeyError):
    pass
norm = os.path.join(WORK, 'mix_norm.wav')
run(['-i', mix, '-af', LN + ',aresample=48000', '-c:a', 'pcm_s16le', norm])
ain = ['-i', norm]
amix = '[1:a]apad=whole_dur=%.3f[au]' % VD

# ⑥ التجميع: خلفيةٌ مموّهة + الإطار المكبَّر + العنوان + الترجمة + شريط التقدّم + الخطّاف أوّلاً، بلا بطاقة ختام (تصحيح 2026-12-11)
HOOK_T = 1.6
k0 = 2
inp = ['-i', fg] + ain + ['-loop', '1', '-i', os.path.join(WORK, 'top.png'), '-f', 'concat', '-safe', '0', '-i', os.path.join(WORK, 'caps.txt'),
                          '-loop', '1', '-i', os.path.join(WORK, 'hook.png')]
iT, iC, iH = k0, k0 + 1, k0 + 2
flt = ['[0:v]split[a][b]', '[a]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,boxblur=30:3,eq=brightness=-0.2[bg]' % (W, H, W, H),
       '[bg][b]overlay=0:%d:shortest=1[v0]' % FG_Y, '[v0][%d:v]overlay=0:0:shortest=1[v1]' % iT,
       '[%d:v]format=rgba[cap]' % iC, '[v1][cap]overlay=0:%d:eof_action=pass[v2]' % (FG_Y + FG_H - 200),
       "[v2]drawbox=x=0:y=0:w='iw*t/%.3f':h=12:color=0xF7C74A@1:t=fill[v3]" % VD,
       '[%d:v]format=rgba,fade=t=out:st=%.2f:d=0.25:alpha=1[hk]' % (iH, HOOK_T - 0.25),
       "[v3][hk]overlay=0:0:enable='lte(t,%.2f)'[v4]" % HOOK_T,
       "[v4]crop=w=iw-48:h=ih-48:x='24+if(lt(t,0.7),22*sin(70*t)*exp(-5*t),0)':y='24+if(lt(t,0.7),16*cos(85*t)*exp(-5*t),0)',scale=%d:%d[v4s]" % (W, H),
       '[v4s]fps=30,setsar=1,format=yuv420p[v]', amix]
flt = [x for x in flt if x]
# ⛔ حراس 4K (أمر المالك 2026-12-03): ترميز التصدير بإعداد المصنع (GOP نصف معدل الإطارات، H.264 High، BT.709…)
import media4k_guard  # noqa: E402
ENC = media4k_guard.preset(30).split()
out = P('reels', RID + '.mp4')
run(inp + ['-filter_complex', ';'.join(flt), '-map', '[v]', '-map', '[au]', '-t', '%.3f' % VD,
           ] + ENC + [out])
print('✅ %s | %.1f ث | %d قطعاً | %d إطار ترجمة' % (out, VD, len(segs), len(frames)))
