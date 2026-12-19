# -*- coding: utf-8 -*-
"""خصائص مشهد Remotion من مواصفة battlemap، والرجوع إلى battlemap حين لا يُطلب المحرّك."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import remotion_scene as r  # noqa: E402


class T(unittest.TestCase):
    S = {'id': 'M01', 'file': 'M01.jpg', 'map': {
        'engine': 'remotion', 'focus': [800, 500], 'zoom': [1.05, 1.2],
        'layers': [{'file': 'map/a.png', 'kind': 'arrow', 'tail': [100, 200], 'dur': 1.4},
                   {'file': 'map/b.png', 'kind': 'line'}],
        'labels': [{'text': 'عمورية', 'x': 700, 'y': 400}]}}

    def test_wanted(self):
        self.assertTrue(r.wanted(self.S))
        self.assertFalse(r.wanted({'map': {'focus': [1, 1]}}))
        self.assertFalse(r.wanted({'file': 'x.jpg'}))

    def test_props(self):
        pr, files = r.props('/p', self.S, 5.0, head=0.2, wt=[])
        self.assertEqual(pr['seconds'], 5.0)
        self.assertEqual(files[0], ('/p/images/M01.jpg', 'base_M01.jpg'))
        self.assertEqual([f[0] for f in files[1:]], ['/p/map/a.png', '/p/map/b.png'])
        a, b = pr['layers']
        self.assertAlmostEqual(a['start'], 0.5)      # السهم الأوّل بلا كلمة: 0.3 + المقبض
        self.assertEqual(a['tail'], [100, 200])
        self.assertEqual(a['dur'], 1.4)
        self.assertAlmostEqual(b['start'], 0.2)      # الخطّ ظاهرٌ من أوّل اللقطة
        self.assertEqual(pr['labels'][0]['text'], 'عمورية')
        self.assertAlmostEqual(pr['labels'][0]['start'], 0.6)


if __name__ == '__main__':
    unittest.main()
