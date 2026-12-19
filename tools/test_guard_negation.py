# -*- coding: utf-8 -*-
"""درس عمّورية 2026-12-19: حارس الأوصاف كان يقرأ «no women» طلبًا لإظهار نساء فأوقف كوديكس."""
import contextlib
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guard  # noqa: E402


def _check(prompt):
    with contextlib.redirect_stdout(io.StringIO()):
        return guard.check([("x", "IMG: | | " + prompt + " " + guard.REQUIRED_TAIL, False)], "t")


class GuardNegation(unittest.TestCase):
    def test_negated_ban_passes(self):
        self.assertEqual(_check("a ruined gate at night, no women, no music"), 0)

    def test_positive_ban_still_blocks(self):
        self.assertEqual(_check("a woman at the gate"), 1)
        self.assertEqual(_check("an empty gate, no blood, a girl crying"), 1)


if __name__ == "__main__":
    unittest.main()
