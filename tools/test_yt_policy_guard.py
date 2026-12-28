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

    def test_plan_reels_need_conditions(self):
        g.YPP_REVIEW = Path(self.tmp.name) / "ypp.json"
        for meta in ({"reels": [{"file": "r1.mp4", "title": "x"}], "topic": "x"}, {"reels_only": True, "topic": "x"}):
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


class LongFilmCadence(unittest.TestCase):
    """G15: وتيرة الأفلام الطويلة قبل قرار المراجعة، دون مساس بـG3."""

    def bad(self, publish_at, history=()):
        with self.assertRaises(g.Blocked) as c:
            g.check_long_film_cadence(publish_at, list(history))
        self.assertIn("G15", str(c.exception))

    def test_gap_six_days(self):
        last = dt.datetime(2026, 12, 15, 19, 39, tzinfo=dt.timezone.utc)
        self.bad("2026-12-20T18:00:00+00:00", [last])          # أقل من 6 أيام
        g.check_long_film_cadence("2026-12-22T18:00:00+00:00", [last])  # ≥6 أيام

    def test_max_three_before_review(self):
        hist = ["2026-12-18T18:00:00+00:00", "2026-12-24T18:00:00+00:00",
                "2026-12-30T18:00:00+00:00"]
        self.bad("2027-01-05T18:00:00+00:00", hist)  # رابع قبل القرار ولو بفارق 6 أيام
        # فيلمان في النافذة: الثالث جائز بفارق ≥6 أيام
        g.check_long_film_cadence("2026-12-30T18:00:00+00:00", hist[:2])

    def test_freeze_last_72_hours(self):
        for day in ("2027-01-07", "2027-01-08", "2027-01-09", "2027-01-10"):
            self.bad(day + "T18:00:00+00:00")
        g.check_long_film_cadence("2027-01-06T18:00:00+00:00")
        g.check_long_film_cadence("2027-01-11T18:00:00+00:00")  # بعد يوم إعادة التقديم

    def test_outside_window_unrestricted_by_g15(self):
        g.check_long_film_cadence("2026-12-16T18:00:00+00:00",
                                  ["2026-12-15T18:00:00+00:00"])
        g.check_long_film_cadence("2027-02-01T18:00:00+00:00",
                                  ["2027-01-31T18:00:00+00:00"])

    def test_cadence_is_per_channel(self):
        """أمر المالك 2026-12-19: فيلم الحكايات لا يؤخّر نشر المعارك."""
        with tempfile.TemporaryDirectory() as d:
            old_ledger, old_shorts = g.LEDGER, g.SHORTS_LEDGER
            try:
                g.LEDGER = Path(d) / "ledger.json"
                g.SHORTS_LEDGER = Path(d) / "shorts.json"
                g.LEDGER.write_text(json.dumps({
                    g.CHANNEL_IDS["history"]: [{"id": "h1", "at": "2026-12-15T19:39:00+00:00"}],
                    g.CHANNEL_IDS["hikayat"]: [{"id": "k1", "at": "2026-12-19T09:42:00+00:00"}],
                }), encoding="utf-8")
                g.SHORTS_LEDGER.write_text("{}", encoding="utf-8")
                hist = g.long_film_history("history")
                g.check_long_film_cadence("2026-12-22T18:00:00+00:00", hist)  # ستة أيام بعد فيلم المعارك
                with self.assertRaises(g.Blocked):
                    g.check_long_film_cadence("2026-12-22T18:00:00+00:00", g.long_film_history("hikayat"))
                self.assertEqual(len(g.long_film_history()), 2)  # قناة مجهولة: السجل كله
                proj = Path(d) / "p"
                (proj / "work-start").mkdir(parents=True)
                (proj / "work-start" / "x.json").write_text('{"channel": "history"}', encoding="utf-8")
                self.assertEqual(g.project_channel(proj), "history")
            finally:
                g.LEDGER, g.SHORTS_LEDGER = old_ledger, old_shorts

    def test_plan_checks_cadence_from_ledger(self):
        with tempfile.TemporaryDirectory() as d:
            old_ledger, old_shorts = g.LEDGER, g.SHORTS_LEDGER
            try:
                g.LEDGER = Path(d) / "ledger.json"
                g.SHORTS_LEDGER = Path(d) / "shorts.json"
                g.LEDGER.write_text(json.dumps({"UC1": [
                    {"id": "f1", "title": "فيلم", "topic": "س", "at": "2026-12-15T19:39:00+00:00"},
                    {"id": "s1", "title": "شورت", "topic": "س", "at": "2026-12-21T18:00:00+00:00"},
                ]}), encoding="utf-8")
                g.SHORTS_LEDGER.write_text(json.dumps({"UC1": [{"id": "s1"}]}), encoding="utf-8")
                # الشورت في السجل لا يُحسب فيلمًا طويلًا في الوتيرة
                self.assertEqual(len(g.long_film_history()), 1)
                with self.assertRaises(g.Blocked) as c:
                    g.plan(d, {"topic": "موضوع", "publishAt": "2027-01-08T18:00:00+00:00"})
                self.assertIn("G15", str(c.exception))
                with self.assertRaises(g.Blocked) as c:
                    g.plan(d, {"topic": "موضوع", "publishAt": "2026-12-20T18:00:00+00:00"})
                self.assertIn("G15", str(c.exception))
            finally:
                g.LEDGER, g.SHORTS_LEDGER = old_ledger, old_shorts


