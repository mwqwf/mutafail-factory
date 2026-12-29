# -*- coding: utf-8 -*-
"""لا شيء يوقف الإنتاج في آخره (أمر المالك 2026-12-23): ما يُعرف مبكرًا يُجمع في أول دقيقة، وما لا يُعرف إلا على الفيلم يُسجَّل
ويمنع الرفع وحده، وعطل البنية يُعاد من نفسه."""
import json
import sys
import tempfile
import unittest
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import film_retry  # noqa: E402
import late_findings as lf  # noqa: E402
import launch_check  # noqa: E402
import rehearsal  # noqa: E402

WF = (HERE.parent / '.github/workflows/weekly-film.yml').read_text(encoding='utf-8')
MONT = (HERE / 'mont_hybrid.py').read_text(encoding='utf-8')
T = '2026-12-22T10:00:00.0000000Z '


class LateFindings(unittest.TestCase):
    def test_finding_blocks_upload_until_that_finding_is_reviewed(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(lf.open_findings(d), [])
            lf.add(d, 'shot_image_gate', 's24 يشبه b07')
            self.assertEqual(len(lf.open_findings(d)), 1)
            self.assertEqual(lf.resolve(d, 'shot_image_gate', 'سليم'), 1)
            self.assertEqual(lf.resolve(d, 'shot_image_gate', 'عاينت الثانية 732 واللقطة هي صورة كتلتها نفسها'), 0)
            self.assertEqual(lf.open_findings(d), [])
            lf.add(d, 'shot_image_gate', 's30 يشبه b01')             # ملاحظة جديدة لا يغطيها حسم القديمة
            self.assertEqual(len(lf.open_findings(d)), 1)

    def test_montage_never_exits_after_the_long_render(self):
        """بعد تصيير اللقطات لا خروج بخطأ في المونتاج: كل ما بعده يُصلَح أو يُسجَّل."""
        tail = MONT[MONT.index("transitions.assemble(parts"):]
        left = [x.strip() for x in tail.splitlines() if 'raise SystemExit' in x]
        self.assertEqual(left, ["raise SystemExit('⛔ ' + _err)"])     # غياب طبقة المؤثرات كلها: تمنعه الورقة قبل البدء
        self.assertIn('late_findings.open_findings', (HERE / 'publish_youtube.py').read_text(encoding='utf-8'))


class Launch(unittest.TestCase):
    def test_all_missing_media_are_listed_at_once(self):
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            (r / 'audio').mkdir()
            (r / 'blocks.json').write_text(json.dumps([{'id': 'a', 'text': 'x'}, {'id': 'b', 'text': 'y'}]))
            (r / 'shots.json').write_text(json.dumps([{'id': 'S1', 'file': 'I01', 'blocks': ['a']}, {'id': 'S2', 'file': 'M02.jpg', 'blocks': ['zz']}]))
            (r / 'publish.json').write_text(json.dumps({'thumb_main': 'thumbs/t.jpg'}))
            e = ' | '.join(launch_check.media(r, False))
            for w in ('كتل بلا صوت (2)', 'zz', 'I01', 'M02.jpg', 'thumbs/t.jpg'):
                self.assertIn(w, e)
            self.assertNotIn('I01', ' '.join(launch_check.media(r, True)))   # التجربة تملأ الصور بنفسها
            self.assertIn('rights.json غائب', launch_check.files(r, 'animate'))

    def test_rehearsal_receipt_follows_text_and_voice(self):
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            (r / 'audio').mkdir()
            (r / 'blocks.json').write_text('[{"id":"a"}]')
            (r / 'shots.json').write_text('[]')

            def wav(n):
                with wave.open(str(r / 'audio/a.wav'), 'wb') as w:
                    w.setnchannels(1); w.setsampwidth(2); w.setframerate(1000); w.writeframes(b'\0\0' * n)
            wav(10)
            self.assertEqual(rehearsal.main(['matches', d, str(r / 'ok.json')]), 1)
            self.assertEqual(rehearsal.main(['passed', d, str(r / 'ok.json')]), 0)
            self.assertEqual(rehearsal.main(['matches', d, str(r / 'ok.json')]), 0)
            wav(20)
            self.assertEqual(rehearsal.main(['matches', d, str(r / 'ok.json')]), 1)


class Retry(unittest.TestCase):
    def test_kinds(self):
        c = film_retry.classify
        self.assertEqual(c(T + 'gh: HTTP 502: Bad Gateway\n' + T + '##[error]Process completed with exit code 1.'), 'now')
        self.assertEqual(c(T + '✗ d_014: nokeys\n' + T + '##[error]Process completed with exit code 1.'), 'quota')
        self.assertEqual(c(T + '⛔ بوابة ما قبل الإنتاج: يُصلح السيناريو أولًا'), 'no')
        self.assertEqual(c(T + 'AssertionError: أزمنة الكتل لا تطابق الفيلم\n' + T + 'Connection reset'), 'no')
        # سطور السكربت المطبوعة قبل تنفيذه ليست خطأ
        self.assertEqual(c(T + '\x1b[36;1m# ردّ GitHub بـ HTTP 502\x1b[0m\n' + T + '⛔ حارس رفض'), 'no')


class Workflow(unittest.TestCase):
    def test_live_policy_change_does_not_stop_production(self):
        i = WF.index('⓪ السياسات الحية')
        self.assertIn('|| echo "::warning::', WF[i:i + 1200])

    def test_real_montage_needs_a_full_rehearsal_and_starts_it_itself(self):
        i = WF.index('⓪د التجربة')
        s = WF[i:i + 1900]
        self.assertIn('rehearsal.py matches', s)
        self.assertIn('-f rehearsal=true -f then_real=true', s)
        self.assertLess(i, WF.index('④ المونتاج الهجين'))

    def test_launch_check_runs_before_any_generation(self):
        self.assertLess(WF.index('tools/launch_check.py'), WF.index('node tools/gen25.js'))


if __name__ == '__main__':
    unittest.main()
