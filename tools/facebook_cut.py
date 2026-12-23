# -*- coding: utf-8 -*-
"""نسختا فيسبوك من الفيلم — طلب المالك 2026-12-20: «نسخة مناسبة للفيس بوك دون أن تضيع الخرائط والتفاصيل».

الاستعمال: python3 tools/facebook_cut.py <proj> [outdir]
يكتب في outdir (افتراضياً <proj>/facebook):
  ⭐ أمر المالك 2026-12-21: «يكفي نسخة 4:5 من الآن فصاعداً بدلاً من نسختين» ⇒ fb_4x5.mp4 وحدها افتراضاً.
  fb_wide.mp4  (لا يُصنع إلا بـFB_WIDE=1) 1920×1080 كما هو، بترجمة محفورة.
  fb_4x5.mp4   1080×1350 للتمرير في الهاتف: الإطار العريض **كاملاً** في الوسط بلا قصّ (الخرائط والبطاقات سليمة)،
               وما فوقه وتحته من الإطار نفسه مموّهاً، والترجمة في الشريط السفليّ خارج الصورة فلا تحجب شيئاً.
  fb.ar.srt    الترجمة مقطّعة جملاً قصيرة على أزمنة الكتل في الفيلم نفسه (film_bt.json من mont_hybrid).
⭐ أمر المالك 2026-12-23: كل نسخة فيسبوك تحمل شعار صفحة الفيسبوك بدل شعار القناة. شعار القناة محفور في الفيلم أصلاً،
  فيُغطّى موضعه تماماً بشعار الصفحة (tools/facebook_logo.py) قبل التمويه والترجمة، فلا يبقى له أثر حتى في الخلفية.
  والريلز العموديّ الجاهز: python3 tools/facebook_logo.py <reel.mp4> <out.mp4>
لماذا ترجمة محفورة: أكثر مشاهدة فيسبوك تبدأ بلا صوت، ومعدّل الإكمال يُقاس من أول ثوانيها.
لا قصّ عموديّ للفيلم كاملاً: القصّ إلى 9:16 يبتر طرفي الخرائط، وهو ما منعه المالك.
"""
import json
import math
import os
import re
import subprocess as sp
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facebook_logo  # noqa: E402
import master4k  # noqa: E402

FF = os.environ.get('FFMPEG', 'ffmpeg')
MAX_WORDS = 8                      # سطرٌ يُقرأ في لمحة على الهاتف
FONT = os.environ.get('FB_FONT', 'Noto Kufi Arabic')
# الخط من المستودع نفسه لا من النظام: بدونه يرسم libass مربعات بدل الحروف (وقع في عمّورية 2026-12-20)
FONTS_DIR = os.environ.get('FB_FONTS_DIR', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'fonts'))
FALLBACK_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets')
DIAC = re.compile(r'[\u064B-\u0652\u0670]')


