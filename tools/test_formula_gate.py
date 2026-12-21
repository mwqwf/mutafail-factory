# -*- coding: utf-8 -*-
"""بوّابة وصفة الأثر (درس عمّورية 2026-12-21): تمسك ما فشلت به عمّورية وتجيز تركيبة الأفلام التي انفجرت."""
import json, os, shutil, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import formula_gate as fg

GRAVE = "Style: deep, grave and epic, with weight and suspense.\nPace: natural and brisk, never slow."
FAST = "Style: curious, intimate.\nPace: fast but every word clear."


def proj(blocks, titles, thumbs):
    d = tempfile.mkdtemp()
    for n, v in (('blocks.json', blocks), ('titles.json', titles), ('thumbs.json', {'thumbs': thumbs})):
        json.dump(v, open(os.path.join(d, n), 'w', encoding='utf-8'), ensure_ascii=False)
    return d


class FormulaGate(unittest.TestCase):
    def test_winning_recipe_passes(self):
        d = proj([{'id': 'd_001', 'role': 'N', 'director': GRAVE, 'text': 'خَالِدُ بْنُ الْوَلِيدِ يَتَقَدَّمُ إِلَى هُرْمُزَ'},
                  {'id': 'd_002', 'role': 'N', 'director': GRAVE, 'text': 'وَفُرْسَانُ فَارِسَ يَنْتَظِرُونَ الْغَدْرَ'}],
                 {'hero': 'خالد بن الوليد', 'pairs': [{'title': 'دعا خالد بن الوليد إلى المبارزة… وفرسانه ينتظرون الغدر'}]},
                 [{'id': 'a', 'text': ['دعاه للمبارزة', 'ليغدر به'], 'concept': 'خالد من الخلف يواجه هرمز الغاضب والفرسان خلفه'}])
        self.addCleanup(shutil.rmtree, d, True)
        self.assertEqual(fg.check(d), [])

    def test_amorium_failures_are_caught_before_generation(self):
        d = proj([{'id': 'd_001', 'role': 'N', 'director': FAST, 'text': 'وَا مُعْتَصِمَاهْ'},
                  {'id': 'd_002', 'role': 'N', 'director': FAST, 'text': 'قِصَّةٌ يَحْفَظُهَا الْعَرَبُ'},
                  {'id': 'd_003', 'role': 'N', 'director': FAST, 'text': 'سَنَحْفِرُ فِي الْكُتُبِ طَبَقَةً بَعْدَ طَبَقَةٍ'}],
                 {'pairs': [{'title': 'في عمورية تتبعنا صيحة أربعة قرون'}]},
                 [{'id': 'b', 'text': ['ما خلف', 'الحجر'], 'concept': 'سور بوجه حجري أملس وحشو خلفه',
                   'chatgpt_prompt': 'A cracking city wall, making dust. No woman, no Muslim face.'}])
        self.addCleanup(shutil.rmtree, d, True)
        errs = ' | '.join(fg.check(d))
        for k in ('لا بطل', 'منهج', 'بلا إنسان', 'مهيب', 'سريع'):
            self.assertIn(k, errs)


if __name__ == '__main__':
    unittest.main()