SCRIPT = ("حين وصل خبر الحصار إلى المدينة لم يكن في الحصن إلا مئة رجل، فأمر قائدهم بإشعال النيران على الأسوار كلها "
          "ليظن العدو أن الجيش كبير. وفي الصباح رأى العدو الدخان يملأ الأفق فتراجع دون قتال، ونجا الحصن بحيلة واحدة.")


def short(**kw):
    d = {"script": SCRIPT, "written_for_short": True, "voiceover": True, "standalone": "حيلة النيران على الأسوار",
         "structure": ["خطر", "حيلة", "نتيجة"], "text_only": False, "film_seconds": 5, "motion_seconds": 40,
         "thumbnail_text": "حيلة النيران"}
    d.update(kw)
    return d


class Shorts(unittest.TestCase):
    """كل شرط من الشروط التسعة يُسقط النشر وحده."""
    TODAY = dt.date(2027, 1, 20)
    TITLE = "حيلة النيران التي أنقذت الحصن"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        g.YPP_REVIEW = Path(self.tmp.name) / "ypp.json"
        g.YPP_REVIEW.write_text(json.dumps({"decision": "approved", "decided_at": "2027-01-14"}), encoding="utf-8")

    def m(self, sh=None, title=None, film="", today=None):
        g.check_short_manifest(short() if sh is None else sh, title or self.TITLE, film, today or self.TODAY)

    def f(self, sh=None, hist=(), audio=True, frozen=0.0, d=60.0, now=None):
        g.check_short_file_and_history("x.mp4", sh or short(), "UC1", now=now or NOW.replace(year=2027, month=1, day=20),
                                       history=list(hist), measure=lambda p: (1080, 1920, d, audio, frozen))

    def bad(self, code, fn, *a, **k):
        with self.assertRaises(g.Blocked) as c:
            fn(*a, **k)
        self.assertIn(code, str(c.exception))

    def test_pass(self):
        self.m()
        self.f()

    def test_s1_date_and_decision(self):
        self.bad("S1", self.m, today=dt.date(2027, 1, 9))
        g.YPP_REVIEW.write_text(json.dumps({"decision": "pending", "decided_at": "2027-01-14"}), encoding="utf-8")
        self.bad("S1", self.m)
        g.YPP_REVIEW.unlink()
        self.bad("S1", self.m)

    def test_s1_battles_only(self):
        """أمر المالك 2026-12-23: المهلة لا تشمل قناة الحكايات، وبقية الشروط تشملها."""
        early = dt.date(2026, 12, 23)
        g.check_short_manifest(short(), self.TITLE, "", early, channel="hikayat")
        self.bad("S1", g.check_short_manifest, short(), self.TITLE, "", early, channel="history")
        self.bad("S2", g.check_short_manifest, short(voiceover=False), self.TITLE, "", early, channel="hikayat")

    def test_s2_narration(self):
        self.bad("S2", self.m, sh=short(voiceover=False))
        self.bad("S2", self.m, sh=short(written_for_short=False))
        self.bad("S2", self.m, sh=short(script="«" + SCRIPT + "»"))
        self.bad("S2", self.f, audio=False)

    def test_s3_similar_to_previous(self):
        newer = {"script": "قافلة تاهت في الصحراء ثم وجدت بئرا مهجورا فنجت من العطش بعد ثلاثة أيام من المسير.",
                 "structure": ["ج", "د"]}
        self.bad("S3", self.f, hist=[{"script": SCRIPT, "title": "قديم", "structure": ["أ", "ب"]}, newer])

    def test_s4_repeat_opening_or_structure(self):
        other = ("قصة أخرى تماما عن قافلة تاهت في الصحراء ثلاثة أيام ثم وجدت بئرا مهجورا فشربت ونجت من العطش. "
                 "وكان دليلها شيخا يعرف النجوم، فقادها ليلا نحو الشمال حتى بلغت واحة صغيرة فيها نخل وماء عذب. "
                 "ومكثت القافلة هناك أسبوعا تستريح وتصلح رحالها، ثم مضت إلى الشام تحمل التمر والملح والجلود.")
        first = SCRIPT.split(".")[0]
        self.bad("S4", self.f, hist=[{"script": first + ". " + other, "structure": ["أ", "ب"]}])
        self.bad("S4", self.f, hist=[{"script": other, "structure": ["خطر", "حيلة", "نتيجة"]}])

    def test_s5_film_share_and_retelling(self):
        self.bad("S5", self.f, sh=short(film_seconds=30))
        self.bad("S5", self.m, film=SCRIPT)
        self.bad("S5", self.m, sh=short(standalone=""))

    def test_s6_stills_or_text_only(self):
        self.bad("S6", self.m, sh=short(text_only=True))
        self.bad("S6", self.f, sh=short(motion_seconds=10))
        self.bad("S6", self.f, frozen=40.0)

    def test_s8_title_and_description(self):
        self.bad("S8", self.m, title="أعظم سر لن تصدقه أبدا")
        self.bad("S8", g.check_short_description, "وصف قصير")

    def test_s9_weekly_cap(self):
        now = NOW.replace(year=2027, month=1, day=20)
        h = [{"script": "نص %d مختلف كليا عن غيره في موضوعه وألفاظه" % i, "structure": [str(i), "ب"],
              "at": (now - dt.timedelta(days=i + 1)).isoformat()} for i in range(3)]
        self.bad("S9", self.f, hist=h, now=now)

    def test_owner_exception_is_one_film_one_extra(self):
        import locks
        from unittest import mock
        film = lambda slug, exp="2999-01-01", why="نص المالك": {"key": "G15_cap", "value": "+1", "slug": slug,
                                                               "owner_decision": why, "expires": exp}
        hist = ["2026-12-19T18:00:00+00:00", "2026-12-23T18:00:00+00:00", "2026-12-24T18:00:00+00:00"]
        at, f = "2027-01-04T17:00:00+00:00", g.check_long_film_cadence
        with mock.patch.object(locks, "load", return_value={"exceptions": [film("one"), film("old", "2026-01-01"), film("silent", why="")]}):
            for slug in (None, "other", "old", "silent"):   # بلا اسم، أو فيلم آخر، أو استثناء منتهٍ، أو بلا قرار مالك
                self.bad("G15", f, at, hist, slug=slug)
            f(at, hist, slug="one")
            self.bad("G15", f, at, hist + ["2026-12-26T18:00:00+00:00"], slug="one")   # فيلم خامس
            self.bad("G15", f, "2026-12-28T17:00:00+00:00", hist, slug="one")          # فجوة الستة أيام باقية
            self.bad("G15", f, "2027-01-08T17:00:00+00:00", hist, slug="one")          # التجميد باقٍ

    def test_no_shorts_guard_bypass(self):
        src = (Path(__file__).parent / "yt_policy_guard.py").read_text(encoding="utf-8")
        self.assertNotIn("environ.get(\"SHORTS", src)
