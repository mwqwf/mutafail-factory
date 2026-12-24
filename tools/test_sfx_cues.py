# -*- coding: utf-8 -*-
"""المؤثّرات بإشاراتٍ مسوَّغة (أمر المالك 2026-11-27): الورقة تُرفض بلا سبب أو فوق جملةٍ مفتاحية أو بكثافة أو تكرار،
والمسار المصيَّر يبقى تحت الكلام، والمطابقة بالكلمة كاملة (درس «فيلم» ⇒ فيلة في أجنادين)."""
import os
import subprocess
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx_auto  # noqa: E402
import sfx_cues  # noqa: E402

SR = sfx_cues.SR
BLOCKS = [
    {'id': 'b1', 'role': 'N', 'text': 'عَلَى خَيْلِ الْمُشْرِكِينَ كَانَ خَالِدٌ فَوْقَ الْكَثِيبِ وَالرِّيحُ تَهُبُّ'},
    {'id': 'b2', 'role': 'N', 'text': 'فَقَالَ النَّبِيُّ صَلَّى اللَّهُ عَلَيْهِ وَسَلَّمَ: الْإِسْلَامُ يَجُبُّ مَا كَانَ قَبْلَهُ'},
    {'id': 'b3', 'role': 'N', 'text': 'ثُمَّ الْتَقَتِ السُّيُوفُ وَعَلَا صَلِيلُهَا وَرَكَضَتِ الْخَيْلُ'},
]
BT = {'b1': (0.0, 6.0), 'b2': (6.5, 12.0), 'b3': (12.5, 20.0)}


def noise_ogg(path, seconds=8.0, hp=None):
    af = ['highpass=f=%d' % hp] if hp else ['lowpass=f=1500']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anoisesrc=c=pink:r=48000:a=0.3:seed=3',
                    '-t', str(seconds), '-af', ','.join(af), '-ac', '1', '-c:a', 'libopus', '-b:a', '64k', path], check=True)


def good_sheet():
    return {'cues': [
        {'id': 'c1', 'block': 'b1', 'event': 'wind', 'anchor': 'خيل', 'dur': 5.5, 'why': 'كثيب مكشوف والريح في النص'},
        {'id': 'c2', 'block': 'b3', 'event': 'sword_clash', 'anchor': 'السيوف', 'why': 'صليل السيوف مذكور حرفياً'},
        {'id': 'c3', 'block': 'b3', 'event': 'hooves', 'anchor': 'ركضت', 'offset': 0.5, 'why': 'الخيل تركض'},
    ]}


