# -*- coding: utf-8 -*-
"""شعار صفحة فيسبوك بدل شعار القناة في كل نسخة فيسبوك — أمر المالك 2026-12-23.

الاستعمال: python3 tools/facebook_logo.py <in.mp4> <out.mp4> [x,y,d]
  يأخذ فيديو جاهزاً (ريلزاً عمودياً أو غيره) ويُخرجه بالإطار نفسه وشعار الصفحة مكان شعار القناة.
  x,y,d: موضع شعار القناة وقطره ببكسلات الفيديو؛ يلزم إن وضعته أداة لا يعرفها PLACES.
ونسخة الفيلم 4:5 تستعمل prepare وoverlay من tools/facebook_cut.py.

شعار القناة محفور في الفيديو شبه شفاف، فلا يُزال بل يُغطّى بقرص معتم أوسع منه قليلاً. وموضعه يُعرف بمطابقة
شعاري القناتين على متوسط إطارات من الفيديو: المشهد يتغيّر والشعار ثابت.
"""
import hashlib
import json
import os
import subprocess as sp
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

import film_checks  # noqa: E402
from envpaths import FF, FP  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHANNEL_LOGOS = ('assets/logo.png', 'ops/branding/2026-11-27-v2/hikayat/hikayat_youtube_icon_800x800.png')
# مواضع أدوات المصنع (x، y، القطر): الأول هو الافتراضي إن لم يُعرف الشعار
PLACES = {
    (1920, 1080): (film_checks.LOGO, (1754, 46, 120)),               # الحالي، ثم موضعه في الأفلام قبل 2026-12-22
    (1080, 1920): ((485, 1770, 110), (481, 1762, 118)),              # mkreel_film وmkreel_promo، ثم mkreel3d
}
MARGIN = 4 / 120             # زيادة القرص على كل جانب، فتغطّى حافة شعار القناة المنعّمة
MATCH = 0.5                  # حد الارتباط: الشعار الحاضر فوق 0.8 عادةً، والمشهد وحده قرب الصفر


def source() -> str:
    """مسار شعار الصفحة المعتمد، ويسقط إن غاب أو تغيّرت بصمته."""
    with open(os.path.join(ROOT, 'assets', 'branding', 'manifest.json'), encoding='utf-8') as fh:
        cfg = json.load(fh)['facebookPage']
    path = os.path.join(ROOT, cfg['path'])
    if not os.path.isfile(path):
        raise SystemExit('⛔ شعار صفحة فيسبوك غير موجود: ' + cfg['path'])
    with open(path, 'rb') as fh:
        if hashlib.sha256(fh.read()).hexdigest() != cfg['sha256']:
            raise SystemExit('⛔ شعار صفحة فيسبوك لا يطابق المعتمد في assets/branding/manifest.json')
    return path


def disc(d: int) -> Image.Image:
    """شعار الصفحة قرصاً معتماً قطره d."""
    m = Image.new('L', (d * 4, d * 4), 0)
    ImageDraw.Draw(m).ellipse([2, 2, d * 4 - 3, d * 4 - 3], fill=255)
    im = Image.open(source()).convert('RGB').resize((d, d), Image.LANCZOS).convert('RGBA')
    im.putalpha(m.filter(ImageFilter.GaussianBlur(2)).resize((d, d), Image.LANCZOS))
    return im


def probe(video: str) -> tuple:
    j = json.loads(sp.run([FP, '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration',
                           '-of', 'json', video], check=True, capture_output=True, text=True).stdout)
    return j['streams'][0]['width'], j['streams'][0]['height'], float(j['format']['duration'])


