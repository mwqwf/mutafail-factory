# -*- coding: utf-8 -*-
"""محاذاة كتل السيناريو على كلمات الفيلم المفرَّغة (أجنادين 2026-12-21: أزمنة المصدر تجاوزت الفيلم 5٪)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fb_align as fa


class FbAlign(unittest.TestCase):
    def test_times_follow_transcript_not_source(self):
        blocks = [('a', 'فَقَالَ قَائِدُ الرُّومِ: لُفُّوا رَأْسِي بِثَوْبٍ'), ('b', 'وَتَقَدَّمَ خَالِدٌ'), ('c', 'فَانْهَزَمَ الرُّومُ عِنْدَ الْمَسَاءِ')]
        words = [('فقال', 1.0, 1.3), ('قائد', 1.3, 1.6), ('الروم', 1.6, 2.0), ('لفوا', 2.0, 2.3), ('راسي', 2.3, 2.6), ('بثوب', 2.6, 3.0),
                 ('وتقدم', 10.0, 10.5), ('خالد', 10.5, 11.0),
                 ('فانهزم', 20.0, 20.5), ('الروم', 20.5, 21.0), ('عند', 21.0, 21.2), ('المسا', 21.2, 22.0)]
        bt = fa.align(blocks, words, 30.0)
        self.assertEqual(bt['a'], [1.0, 3.0]); self.assertEqual(bt['b'], [10.0, 11.0]); self.assertEqual(bt['c'][0], 20.0)

    def test_unmatched_block_is_interpolated_in_order(self):
        blocks = [('a', 'وَتَقَدَّمَ خَالِدٌ'), ('b', 'كَلِمَةٌ غَائِبَةٌ تَمَامًا'), ('c', 'فَانْهَزَمَ الرُّومُ')]
        words = [('وتقدم', 0.0, 1.0), ('خالد', 1.0, 2.0), ('فانهزم', 8.0, 9.0), ('الروم', 9.0, 10.0)]
        bt = fa.align(blocks, words, 12.0)
        self.assertTrue(bt['a'][1] <= bt['b'][0] < bt['b'][1] <= bt['c'][0])


if __name__ == '__main__':
    unittest.main()