class Lint(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        for n in ('wind_1', 'swords_1', 'hooves_1', 'hooves_2', 'crowd_1'):
            noise_ogg(os.path.join(cls.tmp.name, n + '.ogg'))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def lint(self, sheet):
        return sfx_cues.lint(sheet, BLOCKS, BT, self.tmp.name)

    def test_good_sheet_passes(self):
        self.assertEqual(self.lint(good_sheet()), [])

    def test_unmotivated_anchor_fails(self):
        s = good_sheet(); s['cues'][0]['anchor'] = 'الفيلة'
        self.assertTrue(any('غير مُسوَّغ' in e for e in self.lint(s)))

    def test_no_reason_fails(self):
        s = good_sheet(); s['cues'][1]['why'] = ''
        self.assertTrue(any('بلا سبب' in e for e in self.lint(s)))

    def test_no_place_fails(self):
        s = good_sheet(); del s['cues'][1]['anchor']
        self.assertTrue(any('بلا مكانٍ مسمّى' in e for e in self.lint(s)))

    def test_key_line_auto_detected_and_protected(self):
        s = good_sheet(); s['cues'].append({'id': 'c4', 'block': 'b2', 'event': 'crowd', 'at': 0.5, 'why': 'جموع الصحابة حوله'})
        self.assertTrue(any('مفتاحية' in e for e in self.lint(s)))
        s['cues'][-1]['event'] = 'silence'
        self.assertEqual(self.lint(s), [])

    def test_too_loud_under_voice_fails(self):
        s = good_sheet(); s['cues'][0]['level'] = -14
        self.assertTrue(any('أعلى من الحدّ' in e for e in self.lint(s)))

    def test_density_and_repetition_fail(self):
        s = {'cues': [{'id': 'h%d' % i, 'block': 'b3', 'event': 'hooves', 'at': i * 1.0, 'why': 'الخيل تركض'} for i in range(11)]}
        errs = self.lint(s)
        self.assertTrue(any('متقاربتان' in e for e in errs))
        self.assertTrue(any('تكرار' in e for e in errs))
        self.assertTrue(any('كثافة' in e for e in errs))

    def test_unknown_event_and_music_like_names_rejected(self):
        s = good_sheet(); s['cues'][0]['event'] = 'drums'
        self.assertTrue(any('حدث مجهول' in e for e in self.lint(s)))

    def test_files_rotate_without_same_offset_reuse(self):
        cues = [{'id': 'a', 'block': 'b3', 'event': 'hooves', 'at': 0, 'why': 'x' * 8},
                {'id': 'b', 'block': 'b3', 'event': 'hooves', 'at': 4, 'why': 'x' * 8},
                {'id': 'c', 'block': 'b3', 'event': 'hooves', 'at': 7, 'why': 'x' * 8}]
        by = {b['id']: b for b in BLOCKS}
        spans = [sfx_cues.cue_window(c, BT, by) + ('spot', 'hooves', c['id']) for c in cues]
        files = sfx_cues.pick_files(cues, spans, self.tmp.name, {})
        self.assertNotEqual(files[0][0], files[1][0])
        self.assertEqual(sfx_cues.reuse_errors(spans, files), [])


class CueInsideSentence(unittest.TestCase):
    def test_offset_outside_block_is_refused(self):
        blocks = [{'id': 'a', 'text': 'فتح الله خيبر كلها'}, {'id': 'b', 'text': 'وسلمة أصيب بضربة'}]
        bt = {'a': (0.0, 4.0), 'b': (4.3, 9.0)}
        cue = {'id': 'g', 'block': 'a', 'event': 'gate', 'why': 'آخر الأبواب', 'anchor': 'فتح'}
        out = lambda off: [e for e in sfx_cues.lint({'cues': [dict(cue, offset=off)]}, blocks, bt, library=False) if 'خارج جملته' in e]
        self.assertTrue(out(4.9))
        self.assertEqual(out(1.35), [])


class Render(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        for n in ('wind_1', 'swords_1', 'hooves_1'):
            noise_ogg(os.path.join(self.tmp.name, n + '.ogg'))
        n = int(20.5 * SR); t = np.arange(n) / SR
        v = np.zeros(n, np.float32)
        for a, b in BT.values():                     # «كلام»: ضجيجٌ مشكَّل بجهارة الصوت داخل الكتل وصمتٌ بينها
            i, j = int(a * SR), int(b * SR)
            v[i:j] = (np.random.default_rng(1).normal(0, 0.12, j - i) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t[i:j]))).astype(np.float32)
        self.voice = v

    def test_rendered_stem_sits_under_voice_and_passes_gate(self):
        stem = sfx_cues.render(good_sheet(), BLOCKS, BT, self.voice, None, self.tmp.name, {})
        key = [BT['b2']]
        self.assertEqual(sfx_cues.mix_gate(self.voice, stem, key), [])
        i, j = int(1 * SR), int(5 * SR)
        self.assertLess(sfx_cues.rms_db(stem[i:j]) - sfx_cues.rms_db(self.voice[i:j]), -18)
        a, b = int(BT['b2'][0] * SR), int(BT['b2'][1] * SR)
        self.assertLess(float(np.abs(stem[a + SR:b - SR]).max()), 1e-4)     # صمتٌ فوق الجملة المفتاحية

    def test_gate_fails_loud_and_harsh_stem(self):
        n = len(self.voice)
        loud = np.random.default_rng(2).normal(0, 0.3, n).astype(np.float32)
        errs = sfx_cues.mix_gate(self.voice, loud, [BT['b2']])
        self.assertTrue(any('نسبةً للكلام' in e for e in errs))
        self.assertTrue(any('ذروة' in e for e in errs))
        self.assertTrue(any('مفتاحية' in e for e in errs))
        t = np.arange(n) / SR
        hiss = (0.02 * np.sin(2 * np.pi * 3500 * t) + 0.01 * np.random.default_rng(3).normal(0, 1, n)).astype(np.float32)
        self.assertTrue(any('حدّة' in e for e in sfx_cues.mix_gate(self.voice, hiss)))


class WholeWord(unittest.TestCase):
    def test_partial_words_do_not_trigger(self):
        d = lambda t: sfx_auto.derive({'blocks': ['x']}, {'x': t}, 'setup')
        self.assertNotEqual(d('في هذا الفيلم'), 'elephants')
        self.assertNotEqual(d('ثم قال لفيلقي'), 'elephants')
        self.assertNotEqual(d('وهو قليل'), 'night')
        self.assertEqual(d('وتقدّمت الفيلة'), 'elephants')
        self.assertEqual(d('النار تشتعل'), 'fire')


if __name__ == '__main__':
    unittest.main()


