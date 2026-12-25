# -*- coding: utf-8 -*-
"""خطأ المؤثر في غير مكانه تكرر في خيبر (أمر المالك 2026-12-23): معنى كل ملف مسمّى، والضربة على كلمتها، والمزيج يصلح نفسه."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfx_cues as S  # noqa: E402
import sfx_library  # noqa: E402
import sfx_sounds as D  # noqa: E402

SR = S.SR
KH = Path(HERE).parent / 'ops' / 'research' / 'khaybar'
rd = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))


def film(n=70, every=8.0):
    """فيلم مصطنع نحو تسع دقائق: كتلة كل ثماني ثوانٍ."""
    bl = [{'id': 'b%02d' % i, 'text': 'التقت السيوف عند الباب والريح تهب على الخيل في الليل والرجال يتهامسون'} for i in range(n)]
    return bl, {b['id']: (i * every, i * every + every - 0.4) for i, b in enumerate(bl)}


class Meaning(unittest.TestCase):
    def test_every_library_file_has_meaning(self):
        self.assertEqual(D.check(), [])

    def test_khaybar_wrong_files_can_never_be_picked(self):
        """الملفات التي سُمعت في خيبر في غير مكانها ممنوعة بأسمائها."""
        t = D.table()
        for f in ('horses_11', 'night_10', 'wind_8', 'wind_6', 'wind_5', 'gate_1', 'gate_5', 'page_1', 'thunder_5', 'heartbeat_3', 'swords_9'):
            self.assertTrue(t[f + '.ogg'].get('ban'), f)
        blocks, sheet = rd(KH / 'blocks.json'), rd(KH / 'sfx_cues.json')
        bt = S.block_times(str(KH), blocks)
        by = {b['id']: b for b in blocks}
        cues = S.expand(sheet['cues'])
        spans = [S.cue_window(c, bt, by) + (S.EVENTS[c['event']][1], c['event'], c['id']) for c in cues]
        for c, (f, _o) in zip(cues, S.pick_files(cues, spans)):
            if f:
                e = t[os.path.basename(f)]
                self.assertFalse(e.get('ban'), (c['id'], f))
                self.assertIn(e['sound'], D.EVENT_SOUNDS[c['event']])

    def test_ambiguous_event_must_name_its_sound(self):
        bl, bt = film(3)
        cue = {'id': 'c1', 'block': 'b00', 'event': 'crowd', 'anchor': 'والرجال', 'why': 'همس الرجال طوال الليل', 'dur': 4}
        sheet = {'v': 2, 'cues': [cue], 'ambience': [{'from': 'b00', 'event': 'wind', 'sound': 'ريح_خفيفة', 'why': 'خارج الخيام ليلا'}]}
        self.assertTrue(any('سمِّ المقصود' in e for e in S.lint(sheet, bl, bt)))
        cue['sound'] = 'صليل'
        self.assertTrue(any('ليس من أصوات' in e for e in S.lint(sheet, bl, bt)))
        cue['sound'] = 'صياح_رجال'
        self.assertTrue(any('لا يدلّ عليه' in e for e in S.lint(sheet, bl, bt)))
        bl[0]['text'] += ' فصاحوا'
        self.assertEqual([e for e in S.lint(sheet, bl, bt) if 'c1' in e], [])

    def test_missing_file_waits_for_search_but_blocks_the_montage(self):
        # أمر المالك 2026-12-19: ملفّات المكتبة شرط المونتاج لا الصوت ولا الصور؛ وما لا بحث له يُمنع من البداية
        import tempfile
        import sfx_sounds as ss
        with tempfile.TemporaryDirectory() as empty:
            err = lambda pending: ss.choice_error('swim', 'سباحة', True, {}, empty, pending)
            self.assertTrue(err(None))
            self.assertIsNone(err({'سباحة'}))
            self.assertTrue(err({'مطر'}))
        self.assertIn('سباحة', ss.searched())

    def test_titles_out_of_place_are_not_downloaded(self):
        for t in ('Demonic horse whinny sound effect', 'Night Wind Chimes', 'Storm Amy Gust in Urban Environment', 'CarCrash_heartbeat'):
            self.assertTrue(D.TITLE_BAN.search(t) or 'CarCrash' in t, t)
        for t in ('Horse Whinny', 'Heavy wooden gate creak', 'Swimming in a lake', 'Leather creak', 'Scarred stone'):
            self.assertFalse(D.TITLE_BAN.search(t), t)

    def test_search_categories_are_in_the_vocabulary(self):
        spec = rd(Path(D.SFX_DIR) / 'search.json')
        for k, c in spec['categories'].items():
            self.assertIn(c.get('sound'), D.SOUNDS, k)
        self.assertEqual([x for x in spec['first'] if x not in spec['categories']], [])


class Placement(unittest.TestCase):
    def test_onset_is_measured(self):
        x = np.zeros(SR * 4, np.float32)
        x[int(1.8 * SR):int(2.0 * SR)] = 0.5
        self.assertAlmostEqual(sfx_library.onsets(x)[0], 1.8, delta=0.03)

    def test_hit_lands_on_its_word(self):
        """ملف ضربته بعد 1.8 ث من أوله: كانت تضيع أو تتأخر، والآن تقع على الكلمة."""
        with tempfile.TemporaryDirectory() as d:
            x = np.random.default_rng(0).normal(0, 1, SR * 4).astype(np.float32) * 1e-3
            i = int(1.8 * SR)
            x[i:i + SR // 4] += np.random.default_rng(1).normal(0, 0.3, SR // 4).astype(np.float32)
            S.write_wav(os.path.join(d, 'a.wav'), x)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(d, 'a.wav'), '-af', 'lowpass=f=1500', '-c:a', 'libopus',
                            os.path.join(d, 'swords_1.ogg')], check=True)
            man = {'swords_1.ogg': {'dur': 4.0, 'onsets': [1.8]}}
            bl = [{'id': 'b', 'text': 'ثم وقعت الضربة على الباب'}]
            v = np.random.default_rng(2).normal(0, 0.05, SR * 8).astype(np.float32)
            y = S.render({'cues': [{'id': 'c', 'block': 'b', 'event': 'sword_clash', 'at': 4.0, 'why': 'الضربة المسمّاة'}]}, bl,
                         {'b': (0.0, 8.0)}, v, None, d, man)
        e = np.sqrt(np.convolve(y ** 2, np.ones(480) / 480, 'same'))
        self.assertAlmostEqual(float(np.argmax(e > 0.5 * e.max())) / SR, 4.0, delta=0.08)

    def test_word_time_uses_real_pauses(self):
        bt = S.Times({'b': (0.0, 10.0)})
        text = 'وصل الجيش ثم ضرب'
        bt.words = {'b': [('وصل', 0, .5), ('الجيش', .5, 1.0), ('ثم', 7.0, 7.4), ('ضرب', 7.5, 8.0)]}
        c = {'block': 'b', 'event': 'impact', 'anchor': 'ضرب'}
        self.assertAlmostEqual(S.cue_window(c, bt, {'b': {'text': text}})[0], 7.5)

    def test_anchor_prefers_the_exact_word(self):
        self.assertEqual(S.anchor_index('والباب مغلق ثم الباب انفتح', 'الباب'), 3)
        self.assertEqual(S.anchor_index('فضرب الرجل', 'ضرب'), 0)
        self.assertIsNone(S.anchor_index('فضرب الرجل', 'سيف'))

    def test_short_bed_fills_its_scene(self):
        y = S.loop_to(np.random.default_rng(0).normal(0, 0.1, SR * 2).astype(np.float32), SR * 9)
        self.assertEqual(len(y), SR * 9)
        w = [S.rms_db(y[i * SR:(i + 1) * SR]) for i in range(9)]
        self.assertLess(max(w) - min(w), 3.0)

    def test_layers_play_with_the_hit_and_are_not_crowding(self):
        c = {'id': 'c', 'block': 'b00', 'event': 'sword_clash', 'sound': 'صليل', 'anchor': 'السيوف', 'why': 'الضربة الكبرى',
             'with': [{'event': 'impact', 'sound': 'ارتطام_عميق', 'lag': 0.05}]}
        bl, bt = film(2)
        x = S.expand([c])
        self.assertEqual(len(x), 2)
        by = {b['id']: b for b in bl}
        self.assertAlmostEqual(S.cue_window(x[1], bt, by)[0] - S.cue_window(x[0], bt, by)[0], 0.05)
        self.assertFalse(any('متقاربتان' in e for e in S.lint({'cues': [c]}, bl, bt)))


class Quantity(unittest.TestCase):
    def test_new_films_need_more_layers_and_variety(self):
        bl, bt = film()
        cues = [{'id': 'c%02d' % i, 'block': 'b%02d' % i, 'event': 'wind', 'sound': 'ريح_خفيفة', 'why': 'ريح المكان المكشوف', 'dur': 6} for i in range(0, 70, 2)]
        e = ' '.join(S.lint({'v': 2, 'cues': cues}, bl, bt))
        for w in ('كثافة دنيا', 'الطبقات', 'التنوّع', 'المهيب', 'ambience'):
            self.assertIn(w, e)

    def test_first_version_is_refused_for_new_films(self):
        with tempfile.TemporaryDirectory() as d:
            for n, x in (('blocks.json', film(2)[0]), ('sfx_cues.json', {'cues': []}), ('film_plan.json', {'slug': 'new-film'})):
                Path(d, n).write_text(json.dumps(x, ensure_ascii=False), encoding='utf-8')
            r = subprocess.run([sys.executable, os.path.join(HERE, 'sfx_cues.py'), 'lint', d], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn('الإصدار الأول', r.stdout)


class NeverStops(unittest.TestCase):
    def test_mix_heals_itself(self):
        n = SR * 12
        t = np.arange(n) / SR
        voice = (np.random.default_rng(0).normal(0, 0.1, n) * (np.sin(2 * np.pi * 0.4 * t) > -0.3)).astype(np.float32)
        stem = np.random.default_rng(1).normal(0, 0.02, n).astype(np.float32)
        stem[SR * 3:SR * 4] *= 30                                   # ضربة تطغى على الكلام وتخرق الذروة
        stem[SR * 6:SR * 7] = 0.08 * np.sin(2 * np.pi * 3500 * t[SR * 6:SR * 7])   # حدّة
        keys = [(9.0, 10.0)]
        self.assertTrue(S.mix_gate(voice, stem, keys))
        y, notes = S.heal(voice, stem, keys)
        self.assertEqual(S.mix_gate(voice, y, keys), [])
        self.assertTrue(notes)

    def test_sheet_fits_real_timing(self):
        """ورقة خيبر على أزمنة تخالف التقدير بخُمس: كل ما يبقى ليس توقيتًا."""
        import random
        blocks, sheet = rd(KH / 'blocks.json'), rd(KH / 'sfx_cues.json')
        bt = S.block_times(str(KH), blocks)
        for seed in range(12):
            r, t, nb = random.Random(seed), 0.0, {}
            for b in blocks:
                d = (bt[b['id']][1] - bt[b['id']][0]) * r.uniform(0.7, 1.3)
                nb[b['id']] = (t, t + d)
                t += d + r.uniform(0.1, 1.5)
            fitted, _log = S.fit(sheet, blocks, nb)
            left = [e for e in S.lint(fitted, blocks, nb) if not S.timing_only(e) and 'لا ملفّ' not in e]
            self.assertEqual(left, [], seed)
            self.assertGreater(len(fitted['cues']), 0.85 * len(sheet['cues']))

    def test_fit_shortens_a_cue_before_a_key_sentence(self):
        bl = [{'id': 'a', 'text': 'هبت الريح على الجيش'}, {'id': 'k', 'text': 'شهادة', 'key': True}]
        bt = {'a': (0.0, 5.0), 'k': (5.3, 9.0)}
        s = {'cues': [{'id': 'w', 'block': 'a', 'event': 'wind', 'at': 1.0, 'dur': 7, 'why': 'ريح المكان'}]}
        self.assertTrue(any('مفتاحية' in e for e in S.lint(s, bl, bt)))
        f, log = S.fit(s, bl, bt)
        self.assertEqual(S.lint(f, bl, bt), [])
        self.assertTrue(log)

    def test_ambience_covers_the_whole_film(self):
        bl, bt = film(4)
        v = np.random.default_rng(0).normal(0, 0.05, int(32 * SR)).astype(np.float32)
        y = S.ambience({'ambience': [{'from': 'b00', 'event': 'night', 'sound': 'ليل_صراصير', 'why': 'ليل'},
                                     {'from': 'b02', 'event': 'fire', 'sound': 'نار_موقدة', 'why': 'نار المعسكر'}]}, bl, bt, v)
        self.assertEqual(len(y), len(v))
        self.assertTrue(all(S.rms_db(y[i * SR:(i + 1) * SR]) > -75 for i in range(1, 31)))


class NarratorPause(unittest.TestCase):
    """تجربة الهرمزان 2026-12-23: المؤثرات كلها تحت الكلام والوقفات شبه خالية."""
    BL = [{'id': 'a', 'text': 'دخل الأسير بقيوده'}, {'id': 'b', 'text': 'فسكت الناس'}]
    BT = {'a': (0.0, 4.0), 'b': (5.8, 8.0)}

    def cue(self, ev='chains'):
        return [{'id': 'c1', 'block': 'a', 'event': ev, 'at': 1.0, 'why': 'قيود الأسير'}]

    def go(self, *a, **k):
        return S.pauses(*a, self.BT, {b['id']: b for b in self.BL}, **k)

    def test_the_sound_returns_in_the_pause_of_the_same_picture(self):
        out = self.go(self.cue(), cuts=[5.8])
        self.assertEqual(len(out), 1)
        st, en = S.cue_window(out[0], self.BT, {b['id']: b for b in self.BL})
        self.assertTrue(4.0 < st < en <= 5.8)

    def test_never_over_another_picture_nor_a_single_blow(self):
        self.assertEqual(self.go(self.cue(), cuts=[4.6]), [])
        self.assertEqual(self.go(self.cue('boom'), cuts=[]), [])

    def test_one_loud_hit_does_not_lower_the_rest(self):
        y = np.full(SR * 4, 0.05, np.float32); y[SR:SR + 200] = 0.9
        z = S.limit(y, 0.4)
        self.assertLessEqual(float(np.abs(z).max()), 0.401)
        self.assertAlmostEqual(float(z[3 * SR]), 0.05, places=4)


class QuietFoley(unittest.TestCase):
    """ما لا يعرفه المصنّف يُقبل بعنوانه الصريح، ما لم يسمع فيه شيئاً آخر واضحاً."""
    def test_clear_title_and_nothing_else_heard(self):
        self.assertTrue(D.quiet_match('جلد_سرج', 'Leather Movement', {'Animal': .09, 'Speech': .06}))

    def test_other_sound_heard_or_vague_title_is_refused(self):
        self.assertFalse(D.quiet_match('قعقعة_دروع', 'Heavy Armor Moving', {'Sliding door': .42}))
        self.assertFalse(D.quiet_match('جلد_سرج', '6.wav', {'Animal': .09}))
        self.assertFalse(D.quiet_match('صليل', 'cloth', {}))

    def test_walla_only_by_title_and_not_from_a_modern_venue(self):
        ok = lambda t: bool(D.WALLA.search(t) and not D.VENUE.search(t))
        self.assertTrue(ok('Medium Crowd Walla'))
        self.assertFalse(ok('crowd int murmur bar pub comedy club'))
        self.assertFalse(ok('Indoor conversation'))


if __name__ == '__main__':
    unittest.main()
