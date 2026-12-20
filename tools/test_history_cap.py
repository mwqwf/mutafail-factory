import unittest

import format_structures
import production_review


class HistoryCap(unittest.TestCase):
    # أمر المالك 2026-12-20: لا سقف عشر دقائق؛ فيلم المعارك يبلغ أعلى نطاق صيغته (عمّورية 11 د)
    def test_cap_follows_format_ranges(self):
        top = max(f["duration_min_range"][1] for f in format_structures.FORMATS.values())
        self.assertEqual(production_review.history_cap_seconds(), int(top * 60))
        self.assertGreaterEqual(production_review.history_cap_seconds(), 11 * 60)


if __name__ == "__main__":
    unittest.main()
