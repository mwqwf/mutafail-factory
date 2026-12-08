"""Approve/reject evidence on actual gate entry points; all media locally synthetic."""
from copy import deepcopy
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import editorial_quality as q
import preproduction_gate as pg
import production_review as pr
from test_editorial_selection import good_selection, good_reel
from test_editorial_story import good_story, add_cta
from PIL import Image


def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")


def asset(data, root, id_, path):
    data.setdefault("assets", {})[id_] = {"path": str(path.relative_to(root)), "sha256": q.digest(path)}


def fictional_film(root):
    data = good_selection()
    data.update(story=good_story(), duration_ms=420000)
    add_cta(data["story"], 376000)
    call = "اشترك وفعل الجرس"
    data["story"]["cta"][0].update(text=call, block_id="cta-now")
    dump(root / "publish.json", {"film": {"title": data["packaging"]["concepts"][0]["title"]}})
    blocks = [{"id": seg["id"], "text": call if seg["id"] == "cta-now" else seg["beat"]}
              for seg in data["story"]["segments"]]
    dump(root / "blocks.json", blocks)
    asset(data, root, "blocks", root / "blocks.json")
    for i, (id_, kind) in enumerate(q.editorial_selection.selection_evidence(data, reel=False)):
        if kind in {"thumbnail", "phone", "tv"}:
            from random import Random
            rng = Random(i)
            p = root / ("thumb-a.jpg" if id_ == "concept-a" else id_ + ".jpg")
            img = Image.new("RGB", (96, 56))
            img.putdata([(c,c,c) for c in (rng.randrange(256) for _ in range(96*56))])
            img.save(p)
        else:
            p = root / (id_ + ".json")
            dump(p, {"evidence": id_, "note": "Synthetic fixture, not a real Studio reading"})
        asset(data, root, id_, p)
    checks = data["source_checks"] = {}
    for t in q._required_times(data, False):
        seg = next(s for s in data["story"]["segments"] if s["start_ms"] <= t < s["end_ms"])
        excerpt = next(b["text"] for b in blocks if b["id"] == seg["id"])
        checks[str(t)] = dict(asset="blocks", source_id=seg["id"], scene_id=seg["id"], excerpt=excerpt)
    dump(root / q.PLAN, {"schema":1,"film":data,"reels":{}})
    return data


