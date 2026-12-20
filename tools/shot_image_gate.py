# -*- coding: utf-8 -*-
"""⛔ صورة كلّ لقطةٍ في كتلتها وحدها — أمر المالك 2026-11-27 (إسلام خالد): «مشهدٌ في غير موضعه خطأٌ في المعنى لا يُقبل».

الاستعمال: python tools/shot_image_gate.py <proj> [film.mp4]
١) فحصٌ ثابت: لا لقطة تحمل clip من لقطةٍ بصورةٍ أخرى (الاستعارة أُلغيت من mont_hybrid من جذورها).
٢) فحصٌ مرئيّ على الفيلم نفسه: تُؤخذ عيّنات إطاراتٍ عبر نافذة كلّ لقطة كلّها (timeline.json؛ إطارٌ كلّ ثانيةٍ بحدٍّ أقصى 30 عيّنة)
   ويُعتمد الإطار الأعلى شبهًا بمراجع لقطته ممثّلًا لها — فاللقطة المتغيّرة داخل نافذتها لا يمثّلها إطار المنتصف وحده — ثمّ يُقارن
   بمراجع كلّ صورة (الصورة + إطارات مقطعها الحيّ)؛ يفشل إن كان شبهُ الإطار المعتمد بصورة لقطةٍ أخرى يزيد على شبهه بصورته
   بأكثر من MARGIN (الصور المعتمة المتشابهة ≤ 0.14 في القياس).
يخرج بـ1 عند أيّ خطأ."""
import json, os, subprocess as sp, sys, tempfile
import numpy as np
from PIL import Image
MARGIN = 0.20
FF = os.environ.get('FFMPEG', 'ffmpeg')


def feat(im):
    v = np.asarray(im.convert('L').resize((48, 27)), float).ravel(); v -= v.mean()
    n = np.linalg.norm(v); return v / n if n else v


def missing_clips(proj):
    """الفحص الثابت قبل المونتاج (عمّورية 2026-12-20: سقط بعد أربعين دقيقة مونتاج): لقطة «حيّة» بلا مقطع بأيّ اسم."""
    P = lambda *a: os.path.join(proj, *a)
    out = []
    for s in json.load(open(P('shots.json'), encoding='utf-8')):
        if (s.get('kind') or 'live') != 'live' or not s.get('file'):
            continue
        k = os.path.splitext(os.path.basename(s['file']))[0]
        if not any(os.path.exists(P('clips', n + '.mp4')) for n in (s['id'], k, s.get('clip') or s['id'])):
            out.append(s['id'])
    return out


def main(proj, film=None):
    P = lambda *a: os.path.join(proj, *a)
    film = film or P('film.mp4')
    shots = json.load(open(P('shots.json'), encoding='utf-8')); SHOT = {s['id']: s for s in shots}
    tl = json.load(open(P('timeline.json'), encoding='utf-8'))

    def img(s):
        for n in (s['id'], os.path.splitext(s.get('file') or '')[0]):
            for d in ('images', 'img'):
                for e in ('jpg', 'png'):
                    if n and os.path.exists(P(d, '%s.%s' % (n, e))): return P(d, '%s.%s' % (n, e))
    stem = lambda s: os.path.splitext(os.path.basename(img(s) or s['id']))[0]
    errs = ['%s يستعير مقطع %s (صورةٌ أخرى)' % (s['id'], s['clip']) for s in shots
            if s.get('clip') and s['clip'] in SHOT and stem(SHOT[s['clip']]) != stem(s)]
    tmp = tempfile.mkdtemp(prefix='sig_')
    refs = {}
    for s in shots:
        k = stem(s)
        if k in refs or not img(s): continue
        refs[k] = [feat(Image.open(img(s)))]
        c = next((p for p in dict.fromkeys((P('clips', s['id'] + '.mp4'), P('clips', k + '.mp4'))) if os.path.exists(p)), None)
        # أمر المالك 2026-12-19: الربع الباقي بعد تحريك جروك يُحرَّك بالعمق (kb3d) أو يُركَّب (مقارنة/خريطة) بلا مقطع.
        #    هذه مرجعها صورتها وحدها، فحركة العمق صورةٌ تتحرّك؛ واللقطة «الحيّة» بلا مقطع هي الخطأ وحدها (عمّورية 2026-12-20).
        if c is None and (s.get('kind') or 'live') == 'live':
            errs.append('%s بلا مقطع (لا clips/%s.mp4 ولا clips/%s.mp4) — لا مراجع مقطع؛ يفشل الحارس ولا يكتفي بالصورة الثابتة' % (s['id'], s['id'], k))
        if c:
            sp.run([FF, '-v', 'error', '-y', '-i', c, '-vf', 'fps=1,scale=192:-1', os.path.join(tmp, k + '_%02d.png')], check=True)
            refs[k] += [feat(Image.open(os.path.join(tmp, f))) for f in sorted(os.listdir(tmp)) if f.startswith(k + '_')]
    bad = 0
    MAXS = 30  # حدٌّ عمليٌّ لعيّنات نافذة اللقطة الواحدة في الفحص المرئيّ
    for s in shots:
        if s['id'] not in tl or not img(s): continue
        st, du = tl[s['id']][:2]
        k = stem(s)
        rate = 1.0 if du <= MAXS else MAXS / du
        pre = 'w_%s_' % s['id']
        for old in [f for f in os.listdir(tmp) if f.startswith(pre)]: os.remove(os.path.join(tmp, old))
        sp.run([FF, '-v', 'error', '-y', '-ss', '%.2f' % st, '-i', film, '-t', '%.2f' % du,
                '-vf', 'fps=%s,scale=192:-1' % ('%g' % rate), os.path.join(tmp, pre + '%03d.png')], check=True)
        cand = [(st + i / rate, feat(Image.open(os.path.join(tmp, fn))))
                for i, fn in enumerate(sorted(f for f in os.listdir(tmp) if f.startswith(pre)))]
        if not cand:  # نافذةٌ أقصر من أن تلتقطها العيّنات: إطار المنتصف كما كان
            f = os.path.join(tmp, pre + 'mid.png')
            sp.run([FF, '-v', 'error', '-y', '-ss', '%.2f' % (st + du / 2), '-i', film, '-frames:v', '1', '-vf', 'scale=192:-1', f], check=True)
            cand = [(st + du / 2, feat(Image.open(f)))]
        pick = None
        for t, x in cand:
            sc = {r: max(float(x @ v) for v in vs) for r, vs in refs.items()}
            if pick is None or sc[k] > pick[1][k]: pick = (t, sc)
        t, sc = pick
        best = max(sc, key=sc.get)
        if best != k and sc[best] - sc[k] > MARGIN:
            bad += 1; errs.append('%s عند %.1f ث يشبه صورة %s (%.2f) أكثر من صورته %s (%.2f)' % (s['id'], t, best, sc[best], k, sc[k]))
    for e in errs:
        print('⛔', e)
    print('✅ صورة كلّ لقطةٍ في كتلتها (%d لقطة)' % len(shots) if not errs else '⛔ shot_image_gate: %d خطأ' % len(errs))
    return 1 if errs else 0


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    sys.exit(main(*sys.argv[1:3]))
