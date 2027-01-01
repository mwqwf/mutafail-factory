# -*- coding: utf-8 -*-
"""المونتاج الهجين (معمَّم من «اليرموك» 2026-09-27): صوت الكتل + لقطات Kling حيث وُجدت وkb3d للباقي
+ **طبقة مؤثّرات لكل لقطة** (assets/sfx/<فئة>_*.ogg حسب حقل sfx) + صوت Kling الطبيعي إن وُجد + رياح + شعار.
الاستعمال: python tools/mont_hybrid.py <proj> [GAP]
⛔ لا موسيقى ولا آلات ولا أبواق نغمية: المؤثّرات طبيعية CC0، وطبقة المحيط إلزامية (أمر 2026-11-22).
وصوتُ Kling لا يدخل إلا إن اجتاز sfx_gate (clips/<id>.ok). الارتطام الثقيل يُشتق إن غاب الحقل slam."""
import hashlib, json, os, sys, glob, random, subprocess as sp
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cards, envpaths, film_checks, fill_plan, kb3d, kinetic, late_findings, look, sfx_auto, sfx_synth, transitions   # kinetic: الكتابة المتحرّكة (أمر المالك 2026-10-04)
import battlemap   # خريطة المعركة الحيّة: حقل map في اللقطة (أمر المالك 2026-10-04، بحث الإبهار §١)
from sfx_verdict import ok as sfx_ok   # صوت Kling يدخل بحكمٍ مطابقٍ لبصمة المقطع الحاليّ (MF-07)
from envpaths import FF, FP
from PIL import Image, ImageDraw, ImageFilter

PROJ = os.path.abspath(sys.argv[1])
GAP = float(sys.argv[2]) if len(sys.argv) > 2 else 0.30
SFX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'sfx')
P = lambda *a: os.path.join(PROJ, *a)
WORK = P('work'); SEG = os.path.join(WORK, 'seg'); os.makedirs(SEG, exist_ok=True)
blocks = [b for b in json.load(open(P('blocks.json'), encoding='utf-8')) if not b.get('reel_only')]
shots = json.load(open(P('shots.json'), encoding='utf-8'))
# ⭐ فحص بصري مبكر للمقاطع الحيّة قبل المونتاج (أمر المالك 2026-11-22)
if os.path.isdir(P('clips')) and os.environ.get('SKIP_CLIP_POLICY') != '1':
    import clip_policy
    _ce, _cw = clip_policy.check(PROJ)
    for _w in _cw:
        print('⚠️', _w, flush=True)
    if _ce:
        for _e in _ce:
            print('✗', _e, flush=True)
        raise SystemExit('⛔ بوّابة المقاطع منعت المونتاج')
    # ⛔ عمّورية 2026-12-20: الفحص الثابت لحارس صورة اللقطة يجري قبل المونتاج لا بعده (كان يُسقط الشوط بعد أربعين دقيقة)
    import shot_image_gate as _sig
    _mc = _sig.missing_clips(PROJ)
    if _mc:
        raise SystemExit('⛔ لقطات حيّة بلا مقطع جروك (اجعلها kb3d أو أرسل أمر تحريكها): ' + ' '.join(_mc))
STILL = {s['id'] for s in shots if s.get('still')}
SHOT = {s['id']: s for s in shots}
# عنوانُ كلّ فصلٍ (عدا الافتتاحية) يُكتب أعلى أوّل لقطةٍ فيه — kinetic.chapter_els
_secs = json.load(open(P('sections.json'), encoding='utf-8')) if os.path.exists(P('sections.json')) else []
_first = {x['id']: x['title'] for x in _secs[1:]}
for _s in shots:
    if _s.get('blocks') and _s['blocks'][0] in _first and not _s.get('_chapter'):
        _s['_chapter'] = _first.pop(_s['blocks'][0])
ENC = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', '25', '-an']


def dur(f):
    o = sp.run([FP, '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', f], capture_output=True, text=True)
    return float(o.stdout.strip())


def clip(sid):
    # مقطعُ Kling؛ وإن فشلت مطابقةُ شفاه الراوي فالخامُ المتحرّك خيرٌ من صورةٍ ثابتة
    if sid in STILL: return None                   # مقطعٌ رُفض بعد الفحص (وجهُ صحابيّ مثلاً): تبقى الصورة المعتمدة
    if SHOT.get(sid, {}).get('clip'):             # الأرك 2026-10-04: مقطعُ لقطةٍ أخرى يُعاد في الافتتاحية بلا كلفة
        r = kinetic.reuse_clip(PROJ, SHOT[sid])
        if r: return r
    return (find(sid + '_av', ['clips'], ['mp4']) or find(sid, ['clips'], ['mp4'])
            or find(sid + '_raw', ['clips'], ['mp4']))


def image_of(s):
    # الصورة باسم file إن اختلف عن معرّف اللقطة (لقطتان تتشاركان صورة — ملاذكرد 2026-10-03: 35 لقطة سقطت هنا)
    return (find(s['id'], ['images', 'img'], ['jpg', 'png'])
            or find(s.get('file', '').rsplit('.', 1)[0], ['images', 'img'], ['jpg', 'png']))


def find(sid, dirs, exts):
    for d in dirs:
        for e in exts:
            for n in (sid, 'ym_' + sid):
                p = P(d, '%s.%s' % (n, e))
                if os.path.exists(p): return p


# ① الصوت — ⛔ adeclick إلزامي (درس الطقطقة)
sil = os.path.join(WORK, 'sil.wav')
sp.run([FF, '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=24000:cl=mono', '-t', str(GAP), sil], check=True)
durs = {}
import voice_tempo, voice_first
TEMPO = voice_tempo.of(PROJ)                        # 1.0 = التسجيل كما هو (أمر المالك 2026-12-29)
# لقطةٌ بلا كلام (تحوّل الراوي في الزلاقة): "hold": ثوانٍ و"blocks": [] ⇒ صمتٌ في مسار الصوت بطولها
HOLD = {}
for s in shots:
    if s.get('hold') and not s['blocks']:
        h = os.path.join(WORK, 'hold_%s.wav' % s['id'])
        sp.run([FF, '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=24000:cl=mono', '-t', '%.3f' % (float(s['hold']) * TEMPO), h], check=True)
        HOLD[s['id']] = h
order, seen = [], set()
for s in shots:
    if s['id'] in HOLD: order.append(HOLD[s['id']])
    for bid in s['blocks']:
        if bid not in seen: seen.add(bid); order.append(bid)
order += [b['id'] for b in blocks if b['id'] not in seen]   # كتلةٌ بلا لقطة تبقى في الصوت كما كانت
with open(os.path.join(WORK, 'alist.txt'), 'w', encoding='utf-8') as fh:
    for x in order:
        if x in HOLD.values():
            fh.write("file '%s'\n" % x.replace('\\', '/')); continue
        a = P('audio', x + '.wav'); durs[x] = dur(a)
        fh.write("file '%s'\nfile '%s'\n" % (a.replace('\\', '/'), sil.replace('\\', '/')))
