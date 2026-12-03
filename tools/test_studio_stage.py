# -*- coding: utf-8 -*-
"""مرحلة الاستوديو (أمر المالك 2026-12-03): لا خطوة بلا رفع خاص ثم طلب صريح من المالك."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio_stage  # noqa: E402

UP = {"film": {"id": "ox5Azpj_ERw", "at": "2026-12-03T10:30+01:00"}}
REQ = {"text": "اضبط البطاقات وشاشة النهاية", "at": "2026-12-03T11:00+01:00"}


def act(**kw):
    a = {"step": "cards", "video": "film", "status": "done", "owner_request": REQ,
         "done_at": "2026-12-03T11:30+01:00", "evidence": "ظهرت البطاقات في محرر الاستوديو"}
    a.update(kw)
    return {"uploaded_private": UP, "actions": [a]}


class StudioStage(unittest.TestCase):
    def test_requested_after_private_upload_passes(self):
        self.assertEqual(studio_stage.check(act()), [])

    def test_not_requested_is_not_executed_and_passes(self):
        self.assertEqual(studio_stage.check(act(status="not_requested", owner_request={})), [])

    def test_done_without_owner_request_fails(self):
        self.assertTrue(studio_stage.check(act(owner_request={})))

    def test_request_before_private_upload_fails(self):
        self.assertTrue(studio_stage.check(act(owner_request={"text": "x", "at": "2026-12-03T09:00+01:00"})))

    def test_not_uploaded_private_fails(self):
        d = act(); d["uploaded_private"] = {}
        self.assertTrue(studio_stage.check(d))

    def test_done_before_request_fails(self):
        self.assertTrue(studio_stage.check(act(done_at="2026-12-03T10:45+01:00")))

    def test_api_step_in_studio_fails(self):
        self.assertTrue(studio_stage.check(act(step="upload_private")))

    def test_studio_texts_pass_lexical_guard(self):
        self.assertTrue(studio_stage.check(act(step="title_thumb_test", texts=["فسقط «نبيّ» بسؤال"])))
        self.assertEqual(studio_stage.check(act(step="title_thumb_test", texts=["فسقط مدّعي النبوة بسؤال"])), [])

    def test_every_owner_named_step_is_listed(self):
        steps = {s["step"] for s in studio_stage.load_steps()["studio"]}
        for s in ("premiere", "title_thumb_test", "related_video", "pin_comment", "cards", "end_screen"):
            self.assertIn(s, steps)


if __name__ == "__main__":
    unittest.main()
