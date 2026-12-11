# -*- coding: utf-8 -*-
"""اختبارات حارس أصالة الريل (تعليق الربح 2026-12-11: محتوى متكرر)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reel_originality_guard as g  # noqa: E402

# قالب حلقات نعيم المرفوض: الافتتاح والختام نفسهما مع تبديل اسم المكان
def naim_like(place):
    return [f"نعيم يبلغ نار {place} ولو كشف انقطع.", "يعرفونه نديمهم القديم.", "يجلس بينهم وظهره للهب.",
            "ينهض نعيم ويخفي يده.", "يخرج ولا يلتفت.", f"فماذا يقول عند {place} إذا بلغه؟"]


GOOD_A = ["ضرب الصفّان على الماء قبل الفجر.", "سبق المسلمون إلى البئر وردموا ما دونها.",
          "عطش الجيش الآخر وجاء يطلب الماء.", "فكان الماء أول ما حُسم في بدر."]
GOOD_B = ["حمل خالد الراية حين سقط القادة الثلاثة.", "انحاز بالجيش ليلًا وبدّل الميمنة بالميسرة.",
          "ظنّ الروم أن مددًا وصل فتراجعوا.", "وعاد الجيش من مؤتة سالمًا."]


def project(d, reels, blocks, channel="history", **pub):
    d.mkdir(parents=True, exist_ok=True)
    (d / "blocks.json").write_text(json.dumps(blocks, ensure_ascii=False), encoding="utf-8")
    (d / "reels.json").write_text(json.dumps(reels, ensure_ascii=False), encoding="utf-8")
    (d / "publish.json").write_text(json.dumps(dict(channel=channel, **pub), ensure_ascii=False), encoding="utf-8")
    return d


def reel_set(*specs):
    """specs: (rid, title, event, lines, extra)"""
    reels, blocks = [], []
    for rid, title, event, lines, extra in specs:
        ids = []
        for i, t in enumerate(lines):
            bid = f"{rid}_{i}"
            blocks.append({"id": bid, "role": "N", "text": t, "reel_only": True})
            ids.append(bid)
        r = dict(dict(id=rid, title=title, blocks=ids, complete=True), **extra)
        if event:
            r["event"] = event
        reels.append(r)
    return reels, blocks


class Guard(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.research = base / "ops" / "research"
        self.research.mkdir(parents=True)
        self._old = (g.RESEARCH, g.LEDGER)
        g.RESEARCH, g.LEDGER = self.research, base / "ledger.json"

    def tearDown(self):
        g.RESEARCH, g.LEDGER = self._old
        self.tmp.cleanup()

    def proj(self, name, *specs, **pub):
        reels, blocks = reel_set(*specs)
        return project(self.research / name, reels, blocks, **pub)

    def test_independent_complete_reels_pass(self):
        p = self.proj("badr", ("r1", "من سبق إلى ماء بدر", "ماء بدر", GOOD_A, {}),
                      ("r2", "كيف نجا جيش مؤتة", "انحياز مؤتة", GOOD_B, {}))
        self.assertEqual(g.check(p), [])

    def test_hanging_question_and_end_q_fail(self):
        lines = GOOD_A[:-1] + ["فمن يصل إلى الماء أولًا؟"]
        p = self.proj("q", ("r1", "ماء بدر", "ماء بدر", lines, {"complete": False, "end_q": "من سبق؟"}))
        errs = "\n".join(g.check(p))
        self.assertIn("بلا خاتمة", errs)
        self.assertIn("السطر الأخير", errs)

    def test_series_referral_and_previous_fail(self):
        lines = GOOD_A[:-1] + ["وَالْحَلْقَةُ التَّالِيَةُ فِي السِّلْسِلَةِ."]
        p = self.proj("s", ("r1", "ماء بدر", "ماء بدر", lines, {}), previous="https://youtube.com/shorts/x")
        errs = "\n".join(g.check(p))
        self.assertIn("إحالة", errs)
        self.assertIn("previous", errs)

    def test_answer_in_film_fails(self):
        p = self.proj("f", ("r1", "ماء بدر", "ماء بدر", GOOD_A[:-1] + ["والجواب في الفيلم الكامل."], {}))
        self.assertTrue(any("إحالة" in e for e in g.check(p)))

    def test_event_required_and_one_reel_per_event(self):
        p = self.proj("e", ("r1", "ماء بدر", "", GOOD_A, {}),
                      ("r2", "انحياز مؤتة", "ماء بدر", GOOD_B, {}), ("r3", "الريح", "ماء بدر", ["هبت الريح.", "فانطفأت النار."], {}))
        errs = "\n".join(g.check(p))
        self.assertIn("`event`", errs)
        self.assertIn("الحدث نفسه", errs)

    def test_templated_siblings_fail(self):
        p = self.proj("n", ("r1", "نعيم عند قريظة", "قريظة", naim_like("قريظة")[:-1] + ["فرجع القوم عن الخروج."], {}),
                      ("r2", "نعيم عند غطفان", "غطفان", naim_like("غطفان")[:-1] + ["فتفرق الأحلاف."], {}))
        self.assertTrue(any("بقالب واحد" in e for e in g.check(p)))

    def test_template_against_earlier_project_same_channel_only(self):
        self.proj("old", ("r1", "نعيم عند قريظة", "قريظة", naim_like("قريظة")[:-1] + ["فرجع القوم."], {}))
        new = self.proj("new", ("r1", "نعيم عند غطفان", "غطفان", naim_like("غطفان")[:-1] + ["فتفرقوا."], {}))
        self.assertTrue(any("ريلًا سابقًا" in e for e in g.check(new)))
        other = self.proj("other", ("r1", "نعيم عند غطفان", "غطفان", naim_like("غطفان")[:-1] + ["فتفرقوا."], {}),
                          channel="hikayat")
        self.assertEqual(g.check(other), [])

    def test_shared_title_prefix_is_a_series_template(self):
        for i, (ev, lines) in enumerate((("ماء بدر", GOOD_A), ("انحياز مؤتة", GOOD_B))):
            self.proj(f"p{i}", ("r1", f"قصة كعب: موقف {i}", ev, lines, {}))
        new = self.proj("p9", ("r1", "قصة كعب: الخاتمة", "توبة كعب", ["نزلت التوبة فجرًا.", "وبُشّر كعب فخرّ ساجدًا."], {}))
        self.assertTrue(any("بادئة العنوان" in e for e in g.check(new)))

    def test_ledger_record_catches_published_reel_and_skips_own(self):
        old = self.proj("pub", ("r1", "نعيم عند قريظة", "قريظة", naim_like("قريظة")[:-1] + ["فرجع القوم."], {}))
        g.record(old)
        led = json.loads(g.LEDGER.read_text(encoding="utf-8"))
        self.assertNotIn("قريظة", json.dumps(led, ensure_ascii=False))  # بصمات لا نص مقروء
        import shutil
        shutil.rmtree(old)
        self.assertEqual(g.check(self.proj("pub", ("r1", "نعيم عند قريظة", "قريظة", naim_like("قريظة")[:-1] + ["فرجع القوم."], {}))), [])
        new = self.proj("x", ("r1", "نعيم عند أبي سفيان", "أبو سفيان", naim_like("أبي سفيان")[:-1] + ["فارتاب القوم."], {}))
        self.assertTrue(any("pub/r1" in e for e in g.check(new)))

    def test_teaser_is_exempt_from_payoff_only(self):
        p = self.proj("t", ("r1", "قريباً: فتح جديد", "", ["قريباً على القناة."], {"teaser": True, "complete": False}))
        self.assertEqual(g.check(p), [])

    def test_repo_seed_ledger_and_wiring(self):
        led = json.loads(self._old[1].read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(led["reels"]), 13)
        self.assertEqual({r["channel"] for r in led["reels"]}, {"history", "hikayat"})
        import preproduction_gate
        self.assertIn("reel_originality_guard.py", preproduction_gate.TOOLS)
        rules = g.rules()
        for k in ("line_match", "template_lines", "opening", "closing", "title", "title_prefix_max_others", "event_cap"):
            self.assertIn(k, rules)

    def test_reel_cards_default_to_complete(self):
        import cards
        self.assertEqual(set(cards.reel_cards({"title": "ماء بدر"})), {"title", "hook"})
        # حتى مع `end_q` القديم لا بطاقة سؤال معلّق ولا «الجواب في الفيلم الكامل» (تصحيح المالك 2026-12-11)
        self.assertEqual(set(cards.reel_cards({"title": "ماء بدر", "end_q": "من سبق؟", "complete": False})),
                         {"title", "hook"})
        src = (HERE / "cards.py").read_text(encoding="utf-8")
        self.assertNotIn("'الجواب في الفيلم الكامل'", src)
        self.assertNotIn("rcta1", src)

    def test_opening_reel_cut_from_film_fails(self):
        p = self.proj("o", ("r1", "ماء بدر", "ماء بدر", GOOD_A, {"from_film": "TR1", "cut_into": 3.5}))
        self.assertTrue(any("from_film" in e for e in g.check(p)))

    def test_opening_reel_tool_refuses_without_touching_project(self):
        import subprocess
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([sys.executable, str(HERE / "mkreel_open.py"), d, "r1"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)
            self.assertIn("موقوف", r.stderr)
            self.assertEqual(list(Path(d).iterdir()), [])

    def test_reel_builders_have_no_film_referral_or_end_card(self):
        film = (HERE / "mkreel_film.py").read_text(encoding="utf-8")
        for bad in ("end.png", "COMPLETE", "'cta1'", "END_T"):
            self.assertNotIn(bad, film)
        self.assertNotIn('ar("والفيلم', (HERE / "mkreel3d.py").read_text(encoding="utf-8"))
        # الفيلم الطويل لا يتأثّر: رفض ريل يبقى غير مانع في خطوة الريلزات
        wf = (HERE.parent / ".github" / "workflows" / "weekly-film.yml").read_text(encoding="utf-8")
        self.assertIn('mkreel_open.py proj "$r" || echo', wf)

    def test_no_fixed_reel_count_in_precheck(self):
        src = (HERE / "precheck.py").read_text(encoding="utf-8")
        self.assertNotIn("!= 2", src)
        self.assertNotIn("ريلزان اثنان لا غير", src)


if __name__ == "__main__":
    unittest.main()