span_of = lambda s: float(s['hold']) if s['id'] in HOLD else sum(durs[b] + GAP for b in s['blocks']) / TEMPO
# ⭐ أمر المالك 2026-11-27 («كلّ مؤثّر في مكانه المناسب لا عشوائياً»): ورقة الإشارات <proj>/sfx_cues.json إلزامية للأفلام الجديدة
#    (tools/sfx_cues.py). بدونها يتوقّف المونتاج؛ SFX_LEGACY=1 لإعادة تصيير فيلمٍ منشور قبل 2026-11-27 فقط.
import sfx_cues
CUES = sfx_cues.json.load(open(P('sfx_cues.json'), encoding='utf-8')) if os.path.exists(P('sfx_cues.json')) else None
if CUES is None and os.environ.get('SFX_LEGACY') != '1':
    raise SystemExit('⛔ لا ورقة إشارات مؤثّرات (sfx_cues.json) — كلّ مؤثّر بحدثٍ مسمّى وسبب؛ المسودّة: python3 tools/sfx_cues.py draft <proj>')
FILM_BT, _t = {}, 0.0                                # أزمنة الكتل في الفيلم بعد سرعة الصوت TEMPO
for x in order:
    d_ = dur(x) if x in HOLD.values() else durs[x]
    if x not in HOLD.values():
        FILM_BT[x] = (_t / TEMPO, (_t + d_) / TEMPO)
    _t += d_ + (0 if x in HOLD.values() else GAP)
# أزمنة الكتل في الفيلم نفسه: للترجمة المحفورة ونسختي فيسبوك (tools/facebook_cut.py)، فلا تنحرف عند الوقفات
json.dump({k: [round(a, 3), round(b, 3)] for k, (a, b) in FILM_BT.items()}, open(P('film_bt.json'), 'w', encoding='utf-8'))
if os.environ.get('MONT_BT_ONLY') == '1':                # مرحلة facebook: أزمنة الكتل وحدها لإعادة نسختي فيسبوك بلا مونتاج
    raise SystemExit(0)
FILM_BT = sfx_cues.with_words(PROJ, blocks, FILM_BT)     # زمن كلّ كلمة من وقفات الصوت، فتقع الضربة على كلمتها
if CUES is not None:
    CUES, _fit = sfx_cues.fit(CUES, blocks, FILM_BT)          # فروق التوقيت تُلاءم هنا ولا توقف الشوط (أمر المالك 2026-12-23)
    for _x in _fit:
        print('↻ ورقة الإشارات:', _x, flush=True)
    # مرحلة الصوت لا يوقفها ملفّ مؤثّر ما زال بحثه جارياً (أوقف شوط الهرمزان 51283368546)؛ المونتاج يفحص المكتبة كاملة
    _ce = sfx_cues.lint(CUES, blocks, FILM_BT, library=os.environ.get('STAGE') != 'audio')
    if os.environ.get('STAGE') != 'audio':                    # في مرحلة الصوت يُصلح النقص قبل الصور؛ وبعدها يُنبَّه إليه فقط
        for _x in [e for e in _ce if sfx_cues.timing_only(e)]:
            print('⚠️ ورقة الإشارات:', _x, flush=True)
        _ce = [e for e in _ce if not sfx_cues.timing_only(e)]
        if os.environ.get('STAGE') == 'animate':              # أوقفها launch_check في أول دقيقة إن وُجدت؛ وهنا تسقط الإشارة وحدها لا الفيلم
            for _x in _ce:
                print('⚠️ إشارة بلا صوت صالح تُترك صامتة:', _x, flush=True)
            _ce = [] if CUES.get('cues') else _ce
    if _ce:
        raise SystemExit('⛔ ورقة الإشارات: ' + ' · '.join(_ce))
# ⭐ أمر المالك 2026-12-22 («كل الحراس الذين يوقفون الإنتاج قدّمهم»): التزامن والتلفاز ومقاسات الأصول والمصغّرات وبطاقات البصمة
#    تُفحص هنا، بعد الصوت وقبل التحريك، ثم أوّل المونتاج؛ وكانت لا تُعرف إلا عند الرفع.
_HF = transitions.HF / 25.0
_HAVE = {s['id']: dur(clip(s['id'])) for s in shots if clip(s['id']) and not (s.get('lipsync') or s.get('end_image'))}
_by = {b['id']: b for b in blocks}
_cu = []
for _c in (CUES or {}).get('cues', []):
    _a, _z = sfx_cues.cue_window(_c, FILM_BT, _by)
    _cu.append({'id': _c.get('id'), 't': round(_a, 3), 'action_t': round(_a, 3), 'anchor_block': _c['block'],
                'silence': sfx_cues.EVENTS.get(_c.get('event'), (None, 'spot', 0))[1] == 'silence'})
_fe, _fr = film_checks.run(PROJ, shots, blocks, durs, GAP, FILM_BT, _HAVE, _cu, _HF)
FILLS = _fr['fills']
for _e in _fe:
    print('✗', _e, flush=True)
if _fe and CUES is not None:                              # أفلام الأرشيف (SFX_LEGACY) تُنبَّه ولا تُمنع
    raise SystemExit('⛔ فحوص التصدير المقدَّمة: %d مانع' % len(_fe))
print('✓ فحوص التزامن والتلفاز والأصول والمصغّرات قبل التصيير', flush=True)
# إيصال ما قبل الإنتاج والشعار كانا يُطلبان في آخر خطوة، بعد ساعةٍ من التصيير (خيبر 2026-12-22)
LOGO_FILE = envpaths.logo(required=True)
import facebook_logo
facebook_logo.source()                                    # وشعار صفحة فيسبوك لنسختها: يُعرف غيابه هنا لا بعد المونتاج
if os.environ.get('MONT_CUES_ONLY') == '1':              # بعد الصوت مباشرة: الورقة على أزمنة الصوت الفعلي لا المقدّرة (خيبر 2026-12-22)
    print('✓ ورقة الإشارات سليمة على أزمنة الصوت الفعلي')
    raise SystemExit(0)
late_findings.reset(PROJ)
voice = os.path.join(WORK, 'voice.wav')
# سلسلة معالجة الصوت: الافتراضية، أو ما اختاره مختبر الأصوات للفيلم (publish.json: voice_filter — الأرك 2026-10-04)
VF = None
try:
    VF = json.load(open(P('publish.json'), encoding='utf-8')).get('voice_filter')
except (OSError, ValueError):
    pass
VF = voice_tempo.chain(PROJ, VF)
sp.run([FF, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(WORK, 'alist.txt'),
        '-filter:a', VF, '-ar', '48000', voice], check=True)
VD = dur(voice); print('① الصوت %.2f د' % (VD / 60), flush=True)

