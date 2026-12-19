# -*- coding: utf-8 -*-
"""اختبارات توسيع المؤثّرات 2026-12-19: قواعد الأحداث الجديدة، وتمايز الافتتاح، وخانات تفويض القنوات."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx_cues  # noqa: E402
import sfx_opening  # noqa: E402
import yt_channel  # noqa: E402


def cue(i, ev, block='b1', **kw):
    return dict({'id': 'c%d' % i, 'event': ev, 'block': block, 'why': 'سببٌ في القصة', 'visual': 'وصف بصري صريح للمشهد'}, **kw)


class Rules(unittest.TestCase):
    by = {'b1': {'id': 'b1', 'text': 'ونصبوا المجانيق على السور حتى انهدم'}, 'b2': {'id': 'b2', 'text': 'ومضى الجيش في الطريق'}}

    def spans(self, cues, times):
        return [(t, t + 1, sfx_cues.EVENTS[c['event']][1], c['event'], c['id']) for c, t in zip(cues, times)]

    def test_stems_justify(self):
        cs = [cue(1, 'collapse', 'b1'), cue(2, 'thunder', 'b2', visual='طريق مكشوف في النهار')]
        errs = sfx_cues.rule_errors(cs, self.spans(cs, [0, 40]), self.by)
        self.assertEqual(len(errs), 1)
        self.assertIn('thunder', errs[0])

    def test_film_max_and_gap(self):
        cs = [cue(i, 'heartbeat') for i in range(3)]
        errs = sfx_cues.rule_errors(cs, self.spans(cs, [0, 30, 300]), self.by)
        self.assertTrue(any('الحدّ 2' in e for e in errs))
        self.assertTrue(any('بينهما 30' in e for e in errs))

    def test_every_new_event_has_rule(self):
        for ev in ('impact', 'whoosh', 'rumble', 'thunder', 'page', 'chains', 'collapse', 'river'):
            self.assertIn(ev, sfx_cues.EVENTS)
            self.assertIn(ev, sfx_cues.EVENT_RULES)


class Opening(unittest.TestCase):
    led = {'a': {'events': ['wind', 'hooves']}, 'b': {'events': ['impact', 'silence', 'crowd']}}

    def test_same_first_as_previous(self):
        self.assertTrue(any('الفيلم السابق' in e for e in sfx_opening.errors(['impact', 'rumble'], self.led)))

    def test_identical_sequence(self):
        self.assertTrue(any('حرفياً' in e for e in sfx_opening.errors(['wind', 'hooves'], self.led)))

    def test_distinct_ok_and_silence_not_required(self):
        self.assertEqual(sfx_opening.errors(['page', 'rumble'], self.led), [])
        self.assertEqual(sfx_opening.errors(['river'], self.led), [])


class Channels(unittest.TestCase):
    def test_keys(self):
        self.assertIn('CH_ID=UCda-VgyvZwAH5_Pl1elVEnw', yt_channel.env('history'))
        self.assertEqual(yt_channel.key_of('UC7owFa1Z0P8vv5tSzhRYfPw'), 'hikayat')
        with self.assertRaises(SystemExit):
            yt_channel.env('other')


if __name__ == '__main__':
    unittest.main()
