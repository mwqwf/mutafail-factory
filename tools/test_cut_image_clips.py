# -*- coding: utf-8 -*-
import json
import os
import subprocess as sp
import tempfile
import unittest

import cut_image_clips as c


class CutTest(unittest.TestCase):
    def test_contiguous_and_slow(self):
        parts, k = c.plan([3.0, 4.0], 10.0)
        self.assertEqual((parts, k), ([(0.0, 3.5), (3.0, 4.5)], 1.0))
        parts, k = c.plan([7.0, 6.0], 10.0)
        self.assertAlmostEqual(k, 1.35)
        self.assertLessEqual(sum(parts[-1]), 10.001)

    def test_cut_files_and_missing(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(d + "/clips_src")
            sp.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=320x180:r=24:d=6", d + "/clips_src/I01.mp4"], check=True)
            w = lambda n, o: json.dump(o, open(os.path.join(d, n), "w"))
            w("shots.json", [{"id": "S1", "blocks": ["a"]}, {"id": "S2", "blocks": ["b"]}])
            w("bt.json", {"a": [0, 2], "b": [2.3, 5]})
            w("grok_job.json", {"items": [{"clip": "clips_src/I01.mp4", "shots": ["S1", "S2"]}]})
            self.assertEqual(c.main(d, d + "/shots.json", d + "/bt.json"), 0)
            self.assertAlmostEqual(c.dur(d + "/clips/S1.mp4"), 2.8, delta=.1)
            self.assertAlmostEqual(c.dur(d + "/clips/S2.mp4"), 3.5, delta=.1)
            for r, code in (({"verdict": "pass", "start": .5}, 0), ({"verdict": "pass", "end": .5}, 1), ({"verdict": "reject"}, 1)):
                w("clip_review.json", {"clips": {"I01": r}})
                self.assertEqual(c.main(d, d + "/shots.json", d + "/bt.json"), code)
            w("grok_job.json", {"items": [{"clip": "clips_src/I02.mp4", "shots": ["S1"]}]})
            self.assertEqual(c.main(d, d + "/shots.json", d + "/bt.json"), 1)


if __name__ == "__main__":
    unittest.main()
