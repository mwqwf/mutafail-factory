# -*- coding: utf-8 -*-
"""موعد فتح باب الرفع (tools/upload_window.py)."""
import datetime as dt
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import upload_window as u  # noqa: E402

NOW = dt.datetime(2026, 12, 23, 16, 30, tzinfo=dt.timezone.utc)
H = lambda n: NOW - dt.timedelta(hours=n)  # noqa: E731


class Window(unittest.TestCase):
    def test_day_cap(self):
        self.assertEqual(u.opens([H(100), H(19)], NOW, 1, 4), H(19) + dt.timedelta(days=1, minutes=1))
        self.assertEqual(u.opens([H(100), H(25)], NOW, 1, 4), NOW)
        self.assertEqual(u.opens([], NOW, 1, 4), NOW)

    def test_week_cap(self):
        self.assertEqual(u.opens([H(150), H(100), H(60), H(30)], NOW, 1, 4), H(150) + dt.timedelta(days=7, minutes=1))

    def test_project_reads_its_own_channel(self):
        """اسم القناة في المشروع (history) يُترجم إلى معرّفها في السجل، والمجهول يأخذ الأشدّ."""
        import json, tempfile
        from unittest import mock
        import yt_policy_guard as y
        led = {y.CHANNEL_IDS["history"]: [{"at": H(19).isoformat()}], "other": [{"at": H(1).isoformat()}]}
        with tempfile.TemporaryDirectory() as d, mock.patch.object(y, "load_ledger", return_value=led):
            self.assertEqual(u.for_project(d, NOW)[1], 23 * 60 + 1)
            Path(d, "publish.json").write_text(json.dumps({"channel": "history"}), encoding="utf-8")
            self.assertEqual(u.for_project(d, NOW)[1], 5 * 60 + 1)

    def test_resume_never_waits(self):
        from unittest import mock
        with mock.patch.dict("os.environ", {"FILM_VIDEO_ID": "x" * 11}), mock.patch.object(u, "for_project", side_effect=AssertionError):
            self.assertEqual(u.main(["proj", "--max-wait", "90"]), 0)

    def test_agrees_with_the_guard(self):
        import yt_policy_guard as y
        ts = [H(19)]
        at = u.opens(ts, NOW, y.DAY_CAP, y.WEEK_CAP)
        up = [{"id": "x", "title": "x", "description": "", "at": ts[0].isoformat()}]
        for now, blocked in ((at - dt.timedelta(minutes=2), True), (at, False)):
            try:
                y.check_against_channel(up, "none", "", "", "موضوع", now)
            except y.Blocked as e:
                self.assertEqual("G3" in str(e), blocked, str(e))


if __name__ == "__main__":
    unittest.main()
