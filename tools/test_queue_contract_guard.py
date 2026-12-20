# -*- coding: utf-8 -*-
import copy
import json
import tempfile
import unittest
from pathlib import Path

import queue_contract_guard as g
from image_prompts import bible, compose

PROMPT = compose({"id": "A", "subject": "A lone horseman seen from behind riding across a white salt flat at distance",
                  "size": "wide", "angle": "eye", "light": "day"}, bible(None))
ACC = {"must_show": "a lone horseman", "must_not": ["any visible face"], "review": list(g.REVIEW_KEYS),
       "max_attempts": 3, "min_sharpness": 120}
THUMB = {"text": ["من يبارز؟"], "evidence": ["وجه الخصم", "نهار ساطع"], "source_asset": "images/A.jpg",
         "chatgpt_prompt": "1920x1080, 16:9, exact Arabic text «من يبارز؟»"}
CONCEPTS = ["وجه فارس قريش قريبا جدا يصرخ بالتحدي وسيفه مرفوع في نهار ساطع عالي التباين",
            "فرس ضخم في الهواء فوق خندق ضيق والتراب يتطاير من حافته في لقطة منخفضة نحو السماء الزرقاء",
            "رجلان في سبخة عند الغروب أحدهما يرى من الخلف والآخر ينظر إليه باحتقار ودائرة غبار حولهما"]


def project(tmp: Path, **over) -> Path:
    data = {
        "queue_items.json": [{"file": "images/A.jpg", "prompt": PROMPT, "size": [3840, 2160], "accept": ACC}],
        "shotlist.json": [{"id": "A", "subject": "a lone horseman"}],
        "shots.json": [{"id": "S1", "file": "A"}, {"id": "S2", "file": "M01"}],
        "routed_assets.json": {"M01": {"kind": "battle_map", "tool": "tools/battlemap.py"}},
        "thumbs.json": {"thumbs": [dict(THUMB, id=k, concept=c, text=[t], chatgpt_prompt="1920x1080, 16:9, «%s»" % t)
                                   for k, c, t in zip("abc", CONCEPTS, ["من يبارز؟", "اقتحم الخندق", "ما أحب"])]},
        "titles.json": {"pairs": [{"title": "عمرو بن عبد ود يعبر الخندق فيخرج إليه علي وحده"},
                                  {"title": "فارس قريش يقتحم الخندق وينادي من يبارز"},
                                  {"title": "مبارزة علي بن أبي طالب وعمرو بن ود في الخندق"}]},
    }
    data.update(over)
    for k, v in data.items():
        (tmp / k).write_text(json.dumps(v, ensure_ascii=False), encoding="utf-8")
    return tmp


class QueueContractTests(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.tmp = Path(d.name)
        self.reg = self.tmp / "reg.json"
        self.reg.write_text(json.dumps({"films": [{"title": "خالد بن الوليد يبارز هرمز", "thumbnails": []}]},
                                       ensure_ascii=False), encoding="utf-8")

    def check(self, **over):
        g.check_project(project(self.tmp, **over), registry=self.reg)

    def blocked(self, rule, **over):
        with self.assertRaises(g.Blocked) as c:
            self.check(**over)
        self.assertIn("[%s]" % rule, c.exception.code)

    def test_good_project_passes(self):
        self.check()

    def test_small_or_wrong_aspect_image_is_blocked(self):
        for size in ([1280, 720], [1920, 1080], [3840, 2400]):
            it = [{"file": "images/A.jpg", "prompt": PROMPT, "size": size, "accept": ACC}]
            self.blocked("Q1", **{"queue_items.json": it})

    def test_missing_acceptance_terms_are_blocked(self):
        for drop in ("must_show", "must_not", "review", "max_attempts", "min_sharpness"):
            acc = {k: v for k, v in ACC.items() if k != drop}
            it = [{"file": "images/A.jpg", "prompt": PROMPT, "size": [3840, 2160], "accept": acc}]
            self.blocked("Q1", **{"queue_items.json": it})

    def test_unlinted_prompt_is_blocked(self):
        it = [{"file": "images/A.jpg", "prompt": "a man with a cross, blood", "size": [3840, 2160], "accept": ACC}]
        self.blocked("Q1", **{"queue_items.json": it})

    def test_shot_without_image_or_orphan_image_is_blocked(self):
        self.blocked("Q2", **{"shots.json": [{"id": "S1", "file": "A"}, {"id": "S2", "file": "B"}]})
        self.blocked("Q2", **{"shots.json": [{"id": "S2", "file": "M01"}]})

    def test_map_drawn_by_generator_is_blocked(self):
        self.blocked("Q2", **{"routed_assets.json": {"M01": {"kind": "battle_map", "tool": "grok"}}})

    def test_thumb_count_text_badge_evidence_and_sameness(self):
        base = json.loads((project(self.tmp) / "thumbs.json").read_text(encoding="utf-8"))["thumbs"]
        self.blocked("Q3", **{"thumbs.json": {"thumbs": base[:2]}})
        for change in ({"text": ["كلمة كلمة كلمة كلمة كلمة"]}, {"text": ["مَنْ يُبَارِزُ"]}, {"text": ["الحلقة 3"]},
                       {"evidence": ["واحد"]}, {"source_asset": "images/Z.jpg"}, {"chatgpt_prompt": "make it nice"},
                       {"concept": CONCEPTS[0]}):
            th = copy.deepcopy(base)
            th[1].update(change)
            self.blocked("Q3", **{"thumbs.json": {"thumbs": th}})

    def test_thumb_like_a_past_one_is_blocked(self):
        self.reg.write_text(json.dumps({"films": [{"title": "س", "thumbnails": [CONCEPTS[1]]}]}, ensure_ascii=False),
                            encoding="utf-8")
        self.blocked("Q3")

    def test_chapter_card_without_codex_order_is_blocked(self):
        """عمّورية 2026-12-20: عناوين الفصول لم يُطلب لها بطاقات فلم يُعرف إلا في المونتاج ⇒ أمر كوديكس دفعة واحدة."""
        over = dict(shots=None)
        over["shots.json"] = [{"id": "S1", "file": "A", "blocks": ["d_001"]}, {"id": "S2", "file": "M01"},
                              {"id": "S3", "file": "A", "blocks": ["d_002"]}]
        over["blocks.json"] = [{"id": "d_001", "text": "أول"}, {"id": "d_002", "text": "ثان"}]
        over["sections.json"] = [{"id": "d_001", "title": "البداية"}, {"id": "d_002", "title": "الفصل الثاني"}]
        del over["shots"]
        self.blocked("Q5", **over)
        import cards
        key = cards.shot_cards({"id": "S3", "blocks": ["d_002"]}, {"d_002": "ثان"}, "الفصل الثاني")[0]["key"]
        over["asset_items.json"] = [{"file": "cards/%s.png" % key}]
        self.check(**over)

    def test_titles_rules(self):
        good = ["عمرو بن عبد ود يعبر الخندق فيخرج إليه علي وحده", "فارس قريش يقتحم الخندق وينادي من يبارز",
                "مبارزة علي بن أبي طالب وعمرو بن ود في الخندق"]
        for bad in ("قصة عمرو بن ود", "عمرو بن ود: الفارس", "مبارزة لم تقع في الخندق أبدا", "ا" * 51, good[0]):
            self.blocked("Q4", **{"titles.json": {"pairs": [{"title": t} for t in good[:2] + [bad]]}})
        self.blocked("Q4", **{"titles.json": {"pairs": [{"title": t} for t in good[:2]]}})


if __name__ == "__main__":
    unittest.main()
