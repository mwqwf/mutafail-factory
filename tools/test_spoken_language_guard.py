import unittest

import spoken_language_guard as sl


class SpokenLanguage(unittest.TestCase):
    def test_window_needs_confident_foreign_language(self):
        got = sl.foreign_windows([(0, "ar", 0.99), (2, "en", 0.95), (4, "en", 0.3), (6, "ar", 0.4), (8, "ja", 0.64), (10, "fr", 0.95)])
        self.assertEqual([w["at"] for w in got], [2, 10])

    def test_latin_words_in_transcript(self):
        got = sl.latin_segments([(0, "سقطت الصخرة"), (3.21, " Say quickly"), (5, "لا! ok")])
        self.assertEqual(got, [{"at": 3.2, "words": "Say quickly"}])

    def test_either_ear_is_enough(self):
        clean = {"windows": [], "latin": []}
        self.assertFalse(sl.found({"whisper": clean, "gemini": {"foreign": []}}))
        self.assertFalse(sl.found({"whisper": clean, "gemini": {"error": "HTTP 429"}}))
        self.assertTrue(sl.found({"whisper": clean, "gemini": {"foreign": [{"at": 4, "words": "warm"}]}}))
        self.assertTrue(sl.found({"whisper": {"windows": [], "latin": [{"at": 1, "words": "read"}]}, "gemini": {}}))

    def test_pass_is_bound_to_the_exact_file(self):
        rep = [{"files": {"a.mp4": {"sha256": "11", "ok": True}, "b.mp4": {"sha256": "22", "ok": False}}}]
        assets = {"a.mp4": "sha256:11", "b.mp4": "sha256:22", "c.mp4": "sha256:33", "texts.md": "sha256:44"}
        self.assertEqual(sl.unheard(assets, rep), ["b.mp4", "c.mp4"])


if __name__ == "__main__":
    unittest.main()
