# -*- coding: utf-8 -*-
"""بوّابة فيديو الاعتراض ورفعه بلا شبكة: المدّة ≤ 300 ث، ورابط القناة في أوّل 30 ث، ولا قائمة ولا جدولة ولا عامّ،
والرفع خاصّ ثم «غير مدرج»، ولا رفع ثانٍ، و`set_privacy` يرفض جعل فيديو اعتراضٍ مسجَّلٍ عامّاً."""
import json, os, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import appeal_gate as ag  # noqa: E402
import set_privacy as sp  # noqa: E402

URL = "https://www.youtube.com/@Al-Mutafail"
META = {"kind": "appeal", "slug": "appeal-2026-12", "channel": "history", "channel_url": URL,
        "language": "ar", "film": {"title": "طلب إعادة النظر — قناة المتفائل", "description": "كيف نصنع أفلامنا"}}
SRT = "1\n00:00:02,000 --> 00:00:06,000\nقناة المتفائل youtube.com/@Al-Mutafail\n\n2\n00:00:40,000 --> 00:00:44,000\nنص\n"


def make(root, meta=META, srt=SRT):
    root = Path(root)
    (root / "publish.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    (root / "film.srt").write_text(srt, encoding="utf-8")
    (root / "script.md").write_text("نص الاعتراض", encoding="utf-8")
    (root / "film.mp4").write_bytes(b"x")
    return root


class Gate(unittest.TestCase):
    def run_gate(self, meta=META, srt=SRT, secs=180.0, extra=None):
        with tempfile.TemporaryDirectory() as d:
            root = make(d, meta, srt)
            if extra:
                extra(root)
            return ag.check(root, probe=lambda p: secs)

    def test_clean(self):
        self.assertEqual(self.run_gate(), [])

    def test_too_long(self):
        self.assertTrue(any("300" in e for e in self.run_gate(secs=300.5)))

    def test_exactly_five_minutes_passes(self):
        self.assertEqual(self.run_gate(secs=300.0), [])

    def test_url_after_30s(self):
        late = SRT.replace("00:00:02,000", "00:00:31,000")
        self.assertTrue(any("30" in e for e in self.run_gate(srt=late)))

    def test_url_missing(self):
        self.assertTrue(any("30" in e for e in self.run_gate(srt=SRT.replace("youtube.com/@Al-Mutafail", ""))))

    def test_handle_alone_counts(self):
        self.assertEqual(self.run_gate(srt=SRT.replace("youtube.com/@Al-Mutafail", "@Al-Mutafail")), [])

    def test_forbidden_keys(self):
        for key in ("publicNow", "publishAt", "playlistId", "series"):
            meta = dict(META, **{key: "x"})
            self.assertTrue(any(key in e for e in self.run_gate(meta=meta)), key)

    def test_not_appeal_kind(self):
        self.assertTrue(self.run_gate(meta=dict(META, kind="film")))

    def test_bad_channel_url(self):
        self.assertTrue(self.run_gate(meta=dict(META, channel_url="https://evil.example/@x")))

    def test_reels_folder_refused(self):
        self.assertTrue(self.run_gate(extra=lambda r: (r / "reels").mkdir()))

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as d:
            root = make(d)
            (root / "film.srt").unlink()
            self.assertTrue(ag.check(root, probe=lambda p: 10.0))

    def test_probe_failure_is_not_success(self):
        def boom(p):
            raise RuntimeError("ffprobe")
        with tempfile.TemporaryDirectory() as d:
            self.assertTrue(ag.check(make(d), probe=boom))


class Privacy(unittest.TestCase):
    def test_plan_refuses_public_for_appeal(self):
        body, why = sp.plan({"privacyStatus": "unlisted"}, {"privacy": "public", "appeal": True})
        self.assertIsNone(body)
        self.assertIn("لا يكون عامّاً", why)

    def test_plan_allows_unlisted_for_appeal(self):
        body, _ = sp.plan({"privacyStatus": "private", "selfDeclaredMadeForKids": False},
                          {"privacy": "unlisted", "appeal": True})
        self.assertEqual(body["privacyStatus"], "unlisted")

    def test_appeal_ids(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "appeal-x.json").write_text(json.dumps({"video_id": "abc"}), encoding="utf-8")
            self.assertEqual(sp.appeal_ids(d), {"abc"})


class FakeYT:
    """يوتيوب مزيّف: يسجّل الرفع والتحديثات، ويعيد الخصوصية بعد التحديث."""
    def __init__(self, channel, uploads=()):
        self.channel, self.uploads, self.inserted, self.updates = channel, list(uploads), [], []
        self.status = {"privacyStatus": "private", "selfDeclaredMadeForKids": False, "embeddable": True}

    def _r(self, value):
        return type("R", (), {"execute": lambda _: value})()

    def channels(self):
        me = self
        return type("C", (), {"list": lambda _, part, mine: me._r({"items": [{"id": me.channel, "contentDetails":
                              {"relatedPlaylists": {"uploads": "UU"}}}]})})()

    def playlistItems(self):
        me = self
        items = [{"snippet": {"title": t, "resourceId": {"videoId": v}}} for t, v in me.uploads]
        return type("P", (), {"list": lambda _, **k: me._r({"items": items})})()

    def videos(self):
        me = self

        class V:
            def list(self, part, id):
                return me._r({"items": [{"status": dict(me.status)}]})

            def update(self, part, body):
                me.updates.append(body)
                me.status.update(body["status"])
                return me._r(body)
        return V()


class Upload(unittest.TestCase):
    def go(self, svc, state_dir, uploaded="NEWID"):
        import appeal_upload as au
        with tempfile.TemporaryDirectory() as d:
            root = make(d)
            with mock.patch.object(au, "STATE", Path(state_dir)), \
                 mock.patch.object(au.appeal_gate, "duration", lambda p: 120.0), \
                 mock.patch.object(au.lexical_guard, "require_clean", lambda r: None), \
                 mock.patch.object(au, "yt", lambda: svc), \
                 mock.patch.object(au, "SLEEP", lambda s: None), \
                 mock.patch.object(au.quota, "spend", lambda *a, **k: 0), \
                 mock.patch.object(au.quota, "can", lambda k: (True, 0, 99)), \
                 mock.patch.object(au, "upload_private", lambda s, m, meta: svc.inserted.append(m) or uploaded):
                return au.main([str(root)])

    def test_uploads_private_then_unlisted(self):
        from production_review import CHANNELS
        svc = FakeYT(CHANNELS["history"])
        with tempfile.TemporaryDirectory() as st:
            self.assertEqual(self.go(svc, st), 0)
            self.assertEqual(len(svc.inserted), 1)
            self.assertEqual([u["status"]["privacyStatus"] for u in svc.updates], ["unlisted"])
            rec = json.loads(Path(st, "appeal-2026-12.json").read_text(encoding="utf-8"))
            self.assertEqual((rec["video_id"], rec["privacy"]), ("NEWID", "unlisted"))

    def test_wrong_channel_refused(self):
        svc = FakeYT("UCxxxxxxxxxxxxxxxxxxxxxx")
        with tempfile.TemporaryDirectory() as st, self.assertRaises(SystemExit):
            self.go(svc, st)
        self.assertEqual(svc.inserted, [])

    def test_no_second_upload_when_title_exists(self):
        from production_review import CHANNELS
        svc = FakeYT(CHANNELS["history"], uploads=[(META["film"]["title"], "OLDID")])
        with tempfile.TemporaryDirectory() as st:
            self.assertEqual(self.go(svc, st), 0)
            self.assertEqual(svc.inserted, [])
            rec = json.loads(Path(st, "appeal-2026-12.json").read_text(encoding="utf-8"))
            self.assertEqual(rec["video_id"], "OLDID")


if __name__ == "__main__":
    unittest.main()
