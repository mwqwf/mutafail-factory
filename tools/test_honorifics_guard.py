# -*- coding: utf-8 -*-
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
os.environ["HONORIFICS_LOG"] = str(Path(tempfile.gettempdir()) / "honorifics_test_log.jsonl")
import honorifics_guard as hg  # noqa: E402


class HonorificsTest(unittest.TestCase):
    def setUp(self):
        self.g = hg.Guard()

    def kinds(self, text, spoken=True, role=""):
        return [(v["kind"], v["name"]) for v in self.g.check_text(text, spoken=spoken, role=role)]

    def test_clean_spoken(self):
        t = "قال رسول الله صلى الله عليه وسلم لخالد بن الوليد رضي الله عنه، ثم سار صلاح الدين رحمه الله."
        self.assertEqual(self.kinds(t), [])

    def test_missing_all(self):
        t = "قال النبي ثم خرج خالد وقطز."
        ks = [k for k, _ in self.kinds(t)]
        self.assertEqual(sorted(ks), ["companion", "figure", "prophet"])

    def test_symbol_spoken_rejected_written_ok(self):
        t = "قال النبي ﷺ."
        self.assertEqual(len(self.kinds(t, spoken=True)), 1)
        self.assertEqual(self.kinds(t, spoken=False), [])

    def test_female_form(self):
        self.assertEqual(self.kinds("قالت عائشة رضي الله عنها."), [])
        vs = self.g.check_text("قالت عائشة رضي الله عنه.", spoken=True)
        self.assertEqual(len(vs), 1)
        self.assertIn("الجنس", vs[0]["problem"])

    def test_pronoun_ali(self):
        self.assertEqual(self.kinds("مَا كَانَ أَثْقَلَ عَلَيَّ مِمَّا أَمَرَنِي بِهِ."), [])
        self.assertEqual(self.kinds("واشتد علي الأمر"), [])

    def test_umr_life(self):
        self.assertEqual(self.kinds("سيف بقي يحمل أثر بدر عمرا كاملا."), [])
        self.assertEqual(self.kinds("قضى عمره في القتال."), [])

    def test_shared_names(self):
        self.assertEqual(self.kinds("فَجُعِلَ ابْنُهُ عَلِيٌّ سُلْطَانًا."), [])
        self.assertEqual(self.kinds("حمل على جناح تقي الدين عمر."), [])
        self.assertEqual(self.kinds("فقيهه أبو نصر البخاري"), [])
        self.assertEqual(self.kinds("غرق محمد المتوكل."), [])
        self.assertEqual(self.kinds("المؤرخ محمد عبد الله عنان"), [])
        self.assertEqual(self.kinds("أبو موسى بن نصير فاتح الأندلس"), [])

    def test_nasab_and_tribe(self):
        self.assertEqual(self.kinds("محيو بن أبي بكر جد ملوك بني مرين"), [])
        self.assertEqual(self.kinds("بنو عدي قوم"), [])

    def test_opponent_role_skipped(self):
        self.assertEqual(self.kinds("قد عرض لها محمد في أصحابه", role="I"), [])

    def test_shahada(self):
        self.assertEqual(self.kinds("أشهد أن لا إله إلا الله وأن محمدا رسول الله."), [])

    def test_oath_after_salah(self):
        self.assertEqual(self.kinds("فقال صلى الله عليه وسلم: والذي نفس محمد بيده"), [])

    def test_other_prophet(self):
        vs = self.g.check_text("قال نبي الله موسى لقومه", spoken=True)
        self.assertTrue(any(v["kind"] == "other_prophet" for v in vs))
        self.assertEqual(self.kinds("قال نبي الله موسى عليه السلام لقومه"), [])

    def test_split_blocks(self):
        items = [
            {"file": "blocks.json", "line": 1, "role": "N", "spoken": True, "id": "d_006_2",
             "text": "وَقَفَ النَّبِيُّ صَلَّى اللَّهُ عَلَيْهِ"},
            {"file": "blocks.json", "line": 2, "role": "N", "spoken": True, "id": "d_006_3",
             "text": "وَسَلَّمَ مُسْتَقْبِلَ الْقِبْلَةِ"},
        ]
        self.assertEqual(hg.check_items(items, self.g), [])

    def test_suggest_fixes(self):
        t = "خرج خالد بن الوليد إلى صلاح الدين."
        vs = self.g.check_text(t, spoken=True)
        fixed = hg.suggest_text(t, vs)
        self.assertEqual(self.g.check_text(fixed, spoken=True), [])

    def test_no_bypass_flag(self):
        src = Path(hg.__file__).read_text(encoding="utf-8")
        self.assertNotIn("--skip", src)
        self.assertNotIn("BYPASS", src)

    def test_verb_ammar(self):
        self.assertEqual([n for _, n in self.kinds("فَعَمَّرَ الْعَادِلُ أَخُو صَلَاحِ الدِّينِ رحمه الله")], [])
        self.assertEqual([n for _, n in self.kinds("فعمر العادل اخوه")], [])
        self.assertEqual([n for _, n in self.kinds("فقال عمر لابي بكر")], ["عمر", "لابي بكر"])

    def test_dual_list(self):
        self.assertEqual(self.kinds("عكاشة بن محصن وثابت بن اكرم رضي الله عنهما"), [])
        self.assertEqual(self.kinds("عبد الله بن عمرو رضي الله عنهما"), [])
        self.assertEqual(len(self.kinds("قال خالد رضي الله عنهما")), 1)

    def test_ottoman_muhammad(self):
        a = hg.check_items([{"file": "s", "line": 1, "role": "", "text": "أول ما فعله السلطان الشاب أن قصد البوسفور", "spoken": True},
                            {"file": "s", "line": 2, "role": "", "text": "فأمر محمد أن تبنى قبالتها", "spoken": True}])
        self.assertEqual(a, [])
        b = hg.check_items([{"file": "s", "line": 1, "role": "", "text": "قال السلطان لأصحابه", "spoken": True},
                            {"file": "s", "line": 2, "role": "", "text": "ثم جاء محمد بالهدى", "spoken": True}])
        self.assertEqual(len(b), 1)

    def test_shared_names_places(self):
        self.assertEqual(self.kinds("ينزل الى القرن الذهبي."), [])
        self.assertEqual(self.kinds("ولي عهده ابو بكر."), [])
        self.assertEqual(len(self.kinds("وقال الامام الذهبي عن سعد رضي الله عنه.")), 1)
        self.assertEqual(len(self.kinds("فكتب أبو بكر إلى رجل.")), 1)


if __name__ == "__main__":
    unittest.main()