# ①أ الإطارات (الإصدار الثاني — حكم المالك 2026-10-04: «صورٌ متداخلة احترافية» بدل الظهور المفاجئ):
#    بدايةُ كلّ لقطةٍ إطاراً بالتقريب التراكميّ (لا انجراف بين الصورة والصوت مهما كثرت اللقطات)، ولكلّ لقطةٍ مقبضان حيّان
#    (HF إطاراً قبلها وبعدها) يتداخل فيهما الانتقال فلا تتجمّد صورة؛ والانتقالات تُخطَّط قبل التصيير.
HF = transitions.HF; HEAD = HF / 25.0
TP = transitions.plan(shots, _secs)
SECS = transitions.sections_of(shots, _secs)
FST, _acc = [], 0.0
for _s in shots:
    FST.append(int(round(_acc * 25))); _acc += span_of(_s)
FST.append(int(round(_acc * 25)))
NF = [FST[i + 1] - FST[i] for i in range(len(shots))]
LEN = lambda n: (NF[n] + 2 * HF) / 25.0          # مدّة مقطع اللقطة بمقبضيه
ENERGY = {'battle': 1.35, 'buildup': 1.1, None: 1.15}   # شدّة الحركة المجسّمة: المعركة أقوى، والافتتاحية حماسية
energy = lambda n: ENERGY.get(SECS[n], 1.0)
ANIM = lambda s: P('anim', '%s.v%d%s.mp4' % (s['id'], kb3d.VERSION,                # لا تُعاد مقاطع إصدارٍ أقدم
                                            ''.join('.' + str(s[k]) for k in ('move3d', 'ease') if s.get(k))))
# «النصّ خلف العنصر» (طلب المالك 2026-10-04: «أقوى وأكثر إبهاراً»): لقطةٌ مجسّمة فيها كتابةٌ كبيرة (عبارةٌ وسطى، ضربة، عنوان فصل)
# يكتب لها kb3d قناع الطبقة القريبة إطاراً بإطار، فتمرّ الكتابة خلف القريب من الصورة إن حجب منها جزءاً معتدلاً
OCC = lambda s: bool((s.get('kt') or {}).get('style') == 'center' or (s.get('slam') and not s.get('cards')) or s.get('_chapter')
                     or s.get('title'))
MATTE = lambda s: ANIM(s)[:-4] + '.matte.mp4' if OCC(s) else None
need_matte = lambda s: OCC(s) and not (os.path.exists(MATTE(s)) or os.path.exists(MATTE(s) + '.none'))

# درجات الارتطام تُحسب بعد TEXTS/PHASES (أسفل) كي تُشتق من المضمون إن غاب حقل slam — درس أجنادين: 0 ثقيلة

# ①ب تصييرُ مشاهد kb3d مسبقاً بالتوازي على كلّ الأنوية (درس القادسية: تسلسلياً أخذ ساعاتٍ على عدّاء GitHub)
def _pre(job):
    kb3d.render(*job)
    return job[1]

jobs = []
os.makedirs(P('anim'), exist_ok=True)
for n, s in enumerate(shots):
    if clip(s['id']) or s.get('map'):              # الخريطة الحيّة تُصيَّر في موضعها بأزمنة كلماتها (battlemap)
        continue
    an = ANIM(s)
    if os.path.exists(an) and dur(an) >= LEN(n) - 0.02 and not need_matte(s):
        continue
    jobs.append((image_of(s), an, LEN(n) + 0.04, n, None, energy(n), MATTE(s)))
if jobs:
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(os.cpu_count() or 2) as ex:
        for i, f in enumerate(ex.map(_pre, jobs)):
            print('  kb3d [%d/%d] %s' % (i + 1, len(jobs), os.path.basename(f)), flush=True)

# ①ج آخر إطارٍ معروض من كلّ مقطعٍ يحتاج تكملة، وعمقه: تبدأ التكملة منه فلا يقفز المشهد إلى أوّله (tools/fill_plan.py)
TAIL = {}
for _sid, _parts in FILLS.items():
    if _parts[-1][0] == 'tail':
        _, _j, _st, _d, _k = _parts[-2]
        TAIL[_sid] = P('img', 'tail_%s.jpg' % _sid)
        os.makedirs(P('img'), exist_ok=True)
        _at = min(_st + _d / _k, _HAVE[_j]) - 0.06
        sp.run([FF, '-v', 'error', '-y', '-ss', '%.3f' % max(0.0, _at), '-i', clip(_j), '-frames:v', '1', '-vf', 'scale=1920:1080',
                '-q:v', '2', TAIL[_sid]], check=True)
if TAIL:
    kb3d.depth_maps(PROJ)
    print('①ج تكملة %d لقطة من آخر إطارها' % len(TAIL), flush=True)

STRIP = lambda x: ''.join(ch for ch in x if not ('\u064b' <= ch <= '\u0652' or ch == '\u0670'))


def word_time(s, o):
    """زمنُ كلمةٍ داخل اللقطة تقديراً بموضعها من نصّ كتلتها (نسبة الحروف ≈ نسبة الزمن)."""
    txt = {b['id']: b['text'] for b in blocks}
    t0 = 0.0
    for bid in s['blocks']:
        plain = STRIP(txt[bid]); k = plain.find(STRIP(o['word']))
        if k >= 0:
            return (t0 + durs[bid] * k / max(1, len(plain))) / TEMPO + float(o.get('lead', -0.15))
        t0 += durs[bid] + GAP
    return float(o.get('at', 0))


def overlay(s, seg, span, L):
    """يركّب صور ui/ الشفافة على المقطع: تظهر بتلاشٍ سريع عند كلمتها وتبقى حتى نهاية اللقطة؛ و"shake" يهزّها ثانيةً.
    المقطع بمقبضيه (مدّته L، وبداية اللقطة فيه عند HEAD)."""
    res = seg[:-4] + '_ov.mp4'
    if os.path.exists(res) and abs(dur(res) - L) < 0.03: return res
    cmd = [FF, '-v', 'error', '-y', '-i', seg]; flt = []; last = '[0:v]'
    for i, o in enumerate(s['overlays']):
        png = P(o['png'])
        cmd += ['-loop', '1', '-t', '%.3f' % L, '-i', png]
        T = max(0.0, word_time(s, o)) + HEAD; x, y = int(o['x']), int(o['y'])
        flt.append('[%d:v]scale=%d:-1,format=rgba,fade=t=in:st=%.2f:d=0.25:alpha=1[o%d]' % (i + 1, int(o['w']), T, i))
        xe = ("'%d+if(between(t,%.2f,%.2f),14*sin(45*(t-%.2f)),0)'" % (x, T, T + 1.2, T)) if o.get('shake') else str(x)
        flt.append("%s[o%d]overlay=x=%s:y=%d:enable='gte(t,%.2f)'[v%d]" % (last, i, xe, y, T, i)); last = '[v%d]' % i
    sp.run(cmd + ['-filter_complex', ';'.join(flt), '-map', last, '-frames:v', str(int(round(L * 25)))] + ENC + [res], check=True)
    return res


