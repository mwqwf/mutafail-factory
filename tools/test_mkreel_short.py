# -*- coding: utf-8 -*-
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import mkreel_short as m
except ImportError as e:                      # العدّاد بلا numpy أو opencv
    raise unittest.SkipTest(str(e))


class Captions(unittest.TestCase):
    def test_bare(self):
        self.assertEqual(m.bare("دَيْنٌ مِثْلُ الجَبَلِ،"), "دَين مثل الجبل")
        self.assertEqual(m.bare("وَأَرُدُّ فِيهَا ثُلُثًا."), "وأرد فيها ثلثًا")
        self.assertEqual(m.bare("إِلَى النَّبِيِّ صَلَّى اللهُ عَلَيْهِ وَسَلَّمَ."), "إلى النبي\u00a0ﷺ")

    def test_wrap_balanced(self):
        class D:
            def textlength(self, t, **_):
                return len(t)
        self.assertEqual(m.wrap(D(), "قال له علي رضي الله عنه", None, 20), ["قال له علي", "رضي الله عنه"])

    def test_prophet_not_over_a_man(self):
        tl = dict(caps=[dict(start=0, end=2, lines=["قال النبي ﷺ"])], spans=[["a", 0, 1.9], ["b", 1.9, 4]])
        reel = dict(id="x", story=True)
        self.assertTrue(m.prophet_errors(reel, tl, ["a"]))
        self.assertFalse(m.prophet_errors(reel, tl, ["b"]))            # لمحة القطع
        self.assertTrue(m.prophet_errors(reel, tl, None))              # القائمة إلزامية للريل القصصي
        self.assertFalse(m.prophet_errors(dict(id="x"), tl, None))


if __name__ == "__main__":
    unittest.main()
