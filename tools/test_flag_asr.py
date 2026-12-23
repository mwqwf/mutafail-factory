import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flag_asr as f  # noqa: E402


class FlagAsr(unittest.TestCase):
    def test_diacritics_spelling_and_joined_words_match(self):
        self.assertTrue(f.compare('مَا تَقُولُ يَا أَنَسْ؟', 'ما تقول يا انس')['match'])
        self.assertTrue(f.compare('فَلَا بَأْسْ', 'فلا بأس.')['match'])
        self.assertTrue(f.compare('مِنْهُ مَا لَقُوا', 'منهما لقو')['match'])
        self.assertTrue(f.compare('وَالرَّأْسُ كِسْرَى', 'والرأس كسرا')['match'])
        self.assertTrue(f.compare('مِنْ مَالِكْ', 'منمالك')['match'])

    def test_dropped_word_is_reported(self):
        r = f.compare('قَالَ مَجْزَأَةُ: أَهَذَا الْهُرْمُزَانْ؟', 'قال أهذا الهرمزان')
        self.assertFalse(r['match'])
        self.assertEqual(r['diffs'], [{'written': 'مجزاه', 'heard': ''}])
        self.assertFalse(f.compare('يَفْعَلُ بِي مَا يَشَاءْ', 'يفعل بما يشاء')['match'])

    def test_empty_transcript_never_matches(self):
        self.assertFalse(f.compare('قَالَ', '')['match'])

    def test_only_flagged_blocks_are_heard(self):
        with tempfile.TemporaryDirectory() as d:
            os.mkdir(os.path.join(d, 'audio'))
            json.dump([{'id': 'a', 'text': 'نَعَمْ'}, {'id': 'b', 'text': 'لَا'}], open(os.path.join(d, 'blocks.json'), 'w'))
            json.dump({'a': {'ok': False}, 'b': {'ok': True}}, open(os.path.join(d, 'listen_results.json'), 'w'))
            for i in 'ab':
                open(os.path.join(d, 'audio', i + '.wav'), 'wb').close()
            out = f.main(d, hear=lambda p: 'نعم')
            self.assertEqual(list(out), ['a'])
            self.assertTrue(out['a']['match'])
            self.assertTrue(os.path.exists(os.path.join(d, 'flag_asr.json')))


if __name__ == '__main__':
    unittest.main()