def captions(s, seg, span, L):
    """"title": {"text","sub","word"|"at"} ⇒ اسمٌ كبير بخطٍّ عربيّ يظهر بتلاشٍ عند كلمته.
    "counter": {"from":2026,"to":1260,"start":0.4,"secs":4.5,"suffix":"م","then":"٦٥٨ هـ"} ⇒ عدّادُ سنين تنازليّ متسارعٌ ثم متباطئ.
    نصٌّ مركَّبٌ على المقطع فقط — لا يُرسم به محتوى صورة."""
    res = seg[:-4] + '_cap.mp4'
    if os.path.exists(res) and abs(dur(res) - L) < 0.03: return res
    fb = envpaths.font(bold=True)
    cmd = [FF, '-v', 'error', '-y', '-i', seg]; flt = []; last = '[0:v]'; k = 0

    def card(lines, name):
        W, H = 1920, 1080
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        y = H * 0.36
        for txt, size, col in lines:
            f = envpaths.arfont(size, path=fb); t = envpaths.ar(txt); tw = d.textlength(t, font=f)
            for r in (10, 7, 4):
                sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(sh).text(((W - tw) / 2, y), t, font=f, fill=(0, 0, 0, 90))
                im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(r)))
            d = ImageDraw.Draw(im); d.text(((W - tw) / 2, y), t, font=f, fill=col)
            y += size * 1.35
        p = os.path.join(WORK, name); im.save(p); return p

    ti = s.get('title') if not kinetic.has_fx(s) else None   # العنوان صار ضربةً في kinetic (title_els)؛ هنا العدّاد وحده
    # ⛔ أمر المالك 2026-10-04: العنوان بطاقةٌ من كوديكس (tools/cards.py) — لا يُرسم هنا، والغائبة يُتخطّى عنصرها
    spec = next((c for c in cards.shot_cards(s, {}) if c['role'] == 'title'), None) if ti else None
    tim = kinetic.card(PROJ, spec['key']) if spec else None
    if ti and tim is not None:
        T = (max(0.0, word_time(s, ti)) if ti.get('word') else float(ti.get('at', 0.3))) + HEAD
        tim = kinetic.fit(tim, 1500, 420)
        full = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); full.alpha_composite(tim, ((1920 - tim.width) // 2, int(1080 * 0.36)))
        tp = os.path.join(WORK, 'title_%s.png' % s['id']); full.save(tp)
        cmd += ['-loop', '1', '-t', '%.3f' % L, '-i', tp]; k += 1
        flt.append('[%d:v]format=rgba,fade=t=in:st=%.2f:d=0.6:alpha=1[t%d]' % (k, T, k))
        flt.append("%s[t%d]overlay=0:0:enable='gte(t,%.2f)'[v%d]" % (last, k, T, k)); last = '[v%d]' % k
    c = s.get('counter')
    if c:
        # إطاراتٌ بـPIL (drawtext لا يصل الحروف العربية وقد لا يوجد): أرقامٌ عربيةٌ مشرقية بمنحنى تباطؤ 1-(1-x)^3
        a, b = int(c['from']), int(c['to']); st = float(c.get('start', 0.4)); L = float(c.get('secs', 4.5))
        fdir = os.path.join(WORK, 'cnt_%s' % s['id']); os.makedirs(fdir, exist_ok=True)
        f = envpaths.arfont(150, path=fb); fs = envpaths.arfont(80, path=fb)
        IND = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
        n = int(round((span - st) * 25)) + 1
        for i in range(n):
            x = min(1.0, (i / 25.0) / L); yr = int(round(a - (a - b) * (1 - (1 - x) ** 3)))
            im = Image.new('RGBA', (1920, 340), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            t1 = envpaths.ar(str(yr).translate(IND) + ' ' + c.get('suffix', 'م'))
            rows = [(t1, f, (244, 214, 140, 255), 20)]
            if c.get('then') and x >= 1.0: rows.append((envpaths.ar(c['then']), fs, (255, 255, 255, 240), 205))
            for t, ff, col, y in rows:
                tw = d.textlength(t, font=ff)
                for dx, dy in ((-4, 0), (4, 0), (0, -4), (0, 4), (3, 3)):
                    d.text(((1920 - tw) / 2 + dx, y + dy), t, font=ff, fill=(0, 0, 0, 170))
                d.text(((1920 - tw) / 2, y), t, font=ff, fill=col)
            im.save(os.path.join(fdir, '%04d.png' % i))
        k += 1
        cmd += ['-framerate', '25', '-i', os.path.join(fdir, '%04d.png')]
        flt.append('[%d:v]format=rgba,setpts=PTS+%.3f/TB,fade=t=in:st=%.2f:d=0.3:alpha=1[c%d]' % (k, st + HEAD, st + HEAD, k))
        flt.append("%s[c%d]overlay=0:H*0.34:eof_action=repeat:enable='gte(t,%.2f)'[w%d]" % (last, k, st + HEAD, k)); last = '[w%d]' % k
    if not flt:
        return seg                                   # بطاقةٌ غائبة ولا عدّاد: المقطع كما هو
    sp.run(cmd + ['-filter_complex', ';'.join(flt), '-map', last, '-frames:v', str(int(round(L * 25)))] + ENC + [res], check=True)
    return res


# ⛔ أمر المالك 2026-11-27 (إسلام خالد): «مشهدٌ في غير موضعه خطأٌ في المعنى لا يُقبل».
#    أُلغيت قاعدة 2026-10-14 (LIVE_UNTIL=60: استعارة مقطعٍ حيّ من لقطةٍ أخرى لكلّ لقطةٍ ساكنة في الدقيقة الأولى) من جذورها:
#    كانت تُظهر رجل الباب والجاثي والفرسان في مواضع لا تخصّهم. القاعدة الآن بلا استثناء ولا خيار:
#    كلّ لقطةٍ تستعمل مقطعها الحيّ الخاصّ إن وُجد، وإلّا تحريك كاميرا قوياً (kb3d) على صورتها هي؛ ولا تُستعار لقطةٌ أو مقطعٌ من موضعٍ آخر أبداً.
#    حقل clip مسموحٌ فقط لمقطعٍ على الصورة نفسها (جزءٌ لاحقٌ من لقطةٍ قُسمت)، ويُرفض غيره هنا؛ و"live_open" في publish.json يُتجاهَل.
#    والفحص الآليّ بعد الإخراج: tools/shot_image_gate.py (يفشل إن ظهرت صورة لقطةٍ في غير كتلتها).
_pub = json.load(open(P('publish.json'), encoding='utf-8')) if os.path.exists(P('publish.json')) else {}
if _pub.get('live_open'):
    print('⚠️ live_open في publish.json مُلغى منذ 2026-11-27 ويُتجاهَل: لا استعارة مقاطع', flush=True)
_stem = lambda s: os.path.splitext(os.path.basename(image_of(s) or ''))[0].replace('ym_', '')
_borrow = [(x['id'], x['clip']) for x in shots if x.get('clip') and x['clip'] in SHOT and _stem(SHOT[x['clip']]) != _stem(x)]
if _borrow:
    raise SystemExit('⛔ لقطاتٌ تستعير مقطعاً من موضعٍ آخر (أمر المالك 2026-11-27): ' + ', '.join('%s←%s' % b for b in _borrow))

# ② اللقطات + جدول المؤثّرات — كلّ مقطعٍ بمقبضيه: NF[n] + 2×HF إطاراً، وبداية اللقطة فيه عند HEAD
segs, fx = [], []   # fx: (بداية، مدة، ملف، مستوى)
clean = []          # المقاطع قبل الكتابة المتحرّكة والبطاقات — تُصنع منها الريلزات العمودية فلا يُقصّ نصٌّ محروق
# ⭐ أمر المالك 2026-10-03 («لا أكشن»): كان المقطعُ الحيّ يُبطَّأ ×1.4 ليملأ كلاماً أطول، فتصير الخيلُ والسيوف حركةً بطيئةً
#    مائعة. ⇒ لا إبطاء فوق ×1.15، وما زاد يكمله kb3d — والعلاجُ الحقّ لقطاتٌ أقصر (thrill_gate: ≤ 6 ث متوسّطاً).
SLOW_MAX = fill_plan.SLOW_MAX
TL = {}             # بداية كل لقطة ومدتها في الفيلم — يقرؤها mkreel_open.py لقصّ ريلز الافتتاحية
TEXTS = {b['id']: b['text'] for b in blocks}
PHASES = sfx_auto.phases_of(shots, _secs)
# ⭐ أمر 2026-11-22: الارتطام الثقيل يُشتق من مضمون اللقطة (صليل/التحام/حوافر) لا من حقل slam وحده
_heavy = [s['id'] for s in shots if s.get('title')][:1]
for n_, s in enumerate(shots):
    if s['id'] in _heavy:
        continue
    if sfx_auto.is_impact(s, TEXTS, PHASES[n_] if n_ < len(PHASES) else None):
        _heavy.append(s['id'])
    if len(_heavy) >= 3:
        break
if len(_heavy) < 3:
    for n_, s in enumerate(shots):
        if s['id'] in _heavy:
            continue
        ph = PHASES[n_] if n_ < len(PHASES) else None
        if ph == 'battle' and sfx_auto.derive(s, TEXTS, ph) not in ('wind', 'none', None):
            _heavy.append(s['id'])
        if len(_heavy) >= 3:
            break
for _s in shots:
    _s['_tier'] = 'heavy' if _s['id'] in _heavy[:3] else 'medium'
for n, s in enumerate(shots):
    span = NF[n] / 25.0                            # مدّة اللقطة مؤطَّرةً (تختلف عن span_of بأقلّ من نصف إطار)
    L, NT = LEN(n), NF[n] + 2 * HF
    t = FST[n] / 25.0
    out = os.path.join(SEG, 's%03d_v%d.mp4' % (n, kb3d.VERSION))   # بإصدار المجسّم: تغيّره يعيد بناء المقطع
    kl = clip(s['id']); img = image_of(s)
    if not (os.path.exists(out) and abs(dur(out) - L) < 0.03):
        if kl:
            kd = dur(kl)
            if s.get('lipsync') or s.get('end_image'):
                # الشفاه والتحوّل مربوطان ببداية اللقطة ونهايتها: يُصنع الجسم بطول اللقطة ثم يُمدّ المقبضان بالإطار الطرفيّ
                # (الانتقال عند هذين قطعٌ حادّ في plan فلا يظهر المقبض المجمَّد)
                core = out[:-4] + '_core.mp4'
                if s.get('end_image'):
                    sp.run([FF, '-v', 'error', '-y', '-i', kl, '-vf', 'setpts=%.4f*PTS,scale=1920:1080,fps=25' % (span / kd),
                            '-t', '%.3f' % span] + ENC + [core], check=True)
                elif kd >= span - 1.5 and span - kd > 0.04:
                    # ⛔ درس عين جالوت (حكم المالك 2026-09-29): مدُّ الإطار الأخير جمّد الراوي ويده قبل القطع — «طريقة بدائية».
                    #    ⇒ النقص يُملأ بإبطاء آخر ثانيةٍ من المقطع نفسه (الكلام انتهى فيها)، فتبقى الحركة حيّةً حتى القطع.
                    short = span - kd
                    tail = min(1.0, kd)
                    k = (tail + short + 0.05) / tail
                    sp.run([FF, '-v', 'error', '-y', '-i', kl, '-filter_complex',
                            '[0:v]scale=1920:1080,fps=25,split[a][b];[a]trim=0:%.3f,setpts=PTS-STARTPTS[h];'
                            '[b]trim=%.3f,setpts=%.4f*(PTS-STARTPTS),fps=25[t];[h][t]concat=n=2:v=1[v]' % (kd - tail, kd - tail, k),
                            '-map', '[v]', '-t', '%.3f' % span] + ENC + [core], check=True)
                else:
                    sp.run([FF, '-v', 'error', '-y', '-i', kl, '-vf', 'scale=1920:1080,fps=25',
                            '-t', '%.3f' % span] + ENC + [core], check=True)
                sp.run([FF, '-v', 'error', '-y', '-i', core, '-vf', 'tpad=start_mode=clone:start=%d:stop_mode=clone:stop=%d' % (HF, HF + 4),
                        '-frames:v', str(NT)] + ENC + [out], check=True)
            else:
                # المقطع الحيّ من أوّل المقبض، ثم ما لم يُعرض من مقاطع الصورة نفسها، ثم دفعةٌ من آخر إطار (fill_plan)
                parts = FILLS.get(s['id']) or fill_plan.plan([s], {s['id']: L}, {s['id']: kd})[s['id']]
                pcs = []
                for q, (kind, j, st, d, k) in enumerate(parts):
                    pc = '%s_p%d.mp4' % (out[:-4], q)
                    if kind == 'clip':
                        sp.run([FF, '-v', 'error', '-y', '-ss', '%.3f' % st, '-i', clip(j), '-vf',
                                'setpts=%.4f*(PTS-STARTPTS),scale=1920:1080,fps=25,tpad=stop_mode=clone:stop=4' % k,
                                '-frames:v', str(max(1, int(round(d * 25))))] + ENC + [pc], check=True)
                    elif s['id'] in TAIL:
                        kb3d.push_from(TAIL[s['id']], pc, d + 0.12)
                    else:
                        kb3d.render(img, pc, d + 0.12, n, None, s.get('energy', energy(n)), None, s.get('move3d'), s.get('ease') or 'soft')
                    pcs.append(pc)
                lst = out[:-4] + '.txt'
                open(lst, 'w', encoding='utf-8').write(''.join("file '%s'\n" % x.replace('\\', '/') for x in pcs))
                sp.run([FF, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-vf', 'fps=25,tpad=stop_mode=clone:stop=4',
                        '-frames:v', str(NT)] + ENC + [out], check=True)
        elif s.get('map'):
            # ⭐ خريطة المعركة الحيّة: لوحٌ مائل، وكاميرا نحو الالتحام، وسهمٌ يُكشف مع فعله المنطوق، ورمزٌ ينبض عند ذكره
            # والمحرّك اختياريّ: "engine": "remotion" (أمر المالك 2026-12-19)، ويرجع إلى battlemap عند أيّ عطل
            import remotion_scene
            eng = 'rm' if remotion_scene.wanted(s) else ''
            an = P('anim', '%s.map%d%s.mp4' % (s['id'], battlemap.VERSION, eng))
            if not (os.path.exists(an) and dur(an) >= L - 0.02):
                remotion_scene.render_or_fallback(PROJ, s, an, L + 0.04, HEAD, kinetic.shot_word_times(PROJ, s, TEXTS, durs, GAP))
            sp.run([FF, '-v', 'error', '-y', '-i', an, '-vf', 'tpad=stop_mode=clone:stop=4,fps=25',
                    '-frames:v', str(NT)] + ENC + [out], check=True)
        else:
            an = ANIM(s)
            if not (os.path.exists(an) and dur(an) >= L - 0.02) or need_matte(s):
                kb3d.render(img, an, L + 0.04, n, None, s.get('energy', energy(n)), MATTE(s), s.get('move3d'), s.get('ease') or 'soft')
            sp.run([FF, '-v', 'error', '-y', '-i', an, '-vf', 'tpad=stop_mode=clone:stop=4,fps=25',
                    '-frames:v', str(NT)] + ENC + [out], check=True)
    clean.append(out)
    if s.get('overlays'):                          # زرّ الاشتراك والجرس لحظةَ نطق كلمتهما (الزلاقة)
        out = overlay(s, out, span, L)
    if s.get('title') or s.get('counter'):         # بطاقةُ الاسم لحظةَ كشفه وعدّادُ السنين في العودة إلى الماضي (عين جالوت)
        out = captions(s, out, span, L)
    if kinetic.has_fx(s):                          # الكتابة المتحرّكة كلمةً كلمة والضربات والبطاقات (الأرك)
        mt = MATTE(s) if not kl else None                # القناع للّقطة المجسّمة وحدها (المقطع الحيّ بلا عمقٍ إطاراً بإطار)
        out = kinetic.apply(PROJ, s, out, span, TEXTS, durs, GAP, WORK, ENC, HEAD, L, mt if mt and os.path.exists(mt) else None)
    segs.append(out)
    # صوتُ Kling الطبيعي (إن اجتاز الفحص) وإلا مؤثّرُ المكتبة
    if CUES is not None:
        # ⭐ عمّورية 2026-12-21: لا صمت رقميّ بين الجمل، فللمشهد جوّ تحت الكلام نحو −30 dB. وخيبر 2026-12-22: كان الجوّ ملفّاً
        #    عشوائياً لكلّ لقطة من كلمةٍ في نصّها، فسُمعت سيوفٌ وجموعٌ خارج الورقة. الآن مسارٌ واحد من مشاهد الورقة (ambience) في ③ب'
        pass
    elif kl and sfx_ok(kl):
        fx.append((t, min(span, dur(kl)), kl, 0.35))
    else:
        # المؤثّر من الحقل، وإلا يُشتقّ من مضمون اللقطة (tools/sfx_auto.py — مؤتة واليمامة خرجتا بلا sfx فلم يُسمع إلا الريح)
        cat = s.get('sfx') or sfx_auto.derive(s, TEXTS, PHASES[n])
        if cat != 'none':
            c = sfx_auto.files(SFX, cat)
            if c: fx.append((t, span, random.Random(n).choice(c), float(s.get('sfx_vol', 0.22))))
    TL[s['id']] = [round(t, 3), round(span, 3)]
    print('  [%d/%d] %s · %.1f ث · %s' % (n + 1, len(shots), s['id'], span, 'إشارات' if CUES is not None else (s.get('sfx') or sfx_auto.derive(s, TEXTS, PHASES[n]))), flush=True)

json.dump(TL, open(P('timeline.json'), 'w', encoding='utf-8'))
# ②ب الانتقالات المتداخلة بحسب الموقف (أمر المالك 2026-10-04: «صورٌ متداخلة احترافية» — tools/transitions.py)
#    مُجمِّعٌ واحد يقرأ المقاطع بمقابضها ويكتب الفيلم الصامت: عدد الإطارات = مجموع إطارات اللقطات، فالصوت متزامن
print('②ب الانتقالات: %d من %d حدّاً' % (sum(1 for x in TP if x), len(TP)), flush=True)
silent = os.path.join(WORK, 'video_silent.mp4')
# التدريج السينمائيّ بحسب الفصل (tools/look.py) على كلّ إطار — والنسخة النظيفة للريلزات بالتدريج نفسه
_lk = {}
LOOKS = [_lk.setdefault(sec, look.Look(sec)) for sec in SECS]
LOOKS = [look.Exposed(a, b) for a, b in zip(LOOKS, look.exposures(clean, [s.get('file') or s['id'] for s in shots], FF))]
def assembled(parts, out):
    """الوصل نفسه من اللقطات نفسها لا يُعاد: سقوط المزج بعده أو تبديل جملة صوت كان يكلّف ثماني دقائق (بابليون 2026-12-28)."""
    key = hashlib.sha256(json.dumps([[(p, os.stat(p).st_size, os.stat(p).st_mtime_ns) for p in map(str, parts)], NF, TP, SECS,
                                     hashlib.sha256(Path(look.__file__).read_bytes()).hexdigest()], default=str).encode()).hexdigest()
    mark = out + '.key'
    if os.path.exists(out) and os.path.exists(mark) and open(mark).read() == key:
        return sum(NF)
    if os.path.exists(mark):
        os.remove(mark)
    n_ = transitions.assemble(parts, NF, TP, out, ENC, looks=LOOKS)
    open(mark, 'w').write(key)
    return n_


nv = assembled(segs, silent)
# النسخة النظيفة لا يقرؤها إلا قصّ الريلز؛ فيلم بلا ريلز (reels_required: 0) لا يدفع ثمنها
nc = nv if _pub.get('reels_required') == 0 else assembled(clean, os.path.join(WORK, 'video_clean.mp4'))
assert nv == nc == sum(NF), 'عدد إطارات الفيلم لا يساوي مجموع اللقطات (%d، %d، %d)' % (nv, nc, sum(NF))

# ③ المزج: الصوت + الرياح + المؤثّرات (−18dB تقريباً تحت الكلام)
# MONT_MUTE_VOICE=1: عيّنةٌ قبل اكتمال الصوت (أمر المالك 2026-10-04: «عيّنةٌ احترافية… ولو بلا صوت أو جزءٌ منها بلا صوت»):
#   الكلام صمتٌ بطوله وتبقى الرياح والمؤثّرات؛ والتوقيت كلّه من الأصوات المؤقّتة فالكتابة تُكشف بإيقاع الكلام
if os.environ.get('MONT_MUTE_VOICE') == '1':
    voice = os.path.join(WORK, 'voice_muted.wav')
    sp.run([FF, '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', '%.3f' % VD, voice], check=True)
    print('③ الكلام مكتومٌ في المزج (MONT_MUTE_VOICE)', flush=True)
# ③أ ارتطامٌ وحفيف (tools/sfx_synth.py — ضجيجٌ مرشَّح بلا نغمة): حفيفٌ قبل كلّ ضربةٍ مكتوبة وارتطامٌ لحظة هبوطها (الثقيلة أعلى)،
#     وارتطامٌ خفيف للختم، وحفيفٌ تقع ذروته على القطع في الانتقالات الخاطفة، وحفيفٌ عميقٌ طويل عند التعتيم بين الفصول
SB = sfx_synth.bank(WORK)
# إن لم يكتب kinetic ضربات، تُشتق أزمنة ارتطام من المضمون (وإلا بقي الارتطام الثقيل صفراً)
for n, s in enumerate(shots):
    ev = kinetic.EVENTS.setdefault(s['id'], {})
    if ev.get('slam') or CUES is not None:       # في وضع الإشارات لا ارتطام مشتقّ من الكلمات؛ الضربة المكتوبة وحدها
        continue
    for ts, tier in sfx_auto.impact_times(s, span_of(s), TEXTS, PHASES[n] if n < len(PHASES) else None, s.get('_tier', 'medium')):
        ev.setdefault('slam', []).append((ts, tier))
_cats = [s.get('sfx') or sfx_auto.derive(s, TEXTS, PHASES[n] if n < len(PHASES) else None) for n, s in enumerate(shots)]
for _err in sfx_auto.require_layers(_cats, len(shots)):
    raise SystemExit('⛔ ' + _err)
hits, heavy_t = [], []
for n, s in enumerate(shots):
    ev = kinetic.EVENTS.get(s['id']) or {}
    t0 = FST[n] / 25.0
    for x in ev.get('slam', []):
        ts, tier = (x, 'medium') if isinstance(x, (int, float)) else x
        hv = tier == 'heavy'
        hits += [(t0 + ts - 0.30, 'whoosh_fast', 0.34 if hv else 0.24),
                 (t0 + ts + kinetic.IMPACT_AT - 0.02, 'thud', 0.85 if hv else 0.5)]
        if hv:
            heavy_t.append(t0 + ts + kinetic.IMPACT_AT)
    for ts in ev.get('stamp', []):
        hits.append((t0 + ts - 0.02, 'thud_soft', 0.32))
for i, p_ in enumerate(TP):
    if not p_ or CUES is not None:                # حفيفٌ على كلّ قطعٍ كان حشواً؛ في وضع الإشارات لا يُسمع إلا المسوَّغ
        continue
    cut = FST[i + 1] / 25.0
    if p_[0] in ('whip', 'whipr', 'push', 'zoom', 'flash'):
        hits.append((cut - 0.32, 'whoosh_fast', 0.24))          # ذروة الحفيف (62% من 0.55 ث) على القطع
    elif p_[0] == 'fadeblack':
        hits.append((cut - 0.70, 'whoosh_slow', 0.28))
HITS = sfx_synth.mix(hits, VD, SB, os.path.join(WORK, 'hits.wav'))
print('③أ الارتطام والحفيف: %d مؤثّراً (منها %d ثقيلة)' % (len(hits), len(heavy_t)), flush=True)
if _heavy and not heavy_t and CUES is None:
    print('⚠️ لقطات صدام بلا ارتطام ثقيل — راجعة sfx_auto.impact_times', flush=True)
# فحص نغمي محلي لطبقة الارتطام المركّبة (لا جيميناي)
import tonal_gate
if os.path.exists(os.path.join(WORK, 'hits.wav')) and os.environ.get('SKIP_TONAL_GATE') != '1':
    if tonal_gate.check_paths([os.path.join(WORK, 'hits.wav')]):
        tonal_gate.mute_tonal(os.path.join(WORK, 'hits.wav'))
        print('⚠️ كُتمت نوافذ نغمية الشبهة في طبقة الارتطام', flush=True)
# ③ب المزج (بحث 2026-10-04 في تصميم صوت الوثائقيات): جوّ اللقطة يسبقها بنصف ثانية (قطع J)، والرياح والجوّ تنخفض تحت الكلام
#     بضاغطٍ يقوده الكلام نفسه وترتفع بين الجمل، وتصمت قبيل الارتطام الثقيل فيدوّي، ثم تسوية الجهارة إلى −14 LUFS (معيار يوتيوب)
if CUES is not None:
    # ③ب' المزج بالإشارات: مسارٌ واحد مصيَّر مدكوكٌ تحت الكلام (sfx_cues.render) ثم بوّابته، بلا ضجيجٍ ورديّ دائم
    _vp = sfx_cues._pcm(voice)
    STEM = os.path.join(WORK, 'sfx_stem.wav')
    # مواضع تبدّل الصورة: لا يعود مؤثّرٌ في وقفةٍ تعرض مشهداً آخر
    _cuts = [FST[i] / 25.0 for i in range(1, len(shots)) if (shots[i].get('file') or i) != shots[i - 1].get('file')]
    _stem = sfx_cues.render(CUES, blocks, FILM_BT, _vp, STEM, cuts=_cuts)
    AMB = os.path.join(WORK, 'ambience.wav')
    sfx_cues.ambience(CUES, blocks, FILM_BT, _vp, AMB)
    _keys = sfx_cues.key_blocks(CUES, blocks)
    _ks = [FILM_BT[k] for k in _keys if k in FILM_BT]
    _ge = sfx_cues.mix_gate(_vp, _stem, _ks)
    if _ge:                                                  # render يصلح مزيجه؛ وما بقي يُكتم في نوافذه ولا يوقف مونتاجاً اكتمل
        _stem, _ = sfx_cues.heal(_vp, _stem, _ks)
        sfx_cues.write_wav(STEM, _stem)
        print('⚠️ أُصلح مزيج المؤثّرات: ' + ' · '.join(_ge[:4]), flush=True)
    for _w in (STEM, AMB):                                   # كلّ ملفّ فُحص نغمياً عند إضافته؛ وما اشتُبه به في المزيج يُكتم وحده
        if os.environ.get('SKIP_TONAL_GATE') != '1' and tonal_gate.mute_tonal(_w):
            print('⚠️ كُتمت نوافذ نغمية الشبهة في ' + os.path.basename(_w), flush=True)
    print('③ب\' المؤثّرات بالإشارات: %d إشارة، بوّابة المزج سليمة، وجوّ %d مشهداً' % (len(CUES['cues']), len(CUES.get('ambience') or [1])), flush=True)
inp = [FF, '-v', 'error', '-y', '-i', voice, '-f', 'lavfi', '-t', str(VD), '-i', 'anoisesrc=c=pink:r=48000', '-i', HITS]
flt = ['[0:a]aresample=48000,aformat=channel_layouts=mono,asplit=2[v][vsc]',
       '[1:a]lowpass=520,highpass=60,volume=%s[w]' % ('0.10' if CUES is None else '0'),   # لا ضجيج ورديّ دائم تحت الكلام في وضع الإشارات
       '[2:a]aresample=48000,aformat=channel_layouts=mono[h]']
amb = ['[w]']
for i, (st, d, f, vol) in enumerate(fx):
    inp += ['-stream_loop', '-1', '-i', f]
    k = i + 3
    st2 = max(0.0, st - 0.5); d2 = d + (st - st2)
    flt.append('[%d:a]atrim=0:%.3f,afade=t=in:d=0.5,afade=t=out:st=%.3f:d=0.6,volume=%.2f,adelay=%d|%d,aresample=48000,aformat=channel_layouts=mono[f%d]'
               % (k, d2, max(0, d2 - 0.6), vol, int(st2 * 1000), int(st2 * 1000), i))
    amb.append('[f%d]' % i)
flt.append('%samix=inputs=%d:duration=first:normalize=0[amb]' % (''.join(amb), len(amb)))
dip = '+'.join('between(t,%.3f,%.3f)' % (ht - 0.28, ht) for ht in heavy_t)
flt.append('[amb][vsc]sidechaincompress=threshold=0.025:ratio=5:attack=50:release=450:makeup=1[ambd]')
flt.append("[ambd]volume='max(0.3,1-0.7*(%s))':eval=frame[amb2]" % (dip or '0'))
if CUES is None:
    flt.append('[v][amb2][h]amix=inputs=3:duration=first:normalize=0[a]')
else:                                              # الإشارات فوق فراش الجوّ: كلّ حدثٍ مسمّى يُسمع، والجوّ لا ينقطع
    inp += ['-i', STEM, '-i', AMB]                 # الجوّ مدكوكٌ في sfx_cues.ambience فلا يمرّ بالضاغط ثانيةً
    flt += ['[%d:a]aresample=48000,aformat=channel_layouts=mono[%s]' % (len(fx) + 3 + q, x) for q, x in enumerate(('st', 'sc'))]
    flt.append('[amb2][h][st][sc]amix=inputs=4:duration=first:normalize=0[a];[v]anullsink')
raw = os.path.join(WORK, 'audio_mix.wav')
if CUES is None:
    sp.run(inp + ['-filter_complex', ';'.join(flt), '-map', '[a]', '-c:a', 'pcm_s16le', '-ar', '48000', raw], check=True)
else:                                              # ⭐ الكلام أولاً (أمر المالك 2026-12-29): كل ما سواه يُفسح له في تردداته لحظة نطقه
    OTH = os.path.join(WORK, 'others.wav')
    sp.run(inp + ['-filter_complex', ';'.join(flt), '-map', '[a]', '-c:a', 'pcm_s16le', '-ar', '48000', OTH], check=True)
    import sfx_audible                                       # درس بابليون (2027-01-01): الإفساح وحده أخفى 92 مؤثرًا من 117
    _all, _st, _hh = sfx_cues._pcm(OTH), sfx_cues._pcm(STEM), sfx_cues._pcm(HITS)
    _n = min(len(_vp), len(_all), len(_st), len(_hh))
    _by = {b_['id']: b_ for b_ in blocks}
    _hw = sfx_audible.windows([{'id': c_['id'], 't': sfx_cues.cue_window(c_, FILM_BT, _by)[0]}
                               for c_ in CUES['cues'] if c_.get('event') != 'silence' and not c_.get('silence')], _n / 48000)
    _ot, _ = sfx_audible.lift(_vp[:_n], _st[:_n] + _hh[:_n], _all[:_n] - _st[:_n] - _hh[:_n], _hw)
    for _x in sfx_audible.hits_missing(_vp[:_n], _ot, _hw):
        late_findings.add(PROJ, 'sfx_audible', _x)
    sfx_cues.write_wav(OTH, _ot)
    _n = min(len(_vp), len(_ot))
    sfx_cues.write_wav(raw, (_vp[:_n] + _ot[:_n]) * 0.89)          # هامش للذروة؛ والجهارة يضبطها loudnorm بعده
    _vg = voice_first.gate(_vp, _ot, 48000)
    for _x in _vg:
        late_findings.add(PROJ, 'voice_first', _x)
    print('③ج الكلام أولاً: ' + ('⚠️ ' + ' · '.join(_vg) if _vg else 'لا مؤثّر يغطي الكلام'), flush=True)
mixed = os.path.join(WORK, 'audio_final.m4a')
LN = 'loudnorm=I=-14:TP=-1.0:LRA=11'
if os.environ.get('MONT_MUTE_VOICE') == '1':                   # بلا كلام: لا تُرفع الرياح إلى جهارة الكلام
    sp.run([FF, '-v', 'error', '-y', '-i', raw, '-c:a', 'aac', '-b:a', '192k', mixed], check=True)
else:
    o = sp.run([FF, '-hide_banner', '-nostats', '-i', raw, '-af', LN + ':print_format=json', '-f', 'null', '-'],
               capture_output=True, text=True).stderr
    try:
        mj = json.loads(o[o.rindex('{'):o.rindex('}') + 1])
        LN2 = LN + (':measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true'
                    % (mj['input_i'], mj['input_tp'], mj['input_lra'], mj['input_thresh'], mj['target_offset']))
    except (ValueError, KeyError):
        LN2 = LN
    sp.run([FF, '-v', 'error', '-y', '-i', raw, '-af', LN2 + ',aresample=48000', '-c:a', 'aac', '-b:a', '192k', mixed], check=True)

# ④ الدمج والشعار (⛔ لا فيلم بلا شعار)
lg = os.path.join(WORK, 'logo_round.png')
im = Image.open(LOGO_FILE).convert('RGBA').resize((240, 240), Image.LANCZOS)
m = Image.new('L', (960, 960), 0); ImageDraw.Draw(m).ellipse([8, 8, 952, 952], fill=255)
m = m.filter(ImageFilter.GaussianBlur(5)).resize((240, 240), Image.LANCZOS)
o = Image.new('RGBA', (240, 240), (0, 0, 0, 0)); o.paste(im, (0, 0), m)
o.putalpha(o.split()[3].point(lambda v: int(v * 0.72))); o.save(lg)
final = P('film.mp4')
import master4k
master4k.render(silent, mixed, lg, final, P('film_1080.mp4'))
import media4k_guard
_me = media4k_guard.evaluate_video(media4k_guard.probe(final), 'film', media4k_guard.max_keyframe_gap(final))
if _me:
    late_findings.add(PROJ, 'media4k_guard', ' · '.join(_me))
print('✅ %s | %.2f د | مؤثّرات: %d' % (final, dur(final) / 60, len(CUES['cues']) if CUES is not None else len(fx)), flush=True)
# ⛔ 2026-11-27: صورة كلّ لقطةٍ في كتلتها وحدها — فحصٌ آليّ على الفيلم نفسه
_g = sp.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shot_image_gate.py'), PROJ, P('film_1080.mp4')],
            capture_output=True, text=True)
print(_g.stdout + _g.stderr, flush=True)
if _g.returncode:                                                # الفيلم اكتمل: يُسجَّل الموضع ويُمنع الرفع حتى يُحسم، ولا يضيع الشوط
    late_findings.add(PROJ, 'shot_image_gate', ' · '.join(x for x in (_g.stdout + _g.stderr).splitlines() if '⛔' in x) or 'تعذّر الفحص')
