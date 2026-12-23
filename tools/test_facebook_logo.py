# -*- coding: utf-8 -*-
"""شعار صفحة فيسبوك بدل شعار القناة في كل نسخة فيسبوك (أمر المالك 2026-12-23)."""
import json, os, shutil, subprocess as sp, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import facebook_cut as fb
import facebook_logo as fl


def grab(video, w, h):
    raw = sp.run(['ffmpeg', '-v', 'error', '-ss', '1', '-i', video, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                 check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3).astype(np.float32)


def corr(crop, logo):
    d = crop.shape[0]
    b = np.asarray(Image.open(logo).convert('RGB').resize((d, d), Image.LANCZOS), np.float32)
    yy, xx = np.mgrid[:d, :d]
    m = (xx - d / 2) ** 2 + (yy - d / 2) ** 2 < (d * 0.47) ** 2
    return float(np.corrcoef(crop[m].ravel(), b[m].ravel())[0, 1])


def seen(frame, x, y, d, logo):
    """أعلى ارتباط حول الموضع: التصغير إلى 1080 يزيح القرص كسراً من البكسل."""
    return max(corr(frame[y + j:y + j + d, x + i:x + i + d], logo) for i in range(-2, 3) for j in range(-2, 3))


@unittest.skipUnless(shutil.which('ffmpeg'), 'ffmpeg')
class FacebookLogo(unittest.TestCase):
    def film(self, w, h, box, logo, alpha=0.72):
        """فيديو متحرك المشهد عليه شعار القناة كما يحفره المونتاج."""
        d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, d, True)
        x, y, s = box
        im = Image.open(os.path.join(fl.ROOT, logo)).convert('RGBA').resize((s, s), Image.LANCZOS)
        m = Image.new('L', (s, s), 0); ImageDraw.Draw(m).ellipse([1, 1, s - 2, s - 2], fill=int(255 * alpha)); im.putalpha(m)
        p = os.path.join(d, 'l.png'); im.save(p)
        sp.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=s=%dx%d:r=25:d=2' % (w, h), '-i', p, '-f', 'lavfi', '-i', 'sine=d=2',
                '-filter_complex', '[0:v][1:v]overlay=%d:%d[v]' % (x, y), '-map', '[v]', '-map', '2:a', '-shortest', '-preset', 'ultrafast',
                '-c:v', 'libx264', '-c:a', 'aac', os.path.join(d, 'film_1080.mp4')], check=True)
        return d

    def test_approved_logo(self):
        self.assertTrue(os.path.isfile(fl.source()))

    def test_every_known_place_and_channel_is_found(self):
        for (w, h), boxes in fl.PLACES.items():
            for box, logo in zip(boxes, fl.CHANNEL_LOGOS):
                with self.subTest(box=box, logo=logo):
                    d = self.film(w, h, box, logo, 0.72 if w > h else 1)
                    self.assertEqual(fl.locate(os.path.join(d, 'film_1080.mp4')), (box, True))

    def test_no_logo_is_reported(self):
        d = self.film(1920, 1080, fl.PLACES[(1920, 1080)][0], fl.CHANNEL_LOGOS[0], 0)
        self.assertFalse(fl.locate(os.path.join(d, 'film_1080.mp4'))[1])

    def test_film_cut_shows_page_logo_only(self):
        box = fl.PLACES[(1920, 1080)][0]
        d = self.film(1920, 1080, box, fl.CHANNEL_LOGOS[0])
        json.dump([{'id': 'd_001', 'text': 'نص قصير'}], open(os.path.join(d, 'blocks.json'), 'w'))
        json.dump({'d_001': [0.1, 1.8]}, open(os.path.join(d, 'film_bt.json'), 'w'))
        out = grab(fb.run(d)[0], 1080, 1350)
        k = 1080 / 1920; s = round(box[2] * k) + 4
        x, y = round(box[0] * k) - 2, round((1350 - 607.5) / 2 + box[1] * k) - 2
        self.assertGreater(seen(out, x, y, s, fl.source()), 0.9)
        self.assertLess(seen(out, x, y, s, os.path.join(fl.ROOT, fl.CHANNEL_LOGOS[0])), 0.7)

    def test_reel_swap_keeps_frame(self):
        box = fl.PLACES[(1080, 1920)][0]
        d = self.film(1080, 1920, box, fl.CHANNEL_LOGOS[1], 1)
        out = fl.swap(os.path.join(d, 'film_1080.mp4'), os.path.join(d, 'fb', 'r.mp4'))
        self.assertEqual(fl.probe(out)[:2], (1080, 1920))
        x, y, s = box
        e = round(s * fl.MARGIN)
        self.assertGreater(seen(grab(out, 1080, 1920), x - e, y - e, s + 2 * e, fl.source()), 0.9)
        self.assertEqual(os.listdir(os.path.join(d, 'fb')), ['r.mp4'])


if __name__ == '__main__':
    unittest.main()
