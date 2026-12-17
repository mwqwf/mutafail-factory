# -*- coding: utf-8 -*-
"""حارس البطاقات (قاعدة المالك 2026-12-17): لا مرجع لمحذوف في أي موضع،
شاشة نهاية اشتراك + الأفضل للمشاهد فقط، وتوزيع عادل بين الأنجح."""
import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cards_guard  # noqa: E402

DEAD = "xz6vw0XRBIY"  # حديقة الموت، حُذف 2026-12-17

CATALOG = {"films": [
    {"video_id": "hit1", "title": "ناجح أول", "description": "وصف نظيف", "views": "900000"},
    {"video_id": "hit2", "title": "ناجح ثان", "description": "وصف نظيف", "views": "700000"},
    {"video_id": "mid1", "title": "متوسط أول", "description": "وصف نظيف", "views": "50000"},
    {"video_id": "mid2", "title": "متوسط ثان", "description": "وصف نظيف", "views": "40000"},
    {"video_id": "weak1", "title": "ضعيف أول", "description": "وصف نظيف", "views": "900"},
    {"video_id": "weak2", "title": "ضعيف ثان", "description": "وصف نظيف", "views": "800"},
    {"video_id": "weak3", "title": "ضعيف ثالث", "description": "وصف نظيف", "views": "700"},
    {"video_id": DEAD, "title": "من هو الرجل الذي دخل حديقة الموت وحده؟",
     "description": "وصف المحذوف نفسه", "views": "607"},
]}
REGISTRY = {"films": [
    {"video_id": v, "published": True, "titles": [v]}
    for v in ("hit1", "hit2", "mid1", "mid2", "weak1", "weak2", "weak3", DEAD)
]}


def ledger(**overrides):
    base = {
        "inventory_status": "complete",
        "deleted_videos": [{"video_id": DEAD,
                            "title": "من هو الرجل الذي دخل حديقة الموت وحده؟",
                            "aliases": ["حديقة الموت"], "deleted_at": "2026-12-17"}],
        "cards": [
            {"source_video_id": "hit1", "target_video_id": "weak1", "at_s": 240,
             "status": "active", "round": "r1"},
            {"source_video_id": "hit2", "target_video_id": "weak2", "at_s": 300,
             "status": "active", "round": "r1"},
        ],
        "playlists": [{"playlist_id": "PLx", "items": ["hit1", "weak1"]}],
        "end_screens": [{"video_id": "hit1", "elements": [
            {"type": "subscribe"}, {"type": "best_for_viewer"}]}],
    }
    base.update(overrides)
    return base


def check(led=None, catalog=None, registry=None):
    return cards_guard.check(led if led is not None else ledger(),
                             registry if registry is not None else REGISTRY,
                             catalog if catalog is not None else CATALOG)


class CardsGuard(unittest.TestCase):
    def test_fair_distribution_and_correct_end_screen_pass(self):
        self.assertEqual(check(), [])

    def test_incomplete_inventory_fails_closed(self):
        errs = check(ledger(inventory_status="pending_studio"))
        self.assertTrue(any("غير مكتمل" in e for e in errs), errs)

    def test_card_target_deleted_rejected(self):
        led = ledger(cards=[{"source_video_id": "hit1", "target_video_id": DEAD,
                             "at_s": 1, "status": "active", "round": "r1"}])
        self.assertTrue(any("محذوف" in e for e in check(led)))

    def test_card_target_private_or_unknown_rejected(self):
        catalog = copy.deepcopy(CATALOG)
        catalog["films"].append({"video_id": "priv1", "title": "خاص",
                                 "description": "", "views": "1", "status": "private"})
        led = ledger(cards=[{"source_video_id": "hit1", "target_video_id": "priv1",
                             "at_s": 1, "status": "active", "round": "r1"}])
        self.assertTrue(check(led, catalog=catalog))
        led = ledger(cards=[{"source_video_id": "hit1", "target_video_id": "nope0000000",
                             "at_s": 1, "status": "active", "round": "r1"}])
        self.assertTrue(any("العامة" in e for e in check(led)))

    def test_removed_card_to_deleted_is_history_not_violation(self):
        led = ledger(cards=[{"source_video_id": "hit1", "target_video_id": DEAD,
                             "at_s": 1, "status": "removed", "round": "r0"}])
        self.assertEqual(check(led), [])

    def test_playlist_deleted_item_and_placeholder_rejected(self):
        led = ledger(playlists=[{"playlist_id": "PLx", "items": ["hit1", DEAD]}])
        self.assertTrue(any("قائمة" in e and "محذوف" in e for e in check(led)))
        led = ledger(playlists=[{"playlist_id": "PLx", "items": [
            {"video_id": DEAD, "title": "فيديو محذوف"}]}])
        self.assertTrue(any("placeholder" in e for e in check(led)))

    def test_end_screen_old_rule_rejected(self):
        # القاعدة القديمة المنسوخة: فيديوهان بلا اشتراك
        led = ledger(end_screens=[{"video_id": "hit1", "elements": [
            {"type": "best_for_viewer"}, {"type": "playlist", "playlist_id": "PLx"}]}])
        self.assertTrue(any("عنصران فقط" in e for e in check(led)))

    def test_end_screen_pointing_at_deleted_rejected(self):
        led = ledger(end_screens=[{"video_id": "hit1", "elements": [
            {"type": "subscribe"},
            {"type": "video", "video_id": DEAD}]}])
        errs = check(led)
        self.assertTrue(any("يشير إلى فيديو محذوف" in e for e in errs), errs)

    def test_description_referencing_deleted_rejected(self):
        for text in (f"شاهد أيضًا https://www.youtube.com/watch?v={DEAD}",
                     f"الحلقة السابقة {DEAD}",
                     "تابعنا في حديقة الموت ثم هنا",
                     "من هو الرجل الذي دخل حديقة الموت وحده؟"):
            catalog = copy.deepcopy(CATALOG)
            catalog["films"][0]["description"] = text
            self.assertTrue(any("وصف hit1" in e for e in check(catalog=catalog)), text)

    def test_unfair_target_twice_in_round_rejected(self):
        led = ledger(cards=[
            {"source_video_id": "hit1", "target_video_id": "weak1", "at_s": 1,
             "status": "active", "round": "r1"},
            {"source_video_id": "hit2", "target_video_id": "weak1", "at_s": 2,
             "status": "active", "round": "r1"},
        ])
        self.assertTrue(any("بطاقة واحدة لكل هدف" in e for e in check(led)))

    def test_unfair_source_over_two_rejected(self):
        led = ledger(cards=[
            {"source_video_id": "hit1", "target_video_id": t, "at_s": 1,
             "status": "active", "round": "r1"}
            for t in ("weak1", "weak2", "weak3")])
        self.assertTrue(any("بطاقتان" in e for e in check(led)))

    def test_weak_source_promoting_while_hit_idle_rejected(self):
        led = ledger(cards=[
            {"source_video_id": "weak3", "target_video_id": "weak1", "at_s": 1,
             "status": "active", "round": "r1"}])
        self.assertTrue(any("مصدر ضعيف" in e for e in check(led)))

    def test_same_target_in_different_rounds_is_fair(self):
        led = ledger(cards=[
            {"source_video_id": "hit1", "target_video_id": "weak1", "at_s": 1,
             "status": "active", "round": "r1"},
            {"source_video_id": "hit2", "target_video_id": "weak1", "at_s": 1,
             "status": "active", "round": "r2"},
        ])
        self.assertEqual(check(led), [])


if __name__ == "__main__":
    unittest.main()