class DeharshTests(__import__('unittest').TestCase):
    """درس عمّورية 2026-12-20: نافذةٌ حادّة واحدة أسقطت المونتاج بعد ساعة ⇒ المصيِّر يضمن بوّابة الحدّة."""

    def test_render_side_deharsh_passes_gate(self):
        import numpy as np
        import sfx_cues as S
        rng = np.random.default_rng(1); n = S.SR * 6; t = np.arange(n) / S.SR
        voice = (0.2 * np.sin(2 * np.pi * 180 * t) * (np.sin(2 * np.pi * 0.5 * t) > 0)).astype(np.float32)
        F = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / S.SR)
        F[(f < 2500) | (f > 5500)] *= 0.05
        stem = np.fft.irfft(F, n).astype(np.float32); stem *= 0.12 / np.abs(stem).max()
        self.assertTrue(any('حدّة' in e for e in S.mix_gate(voice, stem)))
        self.assertEqual([e for e in S.mix_gate(voice, S.deharsh(voice, stem)) if 'حدّة' in e], [])

    def test_clean_stem_untouched(self):
        import numpy as np
        import sfx_cues as S
        n = S.SR * 3; t = np.arange(n) / S.SR
        voice = (0.2 * np.sin(2 * np.pi * 180 * t)).astype(np.float32)
        stem = (0.01 * np.sin(2 * np.pi * 120 * t)).astype(np.float32)
        self.assertTrue(np.array_equal(S.deharsh(voice, stem), stem))


class Density(unittest.TestCase):
    """أمر المالك 2026-12-21: مؤثرات عمّورية لم تُسمع — كثافة دنيا وفراغ أقصى وضربات مهيبة."""

    def test_sparse_long_film_fails(self):
        import sfx_cues as sc
        bt = {'b%d' % i: (i * 10.0, i * 10.0 + 9.0) for i in range(60)}          # فيلم 10 د
        spans = [(i * 60.0, i * 60.0 + 3, 'spot', 'hooves', 'c%d' % i) for i in range(10)]
        errs = sc.density_errors(spans, bt)
        self.assertTrue(any('كثافة دنيا' in e for e in errs))
        self.assertTrue(any('فراغ' in e for e in errs))
        self.assertTrue(any('المهيب' in e for e in errs))

    def test_mandatory_silence_is_not_a_gap(self):
        # صمت الجمل المفتاحية مفروض، فلا يرفضه حدّ الفراغ؛ والفراغ حولها يبقى محسوباً
        import sfx_cues as sc
        bt = {'b%d' % i: (i * 10.0, i * 10.0 + 9.0) for i in range(60)}
        spans = [(i * 5.0, i * 5.0 + 5, 'bed', 'boom' if i % 30 == 0 else 'wind', 'c%d' % i)
                 for i in range(120) if not 20 <= i < 24]                       # فراغ 100–120 ث
        gap = lambda silent: [e for e in sc.density_errors(spans, bt, sc.RULES_V2, silent) if e.startswith('فراغ')]
        self.assertTrue(gap(()))
        self.assertFalse(gap([(100.0, 109.0)]))
        self.assertTrue(gap([(100.0, 105.0)]))

    def test_dense_film_passes(self):
        import sfx_cues as sc
        bt = {'b%d' % i: (i * 10.0, i * 10.0 + 9.0) for i in range(60)}
        spans = [(i * 10.0, i * 10.0 + 12, 'bed' if i % 2 else 'spot', 'boom' if i in (5, 40) else 'wind', 'c%d' % i)
                 for i in range(60)]
        self.assertEqual(sc.density_errors(spans, bt), [])

    def test_real_audio_uses_montage_timing(self):
        # خيبر 2026-12-22: الفحص يحسب التسريع والوقفات كالمونتاج
        import json as js, os as o, tempfile, wave as wv
        import sfx_cues as sc
        with tempfile.TemporaryDirectory() as d:
            o.mkdir(o.path.join(d, 'audio'))
            for b in ('a', 'b'):
                with wv.open(o.path.join(d, 'audio', b + '.wav'), 'wb') as w:
                    w.setnchannels(1); w.setsampwidth(2); w.setframerate(1000); w.writeframes(b'\0\0' * 10500)
            js.dump([{'blocks': ['a']}, {'hold': 1.0, 'blocks': []}, {'blocks': ['b']}], open(o.path.join(d, 'shots.json'), 'w'))
            bt = sc.block_times(d, [{'id': 'a', 'text': 'x'}, {'id': 'b', 'text': 'y'}])
        self.assertAlmostEqual(bt['a'][1], 10.0)
        self.assertAlmostEqual(bt['b'][0], 10.0 + 0.3 / 1.05 + 1.0)

    def test_short_reel_exempt(self):
        import sfx_cues as sc
        self.assertEqual(sc.density_errors([], {'b0': (0.0, 60.0)}), [])
