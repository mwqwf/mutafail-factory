# -*- coding: utf-8 -*-
"""اختبارات حارس صورة اللقطة (shot_image_gate) — إصلاح 2026-12-18 بأمر المالك:
١) مراجع اللقطة تُبنى من مقطعها ولو اختلف اسم صورتها عن معرّفها (صور b01 ومقاطع s01 — حالة الكهف).
٢) لقطةٌ بلا مقطع بأيّ اسم تُفشل الحارس بصوتٍ عالٍ ولا يُكتفى بصورتها الثابتة.
٣) اصطلاح التسمية الموثّق (الصورة والمقطع بمعرّف اللقطة) يبقى مجتازًا كما كان.
٤) إصلاح «أفضل إطار من النافذة» (أمر المالك 2026-12-18 بعد شوط الكهف 237): لقطةٌ متغيّرة داخل نافذتها
   يُسقطها إطار المنتصف وحده وتجيزها عيّنات النافذة بأفضل إطار — محاكاة s01.
٥) لقطةٌ مستعارةٌ فعلًا (كلّ إطارات نافذتها من محتوى لقطةٍ أخرى) تبقى ساقطة — التمييز محفوظ."""
import contextlib
import io
import json
import os
import shutil
import subprocess as sp
import sys
import tempfile
import unittest

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shot_image_gate as sig

FF = os.environ.get('FFMPEG', 'ffmpeg')
W, H, DUR = 192, 108, 4


