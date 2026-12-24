# -*- coding: utf-8 -*-
"""أمر المالك 2026-12-23: الرفع الخاص لا يمنعه حارس، والعلن والجدولة على حراسهما."""
import datetime as dt
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yt_policy_guard as y  # noqa: E402

NOW = dt.datetime.now(dt.timezone.utc).isoformat()
UPS = [{"id": "x", "title": "فيلم سابق", "description": "", "at": NOW}]


def body(privacy="private", at=None):
    st = {"privacyStatus": privacy, "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}
    if at:
        st["publishAt"] = at
    return {"snippet": {"title": "عنوان", "description": ""}, "status": st}


class PrivateUpload(unittest.TestCase):
    def run_it(self, b, env):
        with mock.patch.dict("os.environ", env, clear=True), mock.patch.object(y, "is_short", return_value=False), \
                mock.patch.object(y, "channel_uploads", return_value=UPS):
            y.before_upload(None, "c", "film.mp4", b, "موضوع")

    def test_private_is_never_blocked(self):
        self.run_it(body(), {"PRIVATE_ALL": "1"})

    def test_public_and_scheduled_stay_blocked(self):
        for b, env in ((body(), {}), (body("public"), {"PRIVATE_ALL": "1"}),
                       (body(at="2027-01-01T17:00:00Z"), {"PRIVATE_ALL": "1"}),
                       (body(), {"PRIVATE_ALL": "1", "PUBLISH_AT": "now"})):
            with self.assertRaises(y.Blocked):
                self.run_it(b, env)

    def test_privacy_is_read_back(self):
        fake = {n: mock.MagicMock() for n in ("google", "google.oauth2", "google.oauth2.credentials", "google.auth",
                "google.auth.transport", "google.auth.transport.requests", "googleapiclient",
                "googleapiclient.discovery", "googleapiclient.errors", "googleapiclient.http")}
        with mock.patch.dict(sys.modules, fake):
            sys.modules.pop("publish_youtube", None)
            import publish_youtube as p
        svc = mock.MagicMock()
        ok = {"privacyStatus": "private", "selfDeclaredMadeForKids": False}
        with mock.patch.dict("os.environ", {"PRIVATE_ALL": "1"}):
            for st, bad in ((ok, False), (dict(ok, privacyStatus="public"), True), (dict(ok, publishAt="2027"), True)):
                svc.videos().list().execute.return_value = {"items": [{"status": st}]}
                if bad:
                    with self.assertRaises(SystemExit):
                        p.verify(svc, "v")
                else:
                    p.verify(svc, "v")


if __name__ == "__main__":
    unittest.main()