class EditorialIntegration(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.root = Path(self.folder.name)

    def test_real_film_pre_and_cta_mapping(self):
        film = fictional_film(self.root)
        self.assertIn("blocks.json", q.require_pre(self.root))
        film["story"]["cta"] = []
        next(s for s in film["story"]["segments"] if s["role"] == "cta")["role"] = "resolution"
        dump(self.root / q.PLAN, {"schema":1, "film":film,"reels":{}})
        with self.assertRaisesRegex(ValueError, "سقط نداء"):
            q.require_pre(self.root)

    def test_fake_source_and_changed_source_rejected(self):
        data = fictional_film(self.root)
        data["source_checks"]["55000"]["source_id"] = "scene-12"
        dump(self.root / q.PLAN, {"schema":1, "film":data,"reels":{}})
        with self.assertRaisesRegex(ValueError, "المقتطف"):
            q.require_pre(self.root)
        fictional_film(self.root)
        (self.root / "demand-a.json").write_text("changed", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "بصمة"):
            q.require_pre(self.root)

    def test_real_receipt_cannot_claim_skipped_editorial_review(self):
        self.assertFalse(pg._editorial(self.root)[0])
        receipt = dict(pg.fingerprint(self.root), passed=True, checks={"editorial_quality": True}, editorial_inputs={})
        dump(self.root / pg.RECEIPT, receipt)
        with self.assertRaises((OSError, ValueError)):
            pg.require(self.root)

    def test_film_export_cross_checks_full_climax_and_actual_cta_timeline(self):
        p = self.root
        data = fictional_film(p)
        media = p / "film.mp4"
        subprocess.run(["ffmpeg","-nostdin","-v","error","-f","lavfi","-i","testsrc2=size=96x54:rate=2",
                        "-f","lavfi","-i","sine=frequency=440:sample_rate=8000",
                        "-t","420","-c:v","mpeg4","-c:a","aac",str(media)],check=True,timeout=30)
        data["end_screen"]["evidence"] = "t:390000"
        cta = data["story"]["cta"][0]
        def timeline(start):
            dump(p / "av_timeline.json", {"blocks":[{"id":"cta-now","start":start,
                "end":377.5,"words":[{"w":s} for s in cta["text"].split()]}]})
        timeline(376)
        samples = {}
        for t in q._sample_times(data, False, 420000):
            samples[str(t)] = dict(q._sample(media, t), visual_observation="صورة مرجع التحقق المحلي",
                                   audio_observation="نغمة المرجع الصوتي التجريبي")
        report = {"editorial_review":dict(schema=1, plan_sha256=q.digest(p / q.PLAN),
                    media_sha256=q.digest(media),review=data,samples=samples)}
        q.require_export(p, media, report, kind="film")
        timeline(344)
        with self.assertRaisesRegex(ValueError, "توقيت نداء"):
            q.require_export(p, media, report, kind="film")

    def test_public_existing_export_path_keeps_legacy_checks_and_requires_new_gate(self):
        calls = []
        p = self.root
        media = p / "film.mp4"
        media.write_bytes(b"synthetic")
        dump(p / "publish.json", {})
        report = dict(format="film", sha256=pr.digest(media), motion=[],
                      **{f: "قديم" for f in ("branding_review","sfx_review","mix_review","face_review",
                                              "climax_review","opening_review","thumbnail_review")})
        probe = {"streams":[{"nb_read_frames":"5","duration":"425","width":3840,"height":2160}],
                 "format":{"duration":"425"}}
        def editorial(*args, **kw):
            calls.append("new")
            raise ValueError("new review is missing")
        with (mock.patch.object(pr, "preflight", return_value={"channel":"history","channel_id":"id","sha256":{}}),
              mock.patch.object(pr.subprocess, "check_output", return_value=json.dumps(probe).encode()),
              mock.patch.object(pr, "check_motion", side_effect=lambda *a: calls.append("motion")),
              mock.patch("thumbnail_guard.check_project"), mock.patch("title_thumb_match_guard.check_project"),
              mock.patch.object(pr.visual_guard,"check",return_value=[]),
              mock.patch.object(pr.av_sync_guard,"check",return_value=[]),
              mock.patch.object(pr.media4k_guard,"require",side_effect=lambda *a: calls.append("4K")),
              mock.patch.object(pr.editorial_quality,"require_export",side_effect=editorial)):
            report["tv_review"] = {"thumbnail":"موجودة", "scene":"موجود"}
            with self.assertRaisesRegex(ValueError, "new review"):
                pr.check_export(p, media, report, "id", actual_title="title")
        self.assertEqual(calls, ["motion","4K","new"])

    def test_reel_real_frame_and_audio_hash_gate(self):
        p = self.root
        (p / "reels").mkdir()
        clip = p / "reels" / "reel.mp4"
        script = clip.parent / "blocks.json"
        dump(script, [{"id":"r1","text":"تبدأ الحركة مباشرة عند بداية اللقطة"}])
        dump(p / "publish.json", {"reels_only":True,"reels":[{"file":clip.name,"title":"عودة الشاهد"}]})
        subprocess.run(["ffmpeg","-nostdin","-v","error","-f","lavfi","-i","testsrc2=size=160x284:rate=10",
                        "-f","lavfi","-i","sine=frequency=440:sample_rate=8000",
                        "-t","3","-c:v","mpeg4","-c:a","aac",str(clip)],check=True,timeout=20)
        data = good_reel()
        data["duration_ms"] = q.probe_duration_ms(clip)
        data["reel"].update(climax_ms=2000)
        for id_ in ("reel-open", "reel-close"):
            asset(data, p, id_, script)
        data["source_checks"] = {str(t): {"asset":"reel-open","source_id":"r1",
            "excerpt":"تبدأ الحركة مباشرة عند بداية اللقطة"} for t in q._required_times(data, True)}
        dump(p / q.PLAN, {"schema":1,"reels":{"reel":data}})
        self.assertIn("reels/blocks.json", q.require_pre(p))
        review = deepcopy(data)
        review["reel"].update(opening_evidence="t:1000", closing_evidence="t:2500")
        # Use CLI to obtain hash samples, then simulate an inspector recording actual descriptions.
        exported = p / "reel-export.json"
        dump(exported, review)
        req = json.loads(subprocess.check_output([sys.executable, str(Path(q.__file__)), "capture", str(p),
            str(clip),"--review",str(exported),"--reel-id","reel"],timeout=30))
        for sample in req["samples"].values():
            sample.update(visual_observation="ألوان لوحة الحركة التجريبية",audio_observation="نغمة اختبار مستمرة")
        report = {"editorial_review":req}
        q.require_export(p, clip, report, kind="reel", reel_id="reel", actual_title="عودة الشاهد")
        with self.assertRaisesRegex(ValueError, "عنوان"):
            q.require_export(p, clip, report, kind="reel", reel_id="reel", actual_title="عنوان آخر")
        req["samples"]["1000"]["audio_sha256"] = "0"*64
        with self.assertRaisesRegex(ValueError, "عينة"):
            q.require_export(p, clip, report, kind="reel", reel_id="reel")


if __name__ == "__main__":
    unittest.main()
