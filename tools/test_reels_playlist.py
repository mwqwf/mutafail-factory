# -*- coding: utf-8 -*-
"""قائمة ريلز المجموعة المستقلة: تُنشأ خاصة مرة واحدة، ولا تصير السلسلة الجارية للأفلام."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

try:
    import publish_youtube as p
except ImportError:                 # عدّاد بلا مكتبة يوتيوب
    p = None


@unittest.skipIf(p is None, "مكتبة يوتيوب غير مثبتة")
class ReelsPlaylist(unittest.TestCase):
    def test_created_private_once(self):
        svc = mock.Mock()
        svc.playlists().list().execute.return_value = {"items": []}
        svc.playlists().insert.return_value.execute.return_value = {"id": "PLx"}
        meta = {"reels_only": True, "series": "س", "playlistNew": {"title": "ق", "privacy": "private"}}
        with tempfile.TemporaryDirectory() as d, mock.patch.object(p, "STATE", d):
            f = Path(d, "playlists.json")
            f.write_text(json.dumps({"السلسلة_الجارية": "فيلم"}), encoding="utf-8")
            self.assertEqual([p.resolve_playlist(meta, svc) for _ in range(2)], ["PLx", "PLx"])
            self.assertEqual(json.loads(f.read_text(encoding="utf-8"))["السلسلة_الجارية"], "فيلم")
        svc.playlists().insert.assert_called_once()
        self.assertEqual(svc.playlists().insert.call_args.kwargs["body"]["status"], {"privacyStatus": "private"})

    def test_409_is_read_back_not_fatal(self):
        class Dup(Exception):
            resp = mock.Mock(status=409)
        svc = mock.Mock()
        svc.playlistItems().insert.return_value.execute.side_effect = Dup
        with mock.patch.object(p, "HttpError", Dup), mock.patch.object(p.quota, "spend"), \
                mock.patch.object(p, "playlist_ids", side_effect=[[], ["v1"]]) as ids:
            p.add_to_playlist(svc, "PLx", "v1")
        self.assertEqual(ids.call_count, 2)


if __name__ == "__main__":
    unittest.main()