def mean_frame(video: str, w: int, h: int, dur: float, n: int = 12) -> np.ndarray:
    acc, got = np.zeros((h, w, 3), np.float32), 0
    for i in range(n):
        raw = sp.run([FF, '-v', 'error', '-ss', '%.3f' % (dur * (i + 0.5) / n), '-i', video, '-frames:v', '1',
                      '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(raw) == w * h * 3:
            acc += np.frombuffer(raw, np.uint8).reshape(h, w, 3); got += 1
    if not got:
        raise SystemExit('⛔ لا إطار يُقرأ من ' + video)
    return acc / got


def score(frame: np.ndarray, box: tuple) -> float:
    """أعلى ارتباط بين ما في القرص وشعاري القناتين."""
    x, y, d = box
    crop = frame[y:y + d, x:x + d]
    if crop.shape[:2] != (d, d):
        return 0.0
    yy, xx = np.mgrid[:d, :d]
    inside = (xx - d / 2) ** 2 + (yy - d / 2) ** 2 < (d * 0.47) ** 2
    a = crop[inside].ravel()
    best = 0.0
    for p in CHANNEL_LOGOS:
        with Image.open(os.path.join(ROOT, p)) as im:
            b = np.asarray(im.convert('RGB').resize((d, d), Image.LANCZOS), np.float32)[inside].ravel()
        if a.std() > 1:
            best = max(best, float(np.corrcoef(a, b)[0, 1]))
    return best


def locate(video: str) -> tuple:
    """(الموضع ببكسلات الفيديو، أوُجد شعار القناة فيه)."""
    w, h, dur = probe(video)
    ref = min(PLACES, key=lambda r: abs(r[0] / r[1] - w / h))
    k = w / ref[0]
    boxes = [tuple(round(v * k) for v in b) for b in PLACES[ref]]
    frame = mean_frame(video, w, h, dur)
    got = [score(frame, b) for b in boxes]
    i = int(np.argmax(got))
    print('🔎 شعار القناة: %s' % '، '.join('%s=%.2f' % (b, s) for b, s in zip(boxes, got)), flush=True)
    return (boxes[i], True) if got[i] >= MATCH else (boxes[0], False)


def prepare(video: str, workdir: str, box: tuple | None = None) -> dict:
    """يكتب قرص شعار الصفحة بالقياس المناسب للفيديو ويعيد {png, x, y}."""
    if box is None:
        box, found = locate(video)
        if not found:
            print('::warning::لم يُعرف موضع شعار القناة في %s؛ وُضع شعار الصفحة في الموضع المعتاد، فعاين الناتج'
                  % os.path.basename(video), flush=True)
    x, y, d = box
    e = max(1, round(d * MARGIN))
    png = os.path.join(workdir, 'fb_logo.png')
    disc(d + 2 * e).save(png)
    return {'png': png, 'x': x - e, 'y': y - e}


def overlay(video: str, logo: str, at: dict) -> str:
    return '%s%soverlay=%d:%d:format=auto' % (video, logo, at['x'], at['y'])


def swap(src: str, out: str, box: tuple | None = None) -> str:
    """الفيديو نفسه بشعار الصفحة، بترميز فيسبوك وسقف حجمه (قاعدة المالك 2026-12-20)."""
    import facebook_cut
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    at = prepare(src, os.path.dirname(os.path.abspath(out)), box)

    def render(mode):
        rate = ['-crf', str(mode)] if isinstance(mode, int) else ['-b:v', mode, '-maxrate', mode, '-bufsize', mode]
        sp.run([FF, '-v', 'error', '-y', '-i', src, '-i', at['png'], '-filter_complex', overlay('[0:v]', '[1:v]', at) + '[v]',
                '-map', '[v]', '-map', '0:a?', '-c:v', 'libx264', '-preset', 'veryfast'] + rate +
               ['-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', out], check=True)
    try:
        facebook_cut.fit(render, out, probe(src)[2])
    finally:
        os.remove(at['png'])
    return out


if __name__ == '__main__':
    if len(sys.argv) not in (3, 4):
        print(__doc__); sys.exit(2)
    print('✅', swap(sys.argv[1], sys.argv[2], tuple(int(v) for v in sys.argv[3].split(',')) if len(sys.argv) == 4 else None))
