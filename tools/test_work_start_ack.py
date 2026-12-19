"""ملف الإقرار ack-*.json في مجلد الاستلام لا يمنع تسجيل استلام جديد للحلقة."""
import json, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class AckDoesNotBlockWorkStart(unittest.TestCase):
    def test_new_record_after_ack(self):
        with tempfile.TemporaryDirectory() as d:
            proj = Path(d)
            (proj / "work-start").mkdir()
            (proj / "work-start" / "ack-x.json").write_text(json.dumps({"worker": "w", "revision": "r"}))
            r = subprocess.run([sys.executable, str(ROOT / "tools/work_start.py"), str(proj), "history",
                                "--worker", "w", "--stage", "s", "--risk", "r", "--prevention", "p"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(len(list((proj / "work-start").glob("*.json"))), 2)


if __name__ == "__main__":
    unittest.main()