def ts(s: float) -> str:
    s = max(0.0, s)
    h, m = int(s // 3600), int(s % 3600 // 60)
    return '%02d:%02d:%06.3f' % (h, m, s - h * 3600 - m * 60)


def chunks(text: str, a: float, b: float) -> list:
    """الكتلة تُقطّع عند علامات الوقف أولاً ثم بحدّ MAX_WORDS، وتوزَّع مدّتها على عدد الحروف."""
    # libass لا يعكس «» في السطر العربيّ فيخرج الإغلاق مقلوباً (فحص بدر 2026-12-20)؛ فتُستبدل بعلامة متناظرة
    text = DIAC.sub('', text).replace('…', '،').replace('«', '"').replace('»', '"').strip()
    parts, cur = [], []
    for w in text.split():
        cur.append(w)
        if len(cur) >= MAX_WORDS or w[-1:] in '،.؟!:؛':
            parts.append(' '.join(cur)); cur = []
    if cur:
        parts.append(' '.join(cur))
    tot = sum(len(p) for p in parts) or 1
    out, t = [], a
    for p in parts:
        d = (b - a) * len(p) / tot
        q = p.strip(' ،')
        if q:
            out.append((t, t + d, q))
        elif out:  # جزءٌ من علامة وقفٍ وحدها («…» إسلام خالد 2026-12-21) يُضمّ إلى ما قبله لا سطراً فارغاً
            out[-1] = (out[-1][0], t + d, out[-1][2])
        t += d
    return out


def parse_srt(path: str) -> list:
    """[(بداية، نهاية، نصّ)] من ملفّ SRT."""
    def sec(x):
        h, m, r = x.strip().replace('.', ',').split(':'); a, ms = r.split(',')
        return int(h) * 3600 + int(m) * 60 + int(a) + int(ms) / 1000
    out = []
    for blk in open(path, encoding='utf-8-sig').read().replace('\r', '').strip().split('\n\n'):
        ln = blk.split('\n')
        k = next((i for i, l in enumerate(ln) if '-->' in l), None)
        if k is None:
            continue
        a, b = ln[k].split('-->')
        out.append((sec(a), sec(b), ' '.join(ln[k + 1:]).strip()))
    return out


def srt(proj: str) -> str:
    # أفلام صُنعت خارج المونتاج (إسلام خالد 2026-12-21) بلا film_bt.json: ترجمتها المنشورة captions_ar.srt
    # تُقطَّع بالقاعدة نفسها (بلا تشكيل وجملٌ قصيرة) على أزمنتها
    if not os.path.isfile(os.path.join(proj, 'film_bt.json')) and os.path.isfile(os.path.join(proj, 'captions_ar.srt')):
        rows = []
        for a, b, t in parse_srt(os.path.join(proj, 'captions_ar.srt')):
            rows += chunks(t, a, b)
        return fmt(rows)
    bt = json.load(open(os.path.join(proj, 'film_bt.json'), encoding='utf-8'))
    blocks = [b for b in json.load(open(os.path.join(proj, 'blocks.json'), encoding='utf-8')) if b['id'] in bt]
    rows = []
    for b in blocks:
        rows += chunks(b['text'], *bt[b['id']][:2])
    return fmt(rows)


def fmt(rows: list) -> str:
    lines = []
    for i, (a, e, t) in enumerate(rows, 1):
        lines += [str(i), '%s --> %s' % (ts(a).replace('.', ','), ts(e).replace('.', ',')), t, '']
    return '\n'.join(lines)


# ⭐ قاعدة المالك 2026-12-20: ترميز نسخ فيسبوك H.264 ‏CRF 28 ‏veryfast ‏AAC 128k ‏+faststart، والملف ≤ 100 م.ب
#    (رفض فيسبوك 148 و200 م.ب وقبل 103؛ وعمّورية 4:5 خرجت 84.5 م.ب من 358). إن زاد رُفع CRF درجتين حتى 34 ثم يُسقط.
FB_CRF = 28
FB_MAX_BYTES = 100 * 1000 * 1000
FB_CRF_CEIL = 34
FB_STEP_RATIO = 0.8  # نسبة الحجم بعد رفع CRF درجتين (بدر: 208←161←127)


def fit(render, path, dur=None):
    """يرمّز بقاعدة المالك (CRF 28) ويرفع CRF درجتين حتى 34؛ وإن لم يكفِ السقفُ (أفلام الأرشيف الطويلة: بدر 27.8 د
    بقي 127 م.ب عند CRF 32) فمعدّلٌ محسوب من المدّة يضمن ≤ 100 م.ب، بلا إعادة ترميزٍ لا تكفي."""
    crf = FB_CRF
    while True:
        render(crf)
        size = os.path.getsize(path)
        print('📦 %s: %.1f م.ب (CRF %d)' % (os.path.basename(path), size / 1e6, crf), flush=True)
        if size <= FB_MAX_BYTES:
            return crf
        # كل درجتين تُنقصان الحجم نحو الخُمس؛ فإن لم يبلغ السقفُ المطلوبَ فلا فائدة من ترميزاتٍ بينية
        need = math.ceil(math.log(size / FB_MAX_BYTES) / math.log(1 / FB_STEP_RATIO))
        if crf >= FB_CRF_CEIL or crf + 2 * need > FB_CRF_CEIL:
            break
        crf += 2
    if not dur:
        raise SystemExit('⛔ %s أكبر من 100 م.ب حتى بـCRF %d — فيسبوك يرفضه' % (os.path.basename(path), crf))
    kbps = max(int(FB_MAX_BYTES * 8 * 0.92 / dur / 1000) - 128, 150)
    for _ in range(3):
        mode = '%dk' % kbps
        render(mode)
        size = os.path.getsize(path)
        print('📦 %s: %.1f م.ب (معدّل %s)' % (os.path.basename(path), size / 1e6, mode), flush=True)
        if size <= FB_MAX_BYTES:
            return mode
        kbps = int(kbps * FB_MAX_BYTES / size * 0.95)
    raise SystemExit('⛔ %s أكبر من 100 م.ب حتى بمعدّلٍ محسوب — فيسبوك يرفضه' % os.path.basename(path))


def burn(cmd: list, env: dict) -> None:
    """يحفر الترجمة ويُسقط الخطوة إن لم يجد libass حروفاً عربية (مربّعات عمّورية 2026-12-20)."""
    r = sp.run(cmd, env=env, capture_output=True, text=True)
    log = [l for l in r.stderr.splitlines() if 'fontselect' in l or 'Glyph' in l or 'font' in l.lower() and 'error' in l.lower()]
    for l in log[:6]:
        print('libass:', l.strip())
    if r.returncode:
        print(r.stderr[-3000:]); raise SystemExit('⛔ تعذّر حفر الترجمة')
    def arabic(l):   # حرفٌ عربيّ بلا خطّ = مربّعات؛ أمّا «» ونحوها فيلتمس لها libass خطّاً احتياطياً
        m = re.search(r'Glyph 0x([0-9A-Fa-f]+) not found', l)
        return bool(m) and (0x0600 <= int(m.group(1), 16) <= 0x06FF or 0xFB50 <= int(m.group(1), 16) <= 0xFEFF)
    miss = [l for l in log if arabic(l) or 'failed to find' in l]
    if miss:
        raise SystemExit('⛔ الخطّ بلا حروف عربية — الترجمة ستكون مربّعات: ' + miss[0].strip())


def run(proj: str, outdir: str | None = None) -> list:
    outdir = outdir or os.path.join(proj, 'facebook')
    os.makedirs(outdir, exist_ok=True)
    film = os.path.join(proj, 'film_1080.mp4')           # نسخة 1080 من الإخراج نفسه: فكّ 4K بلا فائدة لإطار 1080
    if not os.path.exists(film):
        film = os.path.join(proj, 'film.mp4')
    sub = os.path.join(outdir, 'fb.ar.srt')
    open(sub, 'w', encoding='utf-8').write(srt(proj))
    esc = sub.replace('\\', '/').replace(':', r'\:').replace("'", r"\'")
    # ⛔ عمّورية 2026-12-20: على العدّاء اختار fontconfig خطّ نظامٍ بلا حروف عربية رغم fontsdir فخرجت مربّعات؛
    #    فيُعزل fontconfig في خطوط المستودع وحدها كما في الاختبار المحلّي الناجح
    # المسار مطلق: fontconfig يحلّ FONTCONFIG_FILE النسبيّ على مجلّد إعداده فلا يجده (عمّورية 2026-12-20)،
    # وAmiri احتياطٌ لما ليس في الكوفي من علامات («»)
    conf = os.path.abspath(os.path.join(outdir, 'fonts.conf'))
    dirs = ''.join('<dir>%s</dir>' % d for d in (FONTS_DIR, FALLBACK_DIR) if os.path.isdir(d))
    open(conf, 'w', encoding='utf-8').write('<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig>'
                                            '%s<cachedir>%s</cachedir></fontconfig>' % (dirs, os.path.abspath(os.path.join(outdir, '.fc'))))
    env = dict(os.environ, FONTCONFIG_FILE=conf)
    fdir = FONTS_DIR.replace('\\', '/').replace(':', r'\:').replace("'", r"\'")
    def enc(mode):
        # mode: عددٌ = CRF (قاعدة المالك)، أو نصّ «NNNk» = معدّلٌ محسوب للأفلام الطويلة
        rate = ['-crf', str(mode)] if isinstance(mode, int) else ['-b:v', mode, '-maxrate', mode, '-bufsize', mode]
        return (['-c:v', 'libx264', '-preset', 'veryfast'] + rate + ['-pix_fmt', 'yuv420p', '-r', '25',
                '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart'])
    def small(mode, sc):
        # بالمعدّل المحسوب (فيلم طويل) يُصغَّر الإطار إلى 720 فيبقى أوضح من 1080 بمعدّلٍ شحيح
        return '' if isinstance(mode, int) else ',' + sc
    dur = float(sp.run([FF.replace('ffmpeg', 'ffprobe'), '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', film],
                       capture_output=True, text=True).stdout.strip() or 0)
    lut = master4k.lut(master4k.lift(film)) if dur else ''       # الإضاءة نفسها التي يخرج بها أصل يوتيوب
    logo = facebook_logo.prepare(film, outdir)                   # شعار الصفحة فوق موضع شعار القناة (أمر المالك 2026-12-23)
    base = "[0:v]" + (lut.rstrip(',') or 'null') + "[lit];" + facebook_logo.overlay('[lit]', '[1:v]', logo) + "[src];[src]"
    # Encoding=-1: اتجاه السطر من نصه؛ بدونه يُرسم السطر من اليسار فتقع النقطة والنقطتان أول الجملة (خيبر 2026-12-22)
    wide = os.path.join(outdir, 'fb_wide.mp4') if os.environ.get('FB_WIDE') == '1' else None
    style_w = "FontName=%s,FontSize=17,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=1,MarginV=38,Encoding=-1" % FONT
    if wide:
        fit(lambda crf: burn([FF, '-nostats', '-v', 'info', '-y', '-i', film, '-i', logo['png'], '-filter_complex', base + "subtitles='%s':fontsdir='%s':force_style='%s'" % (esc, fdir, style_w) + small(crf, 'scale=1280:-2') + '[v]', '-map', '[v]', '-map', '0:a?'] + enc(crf) + [wide], env), wide, dur)
    tall = os.path.join(outdir, 'fb_4x5.mp4')
    # 1080×1350: الإطار العريض 1080×608 في الوسط (y=371)، والخلفية الإطارُ نفسه مكبّراً مموّهاً معتماً، والترجمة تحته
    style_t = "FontName=%s,FontSize=13,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=0,MarginV=50,Encoding=-1" % FONT
    fc = (base + "split[a][b];[a]scale=1080:1350:force_original_aspect_ratio=increase,crop=1080:1350,"
          "boxblur=24:2,eq=brightness=-0.18[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2,"
          "subtitles='%s':fontsdir='%s':original_size=1080x1350:force_style='%s'[v]" % (esc, fdir, style_t))
    fit(lambda crf: burn([FF, '-nostats', '-v', 'info', '-y', '-i', film, '-i', logo['png'], '-filter_complex', fc[:-3] + small(crf, 'scale=864:1080') + '[v]', '-map', '[v]', '-map', '0:a?'] + enc(crf) + [tall], env), tall, dur)
    return [f for f in (wide, tall, sub) if f]


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    for f in run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None):
        print('✅', f)
