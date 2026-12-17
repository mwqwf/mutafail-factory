# -*- coding: utf-8 -*-
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import cta_gate as g


def B(i, t, **k):
    return dict({"id": i, "text": t}, **k)


def pad(n, prefix="p"):
    # 14 كلمة × 0.46 ث ≈ 6.44 ث لكل كتلة؛ 40 كتلة ≈ 258 ث
    return [B("%s%02d" % (prefix, i), " ".join(["كَلِمَةٌ"] * 14) + ".") for i in range(n)]


class CtaGateTests(unittest.TestCase):
    def test_short_film_does_not_require_cta(self):
        errs, _ = g.check_blocks(pad(10))  # ≈ 64 ث
        self.assertEqual(errs, [])

    def test_cta_in_first_four_minutes_fails(self):
        blocks = pad(5) + [B("c1", "اشْتَرِكْ وَفَعِّلِ الْجَرَسَ.")] + pad(40, "z")
        errs, _ = g.check_blocks(blocks)
        self.assertTrue(any("قبل الدقيقة الرابعة" in e and "c1" in e for e in errs), errs)

    def test_long_film_without_cta_fails(self):
        errs, _ = g.check_blocks(pad(50))  # ≈ 322 ث
        self.assertTrue(any("لا نداء اشتراك" in e for e in errs), errs)

    def test_cta_after_four_minutes_passes(self):
        # 40 كتلة ≈ 258 ث ثم النداء ثم تتمة
        blocks = pad(40) + [B("c1", "اشْتَرِكْ وَفَعِّلِ الْجَرَسَ.")] + pad(25, "z")
        start, total = g.starts_of(g.film_blocks(blocks))
        self.assertGreater(start["c1"], g.NO_ASK_BEFORE)
        self.assertGreater(total, g.NO_ASK_BEFORE)
        errs, _ = g.check_blocks(blocks)
        self.assertEqual(errs, [])

    def test_subscribe_without_bell_is_not_enough(self):
        blocks = pad(40) + [B("c1", "اشْتَرِكْ فِي الْقَنَاةِ.")] + pad(20, "z")
        errs, _ = g.check_blocks(blocks)
        self.assertTrue(any("لا نداء اشتراك" in e for e in errs), errs)

    def test_reel_only_cta_ignored(self):
        blocks = pad(50) + [B("r1", "اشْتَرِكْ وَفَعِّلِ الْجَرَسَ.", reel_only=True)]
        errs, _ = g.check_blocks(blocks)
        self.assertTrue(any("لا نداء اشتراك" in e for e in errs), errs)

    def test_future_film_promise_fails(self):
        blocks = pad(40) + [B("c1", "اشْتَرِكْ وَفَعِّلِ الْجَرَسَ.")] + pad(5, "m")
        blocks += [B("n1", "وَفِي الْحَلْقَةِ الْقَادِمَةِ نَرْوِي الرَّدْغَةَ.")] + pad(10, "z")
        errs, _ = g.check_blocks(blocks)
        self.assertTrue(any("وعد بفيلم" in e and "n1" in e for e in errs), errs)

    def test_bridge_only_in_final_15_percent_fails(self):
        # «شاهد أيضاً» ليست وعداً بفيلم مقبل، لكنها جسر. 40 نداء-وسادة ثم تتمة ثم جسر في الذيل.
        body = pad(40) + [B("c1", "اشْتَرِكْ وَفَعِّلِ الْجَرَسَ.")] + pad(20, "m")
        tail = [B("b1", "شَاهِدُوا أَيْضَاً حَلْقَةَ جَرَجَةَ.")]
        errs, _ = g.check_blocks(body + tail)
        self.assertTrue(any("جسر الحلقة التالية في آخر 15٪" in e for e in errs), errs)

    def test_midfilm_bridge_without_promise_passes(self):
        # الجسر بعد 30 كتلة من 72 ≈ 42٪، والنداء بعد 43 كتلة ≈ 60٪ وبعد الدقيقة الرابعة
        blocks = pad(30) + [B("b1", "شَاهِدُوا أَيْضَاً حَلْقَةَ جَرَجَةَ.")]
        blocks += pad(12, "m") + [B("c1", "اشْتَرِكْ وَفَعِّلِ الْجَرَسَ.")] + pad(28, "z")
        start, total = g.starts_of(g.film_blocks(blocks))
        self.assertGreaterEqual(start["b1"] / total, 0.40)
        self.assertLessEqual(start["b1"] / total, 0.55)
        errs, _ = g.check_blocks(blocks)
        self.assertEqual(errs, [])

    def _good_blocks(self):
        return pad(40) + [B("c1", "اشْتَرِكْ وَفَعِّلِ الْجَرَسَ.")] + pad(25, "z")

    def test_planned_positions_in_windows_pass(self):
        plan = {"cta_position_pct": 52, "bridge_position_pct": 47}
        errs, _ = g.check_blocks(self._good_blocks(), plan)
        self.assertEqual(errs, [])

    def test_planned_positions_outside_windows_fail(self):
        for plan, needle in (
            ({"cta_position_pct": 44, "bridge_position_pct": 47}, "موضع النداء المخطط"),
            ({"cta_position_pct": 66, "bridge_position_pct": 47}, "موضع النداء المخطط"),
            ({"cta_position_pct": 52, "bridge_position_pct": 39}, "موضع الجسر المخطط"),
            ({"cta_position_pct": 52, "bridge_position_pct": 56}, "موضع الجسر المخطط"),
            ({"bridge_position_pct": 47}, "cta_position_pct"),
            ({"cta_position_pct": "وسط", "bridge_position_pct": 47}, "ليس رقمًا"),
        ):
            errs, _ = g.check_blocks(self._good_blocks(), plan)
            self.assertTrue(any(needle in e for e in errs), (plan, errs))

    def test_actual_cta_outside_window_fails(self):
        # نداء بعد الدقيقة الرابعة لكن عند ≈67٪: خارج 45–65٪
        blocks = pad(40) + [B("c1", "اشْتَرِكْ وَفَعِّلِ الْجَرَسَ.")] + pad(19, "z")
        start, total = g.starts_of(g.film_blocks(blocks))
        self.assertGreater(100.0 * start["c1"] / total, 65.0)
        errs, _ = g.check_blocks(blocks)
        self.assertTrue(any("خارج نافذته 45–65٪" in e for e in errs), errs)

    def test_actual_bridge_outside_window_fails(self):
        # جسر عند ≈30٪: ليس في الذيل، لكنه خارج 40–55٪ فيُرفض لا يُنبَّه فقط
        blocks = pad(20) + [B("b1", "شَاهِدُوا أَيْضَاً حَلْقَةَ جَرَجَةَ.")]
        blocks += pad(20, "m") + [B("c1", "اشْتَرِكْ وَفَعِّلِ الْجَرَسَ.")] + pad(25, "z")
        errs, _ = g.check_blocks(blocks)
        self.assertTrue(any("جسر الحلقة خارج النطاق 40٪–55٪" in e for e in errs), errs)

    def test_check_proj_reads_film_plan(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "blocks.json"), "w", encoding="utf-8") as f:
                json.dump(self._good_blocks(), f, ensure_ascii=False)
            errs, _ = g.check_proj(d)  # بلا خطة: لا فرض لمواضع مخططة
            self.assertEqual(errs, [])
            with open(os.path.join(d, "film_plan.json"), "w", encoding="utf-8") as f:
                json.dump({"cta_position_pct": 80, "bridge_position_pct": 47}, f)
            errs, _ = g.check_proj(d)
            self.assertTrue(any("موضع النداء المخطط" in e for e in errs), errs)


if __name__ == "__main__":
    unittest.main()
