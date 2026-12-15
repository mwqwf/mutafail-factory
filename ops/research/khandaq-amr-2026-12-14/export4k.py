# -*- coding: utf-8 -*-
"""إخراج فلم الخندق بدقة 4K لحراس media4k_guard.

يأخذ الفيديو الصامت بلا شعار من المونتاج (work/video_silent.mp4) وصوته (work/audio_final.m4a)،
فيكبّره إلى 3840×2160، ويضع الشعار داخل المنطقة الآمنة الرسمية، ويركّب بطاقات المصادر c1–c3
في أزمنة لقطاتها، ويكتب tv_layout.json بكل نص وبطاقة وشعار وشاشة النهاية.
الاستعمال: python3 export4k.py PROJ [--seconds N]   (N لتجربة مقطع قصير)
"""
import json, os, subprocess as sp, sys
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'tools'))
sys.path.insert(0, TOOLS)
import cards, envpaths, kinetic, media4k_guard  # noqa: E402

PROJ = os.path.abspath(sys.argv[1])
SECS = float(sys.argv[sys.argv.index('--seconds') + 1]) if '--seconds' in sys.argv else None
P = lambda *a: os.path.join(PROJ, *a)
W4, H4 = 3840, 2160
LOGO = (3290, 340, 240)                 # س، ص، ضلع — داخل المنطقة الآمنة (يمين أعلى)
CARD_K, CARD_RIGHT, CARD_BOTTOM = 1.78, 3530, 1480   # تكبير البطاقة (أصغر سطر 49 بكسل ⇐ 87 ≥ 86)، وحدّها الأيمن والأسفل داخل الشريط الآمن (ص 332–1485، س 76–3535)
CARD_SHOTS = {'c1': 'S063', 'c2': 'S091', 'c3': 'S110'}
CARD_IN, CARD_LEN, FADE = 0.3, 3.4, 0.35
END_LEN = 13.0

tl = json.load(open(P('timeline.json'), encoding='utf-8'))
dur = float(sp.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                    P('work', 'video_silent.mp4')], capture_output=True, text=True).stdout)
if SECS:
    dur = min(dur, SECS)
os.makedirs(P('work', 'x4k'), exist_ok=True)



def trim_card(im):
    """بطاقة المصدر مقصوصة إلى لوحتها، ويُحذف الفراغ يسار النصّ (النصّ عربيّ مُحاذى يميناً) مع إبقاء حافّة اللوحة اليسرى."""
    import numpy as np
    im = im.crop(im.getchannel('A').getbbox())
    a = np.asarray(im).astype(int)
    ink = (a[..., 3] > 200) & (((a[..., 0] > 200) & (a[..., 1] > 200) & (a[..., 2] > 200)) |
                               ((a[..., 0] > 180) & (a[..., 1] > 140) & (a[..., 2] < 120)))
    left = int(np.where(ink.any(0))[0].min())
    EDGE, PAD = 44, 70
    cut = left - PAD
    if cut <= EDGE + 10:
        return im
    out = Image.new('RGBA', (im.width - cut + EDGE, im.height), (0, 0, 0, 0))
    out.paste(im.crop((0, 0, EDGE, im.height)), (0, 0))
    out.paste(im.crop((cut, 0, im.width, im.height)), (EDGE, 0))
    return out


# الشعار: نفس معالجة mont_hybrid (دائريّ، 72٪) بضلع 240
s = LOGO[2]
im = Image.open(envpaths.logo(required=True)).convert('RGBA').resize((s, s), Image.LANCZOS)
m = Image.new('L', (s * 4, s * 4), 0); ImageDraw.Draw(m).ellipse([8, 8, s * 4 - 8, s * 4 - 8], fill=255)
m = m.filter(ImageFilter.GaussianBlur(6)).resize((s, s), Image.LANCZOS)
lg = Image.new('RGBA', (s, s), (0, 0, 0, 0)); lg.paste(im, (0, 0), m)
lg.putalpha(lg.split()[3].point(lambda v: int(v * 0.72)))
lgp = P('work', 'x4k', 'logo240.png'); lg.save(lgp)