def pattern(kind, path):
    """نقشان متعامدان تقريبًا في ميزة الحارس: A أبيض يسارًا، B أبيض أعلى."""
    im = Image.new('L', (W, H), 0)
    px = im.load()
    for y in range(H):
        for x in range(W):
            on = (x < W // 2) if kind == 'A' else (y < H // 2)
            px[x, y] = 255 if on else 0
    im.convert('RGB').save(path)


def clip_from(png, out):
    sp.run([FF, '-v', 'error', '-y', '-loop', '1', '-i', png, '-t', str(DUR),
            '-r', '10', '-pix_fmt', 'yuv420p', '-c:v', 'libx264', out], check=True)


def film_from(clips, out):
    lst = out + '.txt'
    with open(lst, 'w') as f:
        for c in clips:
            f.write("file '%s'\n" % os.path.abspath(c))
    sp.run([FF, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst,
            '-c', 'copy', out], check=True)


class ShotImageGateTest(unittest.TestCase):
    def setUp(self):
        self.proj = tempfile.mkdtemp(prefix='sig_test_')
        self.addCleanup(shutil.rmtree, self.proj, True)
        for d in ('images', 'clips'):
            os.makedirs(os.path.join(self.proj, d))
        self.pngA = os.path.join(self.proj, 'patA.png')
        self.pngB = os.path.join(self.proj, 'patB.png')
        pattern('A', self.pngA)
        pattern('B', self.pngB)

    def P(self, *a):
        return os.path.join(self.proj, *a)

    def write_meta(self, shots, timeline):
        json.dump(shots, open(self.P('shots.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        json.dump(timeline, open(self.P('timeline.json'), 'w', encoding='utf-8'))

    def run_gate(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = sig.main(self.proj)
        return rc, buf.getvalue()

    def clip_dur(self, png, out, dur):
        sp.run([FF, '-v', 'error', '-y', '-loop', '1', '-i', png, '-t', str(dur),
                '-r', '10', '-pix_fmt', 'yuv420p', '-c:v', 'libx264', out], check=True)

    def test_refs_from_clips_named_by_shot_id(self):
        # حالة الكهف: الصور b01/b02 بصورتين متبادلتين، والمقاطع s01/s02 بمعرّف اللقطة.
        # بالصورة الثابتة وحدها يفشل الفحص (إطار s01 يشبه صورة b02)؛ بمراجع المقطع يجتاز.
        shutil.copy(self.pngB, self.P('images', 'b01.jpg'))
        shutil.copy(self.pngA, self.P('images', 'b02.jpg'))
        clip_from(self.pngA, self.P('clips', 's01.mp4'))
        clip_from(self.pngB, self.P('clips', 's02.mp4'))
        film_from([self.P('clips', 's01.mp4'), self.P('clips', 's02.mp4')], self.P('film.mp4'))
        self.write_meta([{"id": "s01", "file": "b01.jpg"}, {"id": "s02", "file": "b02.jpg"}],
                        {"s01": [0.0, DUR], "s02": [float(DUR), DUR]})
        rc, out = self.run_gate()
        self.assertEqual(rc, 0, out)

    def test_missing_clip_fails_loudly(self):
        # لقطةٌ صورتها موجودة وفيلمها يطابقها، لكن لا مقطع لها بأيّ اسم:
        # الحارس يفشل بخطأٍ صريح يسمّي اللقطة بدل التدهور الصامت.
        shutil.copy(self.pngA, self.P('images', 'b01.jpg'))
        clip_from(self.pngA, self.P('film.mp4'))
        self.write_meta([{"id": "s01", "file": "b01.jpg"}], {"s01": [0.0, DUR]})
        rc, out = self.run_gate()
        self.assertEqual(rc, 1, out)
        self.assertIn('s01', out)
        self.assertIn('بلا مقطع', out)

    def test_depth_motion_shot_without_clip_passes(self):
        """أمر المالك 2026-12-19: ربع اللقطات بحركة العمق (kb3d) بلا مقطع جروك؛ مرجعها صورتها (عمّورية 2026-12-20)."""
        shutil.copy(self.pngA, self.P('images', 'b01.jpg'))
        clip_from(self.pngA, self.P('film.mp4'))
        self.write_meta([{"id": "s01", "file": "b01.jpg", "kind": "kb3d"}], {"s01": [0.0, DUR]})
        rc, out = self.run_gate()
        self.assertEqual(rc, 0, out)

    def test_conventional_naming_still_passes(self):
        # اصطلاح «إسلام خالد»: الصورة والمقطع بمعرّف اللقطة نفسه — لا انحدار.
        shutil.copy(self.pngA, self.P('images', 's01.jpg'))
        shutil.copy(self.pngB, self.P('images', 's02.jpg'))
        clip_from(self.pngA, self.P('clips', 's01.mp4'))
        clip_from(self.pngB, self.P('clips', 's02.mp4'))
        film_from([self.P('clips', 's01.mp4'), self.P('clips', 's02.mp4')], self.P('film.mp4'))
        self.write_meta([{"id": "s01"}, {"id": "s02"}],
                        {"s01": [0.0, DUR], "s02": [float(DUR), DUR]})
        rc, out = self.run_gate()
        self.assertEqual(rc, 0, out)

    def test_changing_shot_passes_by_best_frame(self):
        # محاكاة s01 (شوط الكهف 237): لقطةٌ متغيّرة داخل نافذتها — أوّل نافذتها يطابق صورتها
        # وآخرها يشبه صورة لقطةٍ أخرى منافسة، فإطار المنتصف وحده يُسقطها بقاعدة الاستعارة،
        # وأفضل إطارٍ في النافذة يجيزها.
        shutil.copy(self.pngA, self.P('images', 'b01.jpg'))
        shutil.copy(self.pngB, self.P('images', 'b02.jpg'))
        clip_from(self.pngA, self.P('clips', 's01.mp4'))
        clip_from(self.pngB, self.P('clips', 's02.mp4'))
        segA, segB, segC = self.P('segA.mp4'), self.P('segB.mp4'), self.P('segC.mp4')
        self.clip_dur(self.pngA, segA, 2.5)
        self.clip_dur(self.pngB, segB, 3.5)
        self.clip_dur(self.pngB, segC, DUR)
        film_from([segA, segB, segC], self.P('film.mp4'))
        self.write_meta([{"id": "s01", "file": "b01.jpg"}, {"id": "s02", "file": "b02.jpg"}],
                        {"s01": [0.0, 6.0], "s02": [6.0, float(DUR)]})
        # إثبات أنّ إطار المنتصف وحده كان سيُسقط s01 بقاعدة الاستعارة نفسها وبميزة الحارس نفسها:
        mid = self.P('mid.png')
        sp.run([FF, '-v', 'error', '-y', '-ss', '3.0', '-i', self.P('film.mp4'),
                '-frames:v', '1', '-vf', 'scale=192:-1', mid], check=True)
        x = sig.feat(Image.open(mid))
        own = float(x @ sig.feat(Image.open(self.pngA)))
        other = float(x @ sig.feat(Image.open(self.pngB)))
        self.assertGreater(other - own, sig.MARGIN)
        rc, out = self.run_gate()
        self.assertEqual(rc, 0, out)

    def test_fully_borrowed_shot_still_fails(self):
        # لقطةٌ مستعارةٌ فعلًا: كلّ إطارات نافذتها في الفيلم من محتوى لقطةٍ أخرى،
        # فلا ينقذها أفضل إطارٍ في النافذة — تبقى ساقطة ويسمّي الخطأ اللقطة والصورة المستعارة.
        shutil.copy(self.pngA, self.P('images', 'b01.jpg'))
        shutil.copy(self.pngB, self.P('images', 'b02.jpg'))
        clip_from(self.pngA, self.P('clips', 's01.mp4'))
        clip_from(self.pngB, self.P('clips', 's02.mp4'))
        segB1, segB2 = self.P('segB1.mp4'), self.P('segB2.mp4')
        self.clip_dur(self.pngB, segB1, 6)
        self.clip_dur(self.pngB, segB2, DUR)
        film_from([segB1, segB2], self.P('film.mp4'))
        self.write_meta([{"id": "s01", "file": "b01.jpg"}, {"id": "s02", "file": "b02.jpg"}],
                        {"s01": [0.0, 6.0], "s02": [6.0, float(DUR)]})
        rc, out = self.run_gate()
        self.assertEqual(rc, 1, out)
        self.assertIn('s01', out)
        self.assertIn('b02', out)


if __name__ == '__main__':
    unittest.main()
