# -*- coding: utf-8 -*-
"""اختبار حارس التكافؤ: حالة إيجابية وسلبية لكل قناة بالقواعد نفسها، وبوّابة المصادر."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import channel_parity_guard as guard
import gate_receipts
import source_in_film_gate as src

CFG = json.loads((Path(__file__).resolve().parents[1] / "ops/channels/parity.json").read_text(encoding="utf-8"))
DESC_OK = "قصة.\n\nالمصادر ودرجة الرواية:\n- صحيح البخاري ٢٧٣١ — صحيح.\n- مسند أحمد ١٨٩١٠ — إسناده حسن.\n"


def make_project(channel, description=DESC_OK, blocks=None):
    root = Path(tempfile.mkdtemp())
    (root / "production_review.json").write_text(json.dumps(
        {"decision": "approved", "channel": channel, "channel_id": CFG["channels"][channel]["id"], "sha256": {}}), encoding="utf-8")
    (root / "blocks.json").write_text(json.dumps(blocks or [{"id": "d_001", "text": "رَأَى الرَّجُلُ الْقَيْدَ عَلَى الرَّمْلِ."}], ensure_ascii=False), encoding="utf-8")
    (root / "publish.json").write_text(json.dumps({"film": {"title": "قصة", "description": description}}, ensure_ascii=False), encoding="utf-8")
    return root


def seal_all(root, channel, skip=(), status=True):
    for name in CFG["common"]["pre_receipts"]:
        if name not in skip:
            gate_receipts.write(root, name, channel, status)


class Guard(unittest.TestCase):
    def test_positive_both_channels(self):
        for channel in CFG["channels"]:
            root = make_project(channel)
            seal_all(root, channel)
            self.assertEqual(guard.problems_pre(root), [], channel)

    def test_missing_receipt_fails_for_every_gate_and_channel(self):
        for channel in CFG["channels"]:
            for name in CFG["common"]["pre_receipts"]:
                root = make_project(channel)
                seal_all(root, channel, skip=(name,))
                bad = guard.problems_pre(root)
                self.assertTrue(any(name in b for b in bad), (channel, name, bad))

    def test_failed_receipt_wrong_channel_and_stale_inputs(self):
        root = make_project("hikayat")
        seal_all(root, "hikayat")
        gate_receipts.write(root, "text_gate", "hikayat", False, ["خطأ"])
        self.assertTrue(any("text_gate" in b and "رفضت" in b for b in guard.problems_pre(root)))
        root = make_project("hikayat")
        seal_all(root, "history")
        self.assertTrue(any("قناة أخرى" in b for b in guard.problems_pre(root)))
        root = make_project("history")
        seal_all(root, "history")
        (root / "blocks.json").write_text("[]", encoding="utf-8")
        self.assertTrue(any("تغيّرت مدخلات" in b for b in guard.problems_pre(root)))

    def test_identity_mismatch(self):
        root = make_project("hikayat")
        review = json.loads((root / "production_review.json").read_text(encoding="utf-8"))
        review["channel_id"] = CFG["channels"]["history"]["id"]
        (root / "production_review.json").write_text(json.dumps(review), encoding="utf-8")
        with self.assertRaises(ValueError):
            guard.problems_pre(root)

    def test_export_requires_receipts_for_the_exact_file(self):
        for channel in CFG["channels"]:
            root = make_project(channel)
            seal_all(root, channel)
            media = root / "film.mp4"
            media.write_bytes(b"x" * 100)
            self.assertTrue(guard.problems_export(root, media))
            sha = gate_receipts.sha256(media)
            for name in CFG["common"]["export_receipts"]:
                gate_receipts.write(root, name, channel, True, inputs={"film.mp4": sha}, export_sha=sha)
            self.assertEqual(guard.problems_export(root, media), [], channel)
            media.write_bytes(b"y" * 100)
            self.assertTrue(guard.problems_export(root, media))


class Sources(unittest.TestCase):
    def test_sources_in_narration_cards_thumbs_and_plans_fail_on_both_channels(self):
        for channel in CFG["channels"]:
            for blocks in ([{"id": "d_001", "text": "رَوَاهُ البُخَارِيُّ فِي صَحِيحِهِ."}],
                           [{"id": "d_001", "text": "المصدر: صحيح البخاري"}]):
                root = make_project(channel, blocks=blocks)
                self.assertTrue(src.check_in_film(root), (channel, blocks))
            root = make_project(channel)
            (root / "cards.json").write_text(json.dumps([{"id": "c1", "text": "المصادر: ابن هشام (٢/٣١٨)"}], ensure_ascii=False), encoding="utf-8")
            self.assertTrue(src.check_in_film(root))
            root = make_project(channel)
            (root / "thumbs.json").write_text(json.dumps({"thumbs": [{"file": "a.png", "text": ["رواه مسلم"]}]}, ensure_ascii=False), encoding="utf-8")
            self.assertTrue(src.check_in_film(root))
            root = make_project(channel)
            (root / "production_plan.md").write_text("- ختام: بطاقة مصادر مكتوبة على الشاشة آخر 7 ث\n", encoding="utf-8")
            self.assertTrue(src.check_in_film(root))
            root = make_project(channel)
            (root / "production_plan.md").write_text("حُذفت بطاقة المصادر بأمر المالك (المصادر في الوصف فقط)\n", encoding="utf-8")
            self.assertEqual(src.check_in_film(root), [])

    def test_clean_story_passes(self):
        for channel in CFG["channels"]:
            self.assertEqual(src.check_in_film(make_project(channel)), [])

    def test_description_requires_sources_with_grades_and_inventory(self):
        terms = CFG["common"]["grade_terms"]
        self.assertEqual(src.check_description(make_project("hikayat"), terms), [])
        self.assertTrue(src.check_description(make_project("hikayat", description="قصة بلا مصادر."), terms))
        self.assertTrue(src.check_description(make_project("history", description="قصة.\n\nالمصادر:\n- صحيح البخاري.\n- مسند أحمد.\n".replace("صحيح", "")), terms))
        root = make_project("hikayat")
        (root / "sources.md").write_text("| م1 | صحيح البخاري | ٢٧٣١ | صحيح |\n| م4 | دلائل النبوة للبيهقي | — | بلا درجة |\n", encoding="utf-8")
        bad = src.check_description(root, terms)
        self.assertTrue(any("م4" in b for b in bad), bad)
        pub = json.loads((root / "publish.json").read_text(encoding="utf-8"))
        pub["sources_omitted"] = {"م4": "شاهد بلا درجة"}
        (root / "publish.json").write_text(json.dumps(pub, ensure_ascii=False), encoding="utf-8")
        self.assertEqual(src.check_description(root, terms), [])

    def test_on_screen_declaration(self):
        self.assertTrue(src.check_on_screen({}))
        self.assertTrue(src.check_on_screen({"on_screen_text": [], "on_screen_review": ""}))
        self.assertEqual(src.check_on_screen({"on_screen_text": ["اشترك"], "on_screen_review": "0:10 و5:00"}), [])
        self.assertTrue(src.check_on_screen({"on_screen_text": ["المصادر", "صحيح البخاري — صحيح"], "on_screen_review": "6:07"}))


if __name__ == "__main__":
    unittest.main()
