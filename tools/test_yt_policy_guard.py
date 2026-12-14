# -*- coding: utf-8 -*-
"""اختبارات حارس سياسة يوتيوب (أمر المالك 2026-12-14) ونقطة العبور الوحيدة للرفع."""
import datetime as dt
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import yt_policy_guard as g  # noqa: E402

NOW = dt.datetime(2026, 12, 20, 12, tzinfo=dt.timezone.utc)
SRC = "\nالمصادر:\n- تاريخ الطبري، الجزء الثالث\n- البداية والنهاية لابن كثير\n"
CH = "0:00 المقدمة\n2:10 الحشد\n6:40 المعركة\n"


def desc(body="سرد مفصل لوقائع المعركة وأسبابها ونتائجها ودروسها. " * 14):
    return body + "\n" + CH + SRC


def up(title, days_ago, d=""):
    return {"id": "x", "title": title, "description": d,
            "at": (NOW - dt.timedelta(days=days_ago)).isoformat()}


class Chokepoint(unittest.TestCase):
    def test_every_insert_passes_the_guard(self):
        bad = []
        for p in (ROOT / "tools").glob("*.py"):
            if p.name.startswith("test_") or p.name == "yt_policy_guard.py":
                continue
            t = p.read_text(encoding="utf-8", errors="ignore")
            if re.search(r"videos\(\)\s*\.\s*insert\(", t) and "yt_policy_guard.before_upload(" not in t:
                bad.append(p.name)
        self.assertEqual(bad, [], "رفع لا يمر بحارس السياسة")

    def test_no_bypass_in_workflows(self):
        for p in (ROOT / ".github" / "workflows").glob("*.yml"):
            t = p.read_text(encoding="utf-8")
            self.assertNotRegex(t, r"(?i)(skip|bypass|disable)[_-]?(policy|yt_policy|guard)", p.name)
            self.assertNotIn("yt_policy_guard.py --", t, p.name)

    def test_guard_has_no_override(self):
        t = (ROOT / "tools" / "yt_policy_guard.py").read_text(encoding="utf-8")
        self.assertNotRegex(t, r"os\.environ\.get\([^)]*\)\s*(==|in)\s*[\"'(](1|true|yes)", "راية تعطيل في الحارس")


class Rules(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        g.LEDGER = Path(self.tmp.name) / "ledger.json"

    def ok(self, uploads, title="ثبات الأنصار يوم حنين", topic="حنين", d=None):
        g.check_against_channel(uploads, "UC1", title, d or desc(), topic, now=NOW)

    def test_pass(self):
        self.ok([up("سقوط القسطنطينية", 3)])

    def test_cadence_day(self):
        with self.assertRaises(SystemExit):
            self.ok([up("سقوط القسطنطينية", 0.5)])

    def test_cadence_week(self):
        with self.assertRaises(SystemExit):
            self.ok([up("عنوان %d" % i, 1.5 + i) for i in range(4)])

    def test_topic_repeat(self):
        with self.assertRaises(SystemExit):
            self.ok([up("ليلة حنين الأخيرة", 5)])
        g.LEDGER.write_text(json.dumps({"UC1": [{"topic": "حنين", "at": (NOW - dt.timedelta(days=9)).isoformat()}]}))
        with self.assertRaises(SystemExit):
            self.ok([])

    def test_topic_required(self):
        with self.assertRaises(SystemExit):
            self.ok([], topic="")

    def test_title_similar(self):
        with self.assertRaises(SystemExit):
            self.ok([up("ثبات الأنصار في يوم حنين", 3)], topic="الأنصار")

    def test_title_template(self):
        olds = [up("هكذا انتصر خالد بن الوليد", 2 + i) for i in range(1)] + \
               [up(t, 3 + i) for i, t in enumerate(["كيف هزم الروم خالد بن الوليد", "سيف لا ينكسر خالد بن الوليد",
                                                    "يوم الفرسان خالد بن الوليد"])]
        with self.assertRaises(SystemExit):
            self.ok(olds, title="ليلة اليمامة خالد بن الوليد", topic="اليمامة")

    def test_description_rules(self):
        for d in ("قصير" + SRC + CH, desc().replace(SRC, ""), desc().replace(CH, "")):
            with self.assertRaises(SystemExit):
                g.check_description(d)
        g.check_description(desc())

    def test_description_duplicate(self):
        with self.assertRaises(SystemExit):
            self.ok([up("سقوط القسطنطينية", 3, desc())])

    def test_body(self):
        g.check_body({"status": {"containsSyntheticMedia": True, "selfDeclaredMadeForKids": False}})
        for st in ({"containsSyntheticMedia": False, "selfDeclaredMadeForKids": False},
                   {"containsSyntheticMedia": True}):
            with self.assertRaises(SystemExit):
                g.check_body({"status": st})

    def test_rights(self):
        p = Path(self.tmp.name)
        with self.assertRaises(SystemExit):
            g.check_rights(str(p))
        (p / "rights.json").write_text(json.dumps({"music": "none", "images": [{"file": "a.jpg", "license": "generated-by-us"}],
                                                   "maps": [{"file": "m.png", "license": "cc-by-sa", "source": "https://x"}]}))
        g.check_rights(str(p))
        for bad in ({"music": "nasheed"}, {"music": "none", "clips": [{"file": "c.mp4", "license": "unknown"}]},
                    {"music": "none", "images": [{"file": "b.jpg", "license": "cc0"}]}):
            (p / "rights.json").write_text(json.dumps(bad))
            with self.assertRaises(SystemExit):
                g.check_rights(str(p))

    def test_plan_blocks_reels(self):
        for meta in ({"reels": [{"file": "r1.mp4"}], "topic": "x"}, {"reels_only": True, "topic": "x"}):
            with self.assertRaises(SystemExit):
                g.plan(self.tmp.name, meta)

    def test_live_policy_change_blocks(self):
        import policy_watch
        snap = g.POLICY_DIR / "snapshots"
        name = next(iter(policy_watch.PAGES))
        orig = g.POLICY_DIR
        try:
            g.POLICY_DIR = Path(self.tmp.name)
            (g.POLICY_DIR / "snapshots").mkdir()
            for n in policy_watch.PAGES:
                (g.POLICY_DIR / "snapshots" / (n + ".txt")).write_text("سطر سياسة طويل بما يكفي ليُحسب سطرًا جوهريًا هنا\n" * 20)
            same = lambda u: "سطر سياسة طويل بما يكفي ليُحسب سطرًا جوهريًا هنا\n" * 20
            g.check_live_policies(fetch=same)
            with self.assertRaises(SystemExit):
                g.check_live_policies(fetch=lambda u: same(u) + "سطر جديد أضافته يوتيوب إلى السياسة اليوم للتو\n")
            def boom(u):
                raise OSError("net")
            with self.assertRaises(SystemExit):
                g.check_live_policies(fetch=boom)
            (g.POLICY_DIR / "CHANGED.md").write_text("x")
            with self.assertRaises(SystemExit):
                g.check_live_policies(fetch=same)
        finally:
            g.POLICY_DIR = orig
        self.assertTrue(snap.exists() and name)


if __name__ == "__main__":
    unittest.main()
