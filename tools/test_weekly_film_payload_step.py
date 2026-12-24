# -*- coding: utf-8 -*-
"""اختبارات خطوة ⑥ (حمولة النشر) و⑤ (الفيلم الكامل) في weekly-film.yml.

السياق: شوط الكهف 239 نجح مونتاجه ④ ومراجعته ⑤ ثم سقطت ⑥ عند
`cp proj/reels/*.mp4` لأن قناة الحكايات بلا ريلزات بقرار المالك
(reels: [] في publish.json)، وكانت ستسقط بعدها عند المصغّرة لأن
الافتراضي thumbs/<slug>-B.png غير موجود ومصغّرة الفيلم الفعلية
film.thumbnail في publish.json. و⑤ كانت لا ترفع الفيلم الكامل
إلا إن قلّ عن 150MB.

الاختبارات تنفّذ سطور الخطوة نفسها المستخرجة من ملف السير على
مشروع وهمي بعيار الكهف، وتثبت التمييز: الشيفرة القديمة تسقط
والمعدّلة تنجح، وفيلمٌ له ريلزات ومصغّرة thumb_main يبقى كما كان.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

WF = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                  '..', '.github', 'workflows', 'weekly-film.yml')


def workflow_text():
    with open(WF, encoding='utf-8') as f:
        return f.read()


def step6_lines():
    t = workflow_text()
    i = t.index('⑥ حمولة النشر المختومة')
    seg = t[i:i + 3200]
    lines = []
    for ln in seg.split('\n'):
        s = ln.strip()
        if s.startswith('python tools/export_audit.py pack') or s.startswith('T=$(python'):
            lines.append(s)
    return lines


def run_step6(proj_publish, proj_files, slug='hikayat-kahf'):
    """ينفّذ سطور ⑥ المستخرجة في مجلد مؤقت فيه proj/ وهمي. يعيد (rc, thumb_T)."""
    lines = step6_lines()
    assert len(lines) == 2, lines
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, 'proj', 'reels'), exist_ok=True)
    os.makedirs(os.path.join(d, 'proj', 'thumbs'), exist_ok=True)
    with open(os.path.join(d, 'proj', 'film.mp4'), 'wb') as f:
        f.write(b'\0' * 16)
    with open(os.path.join(d, 'proj', 'publish.json'), 'w', encoding='utf-8') as f:
        json.dump(proj_publish, f, ensure_ascii=False)
    for rel in proj_files:
        p = os.path.join(d, 'proj', rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'wb') as f:
            f.write(b'\0' * 8)
    script = 'set -euo pipefail\ncd "$1"\nSLUG=%s\n%s\n%s\necho "T=$T"\n' % (
        slug, lines[0].replace('tools/export_audit.py', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'export_audit.py')), lines[1])
    env = dict(os.environ)
    shim = os.path.join(d, 'shim')
    os.makedirs(shim, exist_ok=True)
    os.symlink(sys.executable, os.path.join(shim, 'python'))
    env['PATH'] = shim + os.pathsep + env.get('PATH', '')
    r = subprocess.run(['bash', '-c', script, '_', d],
                       capture_output=True, text=True, env=env)
    thumb = None
    m = re.search(r'^T=(.*)$', r.stdout, re.M)
    if m:
        thumb = m.group(1).strip()
    return r.returncode, thumb, r.stderr


KAHF_PUBLISH = {
    'slug': 'hikayat-kahf',
    'reels': [],
    'film': {'title': 'أين نام أصحاب الكهف؟', 'thumbnail': 'thumbnail.jpg'},
}


def test_kahf_no_reels_thumb_from_film_thumbnail():
    rc, thumb, err = run_step6(KAHF_PUBLISH, ['thumbs/thumbnail.jpg'])
    assert rc == 0, err
    assert thumb == 'thumbs/thumbnail.jpg', thumb


def test_old_step6_would_fail_on_kahf():
    # الصيغة القديمة حرفيًا: بلا تسامح مع غياب الريلز
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, 'proj', 'reels'), exist_ok=True)
    with open(os.path.join(d, 'proj', 'film.mp4'), 'wb') as f:
        f.write(b'\0')
    with open(os.path.join(d, 'proj', 'publish.json'), 'w') as f:
        f.write('{}')
    old = ('set -euo pipefail\ncd "$1"\nmkdir -p pub/reels && '
           'cp proj/film.mp4 proj/publish.json pub/ && cp proj/reels/*.mp4 pub/reels/\n')
    r = subprocess.run(['bash', '-c', old, '_', d], capture_output=True, text=True)
    assert r.returncode != 0 and 'cannot stat' in r.stderr


def test_film_with_reels_and_thumb_main_unchanged():
    pub = {'slug': 'film-x', 'thumb_main': 'thumbs/main.png',
           'reels': [{'id': 'r1'}], 'film': {'thumbnail': 'thumbnail.jpg'}}
    rc, thumb, err = run_step6(pub, ['thumbs/main.png', 'thumbs/thumbnail.jpg',
                                     'reels/r1.mp4'], slug='film-x')
    assert rc == 0, err
    assert thumb == 'thumbs/main.png', thumb


def test_default_thumb_still_last_resort():
    pub = {'slug': 'film-x', 'film': {}}
    rc, thumb, err = run_step6(pub, ['thumbs/film-x-B.png'], slug='film-x')
    assert rc == 0, err
    assert thumb == 'thumbs/film-x-B.png', thumb


def test_film_full_threshold_covers_full_film():
    t = workflow_text()
    m = re.search(r'stat -c%s \$V\)" -lt (\d+)', t)
    assert m, 'سطر film_full غير موجود'
    assert int(m.group(1)) >= 1900000000, m.group(1)


if __name__ == '__main__':
    fns = [v for k, v in sorted(globals().items()) if k.startswith('test_')]
    bad = 0
    for fn in fns:
        try:
            fn()
            print('PASS', fn.__name__)
        except Exception as e:  # noqa: BLE001
            bad += 1
            print('FAIL', fn.__name__, '->', e)
    sys.exit(1 if bad else 0)