elements = [{'id': 'logo', 'kind': 'logo', 'box': [LOGO[0], LOGO[1], s, s]}]
inputs = ['-i', P('work', 'video_silent.mp4'), '-i', P('work', 'audio_final.m4a'), '-loop', '1', '-i', lgp]
flt = ['[0:v]scale=%d:%d:flags=lanczos,setsar=1[b0]' % (W4, H4)]
cur = 'b0'
for n, (key, sid) in enumerate(CARD_SHOTS.items()):
    t0 = tl[sid][0] + CARD_IN
    if t0 + CARD_LEN > dur:
        continue
    c = trim_card(Image.open(P('cards', key + '.png')).convert('RGBA'))
    k = CARD_K
    c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS)
    cx, cy = CARD_RIGHT - c.width, CARD_BOTTOM - c.height
    cp = P('work', 'x4k', key + '.png'); c.save(cp)
    inputs += ['-loop', '1', '-t', '%.3f' % CARD_LEN, '-i', cp]
    idx = 3 + n
    flt.append('[%d:v]format=rgba,fade=t=in:st=0:d=%.2f:alpha=1,fade=t=out:st=%.2f:d=%.2f:alpha=1,setpts=PTS+%.3f/TB[c%d]'
               % (idx, FADE, CARD_LEN - FADE, FADE, t0, n))
    flt.append('[%s][c%d]overlay=%d:%d:eof_action=pass:format=auto[b%d]' % (cur, n, cx, cy, n + 1))
    cur = 'b%d' % (n + 1)
    elements.append({'id': key, 'kind': 'card', 'box': [cx, cy, c.width, c.height],
                     'text_height_px': round(49 * k), 't': [round(t0, 2), round(t0 + CARD_LEN, 2)]})
flt.append('[2:v]format=rgba[lg]')
flt.append('[%s][lg]overlay=%d:%d:shortest=1:format=auto,format=yuv420p[v]' % (cur, LOGO[0], LOGO[1]))

# عناوين الفصول المطبوعة في المونتاج (kinetic.chapter_els: أعلى الوسط، ص=60 بدقة 1080)
secs = json.load(open(P('sections.json'), encoding='utf-8'))
shots = json.load(open(P('shots.json'), encoding='utf-8'))
first = {x['id']: x['title'] for x in secs[1:]}
for sh in shots:
    b = (sh.get('blocks') or [None])[0]
    if b in first:
        title = first.pop(b)
        key = cards._spec('chapter', 'chapter', cards.plain(title), cards.WIDE)['key']
        ci = kinetic.card(PROJ, key)
        if ci is None:
            continue
        ci = kinetic.fit(ci, 1400, 110)
        x = 960 - ci.width / 2
        elements.append({'id': key, 'kind': 'text', 'title': title,
                         'box': [round(x * 2), 120, ci.width * 2, ci.height * 2],
                         'text_height_px': ci.height * 2, 't': round(tl[sh['id']][0], 2)})

layout = {'elements': elements, 'end_screen': {'start': round(dur - END_LEN, 2), 'end': round(dur, 2)}}
json.dump(layout, open(P('tv_layout.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
errs = media4k_guard.evaluate_layout(layout, dur)
for e in errs:
    print('✗', e)
if errs:
    raise SystemExit('⛔ tv_layout يخالف المنطقة الآمنة')

preset = media4k_guard.preset(25).split()
out = P('film_4k.mp4' if not SECS else 'film_4k_test.mp4')
cmd = (['ffmpeg', '-v', 'error', '-stats', '-y'] + inputs +
       ['-filter_complex', ';'.join(flt), '-map', '[v]', '-map', '1:a', '-r', '25', '-preset', 'faster']
       + preset + ['-t', '%.3f' % dur, out])
print(' '.join(cmd[:6]), '…', flush=True)
sp.run(cmd, check=True)
print('✅', out)
