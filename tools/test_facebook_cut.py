# -*- coding: utf-8 -*-
"""نسختا فيسبوك (أمر المالك 2026-12-20): الترجمة على أزمنة الكتل في الفيلم، بلا تشكيل، وجمل قصيرة؛ و4:5 بالإطار كاملاً."""
import json, os, shutil, subprocess as sp, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facebook_cut as fb


class FacebookCut(unittest.TestCase):
    def test_chunks_follow_film_times_without_diacritics(self):
        rows = fb.chunks('فَلَمَّا بَلَغَهَا الْمُعْتَصِمُ دَارَ حَوْلَهَا، وَقَسَمَ أَبْرَاجَهَا بَيْنَ قُوَّادِهِ', 10.0, 14.0)
        self.assertEqual(rows[0][0], 10.0); self.assertAlmostEqual(rows[-1][1], 14.0)
        self.assertTrue(all(len(t.split()) <= fb.MAX_WORDS for _, _, t in rows))
        self.assertFalse(any(fb.DIAC.search(t) for _, _, t in rows))

    @unittest.skipUnless(shutil.which('ffmpeg'), 'ffmpeg')
    def test_subtitle_font_ships_with_repo(self):
        # عمّورية 2026-12-20: بلا خطّ عربيّ على العدّاء رسم libass مربّعات؛ الخطّ من المستودع ومسار fontsdir في المرشّح
        self.assertTrue(any(f.lower().startswith('notokufiarabic') for f in os.listdir(fb.FONTS_DIR)))
        src = open(fb.__file__, encoding='utf-8').read()
        self.assertEqual(src.count("fontsdir='%s'"), 2)

    def test_owner_encoding_rule_and_size_cap(self):
        # قاعدة المالك 2026-12-20: CRF 28 وveryfast وAAC 128k و+faststart، والملف ≤ 100 م.ب وإلا يُرفع CRF
        src = open(fb.__file__, encoding='utf-8').read()
        for k in ("'veryfast'", "'128k'", "'+faststart'"):
            self.assertIn(k, src)
        self.assertEqual((fb.FB_CRF, fb.FB_MAX_BYTES), (28, 100 * 1000 * 1000))
        d = tempfile.mkdtemp(); p = os.path.join(d, 'x.mp4'); seen = []
        def render(crf):
            seen.append(crf); open(p, 'wb').write(b'0' * (150 if crf < 32 else 50))
        fb.FB_MAX_BYTES, keep = 100, fb.FB_MAX_BYTES
        try:
            self.assertEqual(fb.fit(render, p), 32); self.assertEqual(seen, [28, 30, 32])
        finally:
            fb.FB_MAX_BYTES = keep

    def test_long_film_falls_back_to_computed_bitrate(self):
        # بدر 2026-12-20: 27.8 د بقي 127 م.ب عند CRF 32 فسقط الشوط؛ الآن معدّلٌ من المدّة بعد CRF 28 مباشرة
        d = tempfile.mkdtemp(); p = os.path.join(d, 'x.mp4'); seen = []
        def render(mode):
            seen.append(mode); open(p, 'wb').write(b'0' * (210 if isinstance(mode, int) else 90))
        fb.FB_MAX_BYTES, keep = 100, fb.FB_MAX_BYTES
        try:
            self.assertTrue(str(fb.fit(render, p, 1667.0)).endswith('k'))
            self.assertEqual(seen[0], 28); self.assertEqual(len(seen), 2)
        finally:
            fb.FB_MAX_BYTES = keep

    def test_published_captions_when_no_block_times(self):
        # إسلام خالد 2026-12-21: لا film_bt.json؛ الترجمة المنشورة تُقطَّع بلا تشكيل على أزمنتها
        d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, d, True)
        open(os.path.join(d, 'captions_ar.srt'), 'w', encoding='utf-8').write(
            '1\n00:00:00,000 --> 00:00:04,438\nعَلَى خَيْلِ الْمُشْرِكِينَ كَانَ خَالِدُ بْنُ الْوَلِيدِ…\n\n'
            '2\n00:09:13,723 --> 00:09:19,466\nمِنْ «فَارِسٍ» كَانَ\n')
        out = fb.srt(d)
        self.assertIn('00:00:00,000 -->', out); self.assertIn('--> 00:09:19,466', out)
        self.assertFalse(fb.DIAC.search(out)); self.assertNotIn('«', out)
        self.assertEqual(fb.chunks('…', 1.0, 2.0), [])
        self.assertTrue(all(t for _, _, t in fb.chunks('قال خالد … …', 0.0, 3.0)))

    def test_tall_keeps_whole_frame(self):
        d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, d, True)
        sp.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=s=640x360:r=25:d=2', '-f', 'lavfi', '-i', 'sine=d=2',
                '-shortest', '-c:v', 'libx264', '-c:a', 'aac', os.path.join(d, 'film.mp4')], check=True)
        json.dump([{'id': 'd_001', 'text': 'نَصٌّ قَصِيرٌ'}], open(os.path.join(d, 'blocks.json'), 'w'), ensure_ascii=False)
        json.dump({'d_001': [0.1, 1.8]}, open(os.path.join(d, 'film_bt.json'), 'w'))
        out = fb.run(d)
        # أمر المالك 2026-12-21: نسخة 4:5 وحدها افتراضاً، بلا عريضة
        self.assertFalse(any(f.endswith('fb_wide.mp4') for f in out))
        tall, srt = out
        o = sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', tall],
                   capture_output=True, text=True).stdout.strip()
        self.assertEqual(o, '1080,1350')
        self.assertIn('نص قصير', open(srt, encoding='utf-8').read())

    @unittest.skipUnless(shutil.which('ffmpeg'), 'ffmpeg')
    def test_full_stop_falls_at_the_left_end(self):
        # خيبر 2026-12-22: رُسم السطر من اليسار فوقعت النقطة أول الجملة «.يشتكي عينيه» في كل النسخ السابقة
        import numpy as np
        d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, d, True)
        sp.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=black:s=640x360:r=25:d=2', '-f', 'lavfi', '-i', 'sine=d=2',
                '-shortest', '-c:v', 'libx264', '-c:a', 'aac', os.path.join(d, 'film.mp4')], check=True)
        json.dump([{'id': 'd_001', 'text': 'قال لا.'}], open(os.path.join(d, 'blocks.json'), 'w'), ensure_ascii=False)
        json.dump({'d_001': [0.0, 2.0]}, open(os.path.join(d, 'film_bt.json'), 'w'))
        tall = fb.run(d)[0]
        raw = sp.run(['ffmpeg', '-v', 'error', '-ss', '1', '-i', tall, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                     check=True, capture_output=True).stdout
        a = np.frombuffer(raw, np.uint8).reshape(1350, 1080)[1000:] > 150
        cols = np.where(a.any(0))[0]
        height = lambda c: np.ptp(np.where(a[:, c].any(1))[0])
        self.assertLess(height(slice(cols[0], cols[0] + 5)), 12)              # أول ما في اليسار نقطة
        self.assertGreater(height(slice(cols[-1] - 14, cols[-1] + 1)), 12)    # وأول ما في اليمين حرف


if __name__ == '__main__':
    unittest.main()
