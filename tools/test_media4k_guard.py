# -*- coding: utf-8 -*-
"""حراس 4K الشاملة (أمر المالك 2026-12-03): الترميز والصوت والتزامن، والصور المصدرية، والتلفاز."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import media4k_guard as m  # noqa: E402


def meta(**over):
    v = {"codec_type": "video", "codec_name": "h264", "profile": "High", "width": 3840, "height": 2160,
         "has_b_frames": 2, "pix_fmt": "yuv420p", "field_order": "progressive", "r_frame_rate": "25/1",
         "avg_frame_rate": "25/1", "start_time": "0", "duration": "530.12", "bit_rate": "40000000",
         "color_primaries": "bt709", "color_transfer": "bt709", "color_space": "bt709", "color_range": "tv"}
    a = {"codec_type": "audio", "codec_name": "aac", "profile": "LC", "channels": 2, "sample_rate": "48000",
         "bit_rate": "384000", "start_time": "0", "duration": "530.10"}
    v.update({k: val for k, val in over.items() if not k.startswith("a_")})
    a.update({k[2:]: val for k, val in over.items() if k.startswith("a_")})
    return {"streams": [v, a], "format": {"format_name": "mov,mp4,m4a,3gp,3g2,mj2", "duration": "530.12"}}


class Video(unittest.TestCase):
    def test_recommended_settings_pass(self):
        self.assertEqual(m.evaluate_video(meta(), "film", 13), [])

    def test_tulayha_upload_settings_fail(self):
        errs = m.evaluate_video(meta(bit_rate="17435596", a_channels=1, a_bit_rate="183367", a_sample_rate="96000",
                                     color_primaries=None, color_transfer=None, color_space=None, color_range=None),
                                "film", 250)
        self.assertTrue(any("GOP" in e for e in errs))
        self.assertTrue(any("Mbps" in e for e in errs))
        self.assertEqual(len(errs), 2)

    def test_each_violation(self):
        cases = {"width": 1920, "codec_name": "hevc", "profile": "Main", "pix_fmt": "yuv422p", "has_b_frames": 0,
                 "avg_frame_rate": "24000/1001", "color_primaries": "bt2020", "color_range": "pc",
                 "field_order": "tt", "a_codec_name": "mp3", "a_bit_rate": "128000", "a_sample_rate": "44100",
                 "a_duration": "529.5", "a_start_time": "0.2"}
        for k, val in cases.items():
            self.assertTrue(m.evaluate_video(meta(**{k: val}), "film", 13), k)
        self.assertTrue(m.evaluate_video(meta(), "film", 13, bars=True))

    def test_reel_exempt_from_4k_but_not_from_encoding(self):
        self.assertEqual(m.evaluate_video(meta(width=1080, height=1920, bit_rate="9000000", r_frame_rate="30/1",
                                               avg_frame_rate="30/1"), "reel", 15), [])
        self.assertTrue(m.evaluate_video(meta(width=1080, height=1920, bit_rate="4000000"), "reel", 13))

    def test_high_frame_rate_needs_higher_bitrate(self):
        self.assertTrue(m.evaluate_video(meta(r_frame_rate="50/1", avg_frame_rate="50/1"), "film", 25))

    def test_every_value_has_known_source(self):
        r = m.rules()
        for group in ("video", "audio", "sync", "tv", "images"):
            for key, item in r[group].items():
                self.assertIn(item["source"], r["sources"], f"{group}.{key}")


class Tv(unittest.TestCase):
    def test_layout(self):
        ok = {"elements": [{"id": "t1", "kind": "text", "box": [600, 700, 1800, 200], "text_height_px": 120}],
              "end_screen": {"start": 510.12, "end": 530.12}}
        self.assertEqual(m.evaluate_layout(ok, 530.12), [])
        corner = {"elements": [{"id": "logo", "kind": "logo", "box": [3600, 1950, 200, 180]}]}
        self.assertTrue(m.evaluate_layout(corner, 530.12))
        small = {"elements": [{"id": "t2", "kind": "text", "box": [600, 700, 1800, 200], "text_height_px": 40}]}
        self.assertTrue(m.evaluate_layout(small, 530.12))
        long_end = {"elements": [], "end_screen": {"start": 500.12, "end": 530.12}}
        self.assertTrue(m.evaluate_layout(long_end, 530.12))
        self.assertTrue(m.evaluate_layout({}, 530.12))

    def test_luma_and_loudness(self):
        self.assertEqual(m.evaluate_luma([(0.42, 0.25)] * 10), [])
        self.assertTrue(m.evaluate_luma([(0.12, 0.10)] * 10))
        self.assertEqual(m.evaluate_audio_level(-14.4, 5.0), [])
        self.assertTrue(m.evaluate_audio_level(-24.0, 5.0))
        self.assertTrue(m.evaluate_audio_level(-14.0, 18.0))

    def test_safe_zone_asset_matches_rules(self):
        import hashlib
        r = m.rules()
        p = m.ROOT / r["tv"]["safe_zone_mask"]["value"]
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), r["tv"]["safe_zone_mask"]["sha256"])


class Images(unittest.TestCase):
    def test_low_res_and_blurry_images_fail(self):
        from PIL import Image, ImageFilter
        import numpy as np
        d = Path(tempfile.mkdtemp())
        (d / "images").mkdir()
        Image.new("RGB", (1280, 720), "gray").save(d / "images" / "small.jpg")
        noise = (np.random.RandomState(0).rand(1080, 1920, 3) * 255).astype("uint8")
        Image.fromarray(noise).save(d / "images" / "sharp.png")
        Image.fromarray(noise).filter(ImageFilter.GaussianBlur(8)).save(d / "images" / "blur.png")
        errs = m.evaluate_images(d)
        self.assertTrue(any("small.jpg" in e for e in errs))
        self.assertTrue(any("blur.png" in e for e in errs))
        self.assertFalse(any("sharp.png" in e for e in errs))


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg غير متاح")
class RealEncode(unittest.TestCase):
    def test_preset_output_passes_video_checks(self):
        d = Path(tempfile.mkdtemp())
        out = d / "t.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                        "testsrc2=s=3840x2160:r=25:d=1,noise=alls=40:allf=t,format=yuv420p", "-f", "lavfi", "-i",
                        "anoisesrc=r=48000:d=1:a=0.3,aformat=channel_layouts=stereo", "-shortest",
                        *m.preset(25).split(), "-preset", "veryfast", str(out)], check=True)
        meta = m.probe(out)
        self.assertEqual(m.evaluate_video(meta, "film", m.max_keyframe_gap(out), m.has_bars(out, 3840, 2160)), [])


if __name__ == "__main__":
    unittest.main()
