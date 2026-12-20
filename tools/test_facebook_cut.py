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

    def test_tall_keeps_whole_frame(self):
        d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, d, True)
        sp.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=s=640x360:r=25:d=2', '-f', 'lavfi', '-i', 'sine=d=2',
                '-shortest', '-c:v', 'libx264', '-c:a', 'aac', os.path.join(d, 'film.mp4')], check=True)
        json.dump([{'id': 'd_001', 'text': 'نَصٌّ قَصِيرٌ'}], open(os.path.join(d, 'blocks.json'), 'w'), ensure_ascii=False)
        json.dump({'d_001': [0.1, 1.8]}, open(os.path.join(d, 'film_bt.json'), 'w'))
        wide, tall, srt = fb.run(d)
        o = sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', tall],
                   capture_output=True, text=True).stdout.strip()
        self.assertEqual(o, '1080,1350')
        self.assertIn('نص قصير', open(srt, encoding='utf-8').read())


if __name__ == '__main__':
    unittest.main()
