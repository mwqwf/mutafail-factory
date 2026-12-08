"""Demand and editorial receipts, additively enforced by production and export gates."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from fractions import Fraction
from pathlib import Path
import subprocess

import cta_gate
import editorial_selection
import editorial_story

PLAN = "editorial_review.json"
OPENING = (5000, 10000, 15000, 30000, 45000, 55000, 60000)
MAX_SAMPLES = 256
MAX_ASSET = 64 * 1024 * 1024
FILM_SOURCE_NAMES = {"script.md", "script_lines.txt", "blocks.json", "shotlist.json",
                     "production_plan.md", "studio_script.md", "reels.json"}
# Reporting targets are intentionally not used in the approval code.
TARGETS_AFTER_PUBLICATION = {
    "film": {"retention_near_55s_pct": 59, "average_viewed_pct": 45, "organic_ctr_pct": 8,
             "record_source_and_impressions": True, "measure_end_screen_transition": True},
    "reel": {"stayed_to_watch_pct": 70, "average_viewed_pct": 90},
}


def _fail(reason):
    raise ValueError("المراجعة التحريرية: " + reason)


def _load(path):
    def pairs(items):
        value = dict(items)
        if len(value) != len(items):
            _fail("مفتاح مكرر في " + path.name)
        return value
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _meaning(s):
    return isinstance(s, str) and len(set(s.strip().casefold()) - set(" \t\n؟?،.:-_")) >= 6


def _configured(root):
    pub = _load(root / "publish.json")
    rows = pub.get("reels") or []
    if type(rows) is not list or any(not isinstance(r, dict) for r in rows):
        _fail("قائمة الريلز غير صالحة")
    ref = {}
    for row in rows:
        name = row.get("file")
        if not isinstance(name, str) or Path(name).name != name or Path(name).suffix != ".mp4":
            _fail("اسم ملف ريل غير صالح في publish.json")
        slug = Path(name).stem
        if not slug or slug in ref:
            _fail("اسم ريل فارغ أو مكرر")
        ref[slug] = row
    return pub, ref


def _bundle(root):
    pub, refs = _configured(root)
    data = _load(root / PLAN)
    if type(data) is not dict or type(data.get("schema")) is not int or data["schema"] != 1:
        _fail("يلزم " + PLAN + " بإصدار schema=1")
    reel_reviews = data.get("reels", {})
    if type(reel_reviews) is not dict or set(reel_reviews) != set(refs):
        _fail("إيصالات الريلز لا تطابق ملفات publish.json")
    if bool(pub.get("reels_only")):
        if not refs or data.get("film") is not None:
            _fail("مشروع الريلز المستقل لا يقبل معايير الفيلم")
    elif type(data.get("film")) is not dict:
        _fail("تخطيط الفيلم غائب")
    return pub, refs, data


def _assets(root, data):
    refs = data.get("assets")
    if type(refs) is not dict or not refs or len(refs) > 256:
        _fail("سجل أصول الأدلة غائب أو غير صالح")
    resolved, hashes = {}, {}
    for id_, entry in refs.items():
        if not isinstance(id_, str) or not id_.strip() or type(entry) is not dict or type(entry.get("path")) is not str:
            _fail("مرجع أصل غير صالح")
        rel = Path(entry["path"])
        path = (root / rel).resolve()
        if rel.is_absolute() or not path.is_relative_to(root) or path == (root / PLAN) or not path.is_file():
            _fail("أصل الدليل غائب أو خارج المشروع: " + id_)
        if not 0 < path.stat().st_size <= MAX_ASSET:
            _fail("حجم أصل الدليل غير صالح: " + id_)
        if path not in hashes:
            hashes[path] = digest(path)
        if hashes[path] != entry.get("sha256"):
            _fail("بصمة أصل الدليل غير مطابقة: " + id_)
        resolved[id_] = path
    return resolved, {str(p.relative_to(root)): h for p, h in hashes.items()}


def _film_checks(root, data, ms, *, export):
    errors = editorial_selection.check_selection(data, ms, reel=False, export=export)
    errors += editorial_story.check_story(data.get("story"), ms, export=export)
    if errors:
        _fail("؛ ".join(errors[:8]))
    story, end = data["story"], data["end_screen"]
    if not 420000 <= ms <= 540000 and not _meaning(story.get("duration_reason")):
        _fail("الخروج عن هدف ٧–٩ دقائق يحتاج تعليلًا سرديًا، دون تجاوز سقف القناة")
    scenes = {s["id"]: s for s in story["segments"]}
    _check_cta(root, story, export=export)
    part = scenes.get(end["scene_id"], {})
    if (end["climax_end_ms"] < next(s["end_ms"] for s in story["segments"] if s["role"] == "climax") or part.get("role") != "end_screen"
            or not part["start_ms"] <= end["start_ms"] < end["end_ms"] <= part["end_ms"]):
        _fail("شاشة النهاية ليست داخل مشهد النهاية المثبت بعد الذروة")
    selected = next(x for x in data["packaging"]["concepts"] if x["id"] == data["packaging"]["selected_id"])
    return selected["title"]


def _check_cta(root, story, *, export):
    base = root / "blocks.json"
    if not base.is_file():
        _fail("لا كتل سيناريو يمكن مطابقتها بنداء الاشتراك")
    expected = {b["id"]: cta_gate.plain(b["text"]) for b in cta_gate.film_blocks(_load(base))
                if cta_gate.SUB.search(cta_gate.plain(b.get("text") or ""))}
    claimed = {}
    for row in story["cta"]:
        block = row.get("block_id")
        if not isinstance(block, str) or block in claimed or cta_gate.plain(row["text"]) != expected.get(block):
            _fail("نداء الاشتراك غير مربوط بكتلة الخطاب الأصلية")
        claimed[block] = row
    if set(expected) != set(claimed):
        _fail("سقط نداء اشتراك من خريطة السيناريو")
    if export and claimed:
        timeline = _load(root / "av_timeline.json")["blocks"]
        actual = {b["id"]: b for b in timeline}
        for bid, row in claimed.items():
            item = actual.get(bid, {})
            if (not item.get("words") or "start" not in item or "end" not in item
                    or not cta_gate.SUB.search(cta_gate.plain(" ".join(w["w"] for w in item["words"])))
                    or abs(row["start_ms"] - round(1000 * item["start"])) > 100
                    or abs(row["end_ms"] - round(1000 * item["end"])) > 100):
                _fail("توقيت نداء الاشتراك لا يطابق مخطط الصوت المصدّر")


def _check_scope(root, data, *, reel, export=False, expected_title=None):
    if type(data) is not dict or type(data.get("duration_ms")) is not int or not 1000 < data["duration_ms"] <= 3_600_000:
        _fail("مدة المراجعة مفقودة أو غير صحيحة")
    ms = data["duration_ms"]
    paths, hashes = _assets(root, data)
    if reel:
        errors = editorial_selection.check_selection(data, ms, reel=True, export=export)
        if errors:
            _fail("؛ ".join(errors[:8]))
    else:
        title = _film_checks(root, data, ms, export=export)
        if title != expected_title:
            _fail("عنوان الرفع مختلف عن العنوان المفحوص")
        _images(data, paths)
    bindings = editorial_selection.selection_evidence(data, reel=reel)
    visual = [paths[id_] for id_, k in bindings if k in ("thumbnail", "phone", "tv") and id_ in paths]
    if len({digest(p) for p in visual}) != len(visual):
        _fail("ملفات التغليف والمعاينة المكررة لا تكفي")
    for id_, kind in bindings:
        if kind == "timestamp" and export:
            if type(id_) is not str or not id_.startswith("t:") or not id_[2:].isdigit():
                _fail("مرجع المعاينة يجب أن يكون t:<ms>")
        elif id_ not in paths:
            _fail("مرجع الدليل غير موجود: " + str(id_))
    if export:
        if reel:
            r = data["reel"]
            if r["opening_evidence"] != "t:" + str(r["onset_ms"]) or r["closing_evidence"] != "t:" + str(ms - 500):
                _fail("إيصال ريل لا يطابق مطلع الحدث وخاتمته")
        elif data["end_screen"]["evidence"] != "t:" + str(data["end_screen"]["start_ms"]):
            _fail("إيصال شاشة النهاية مختلف عن توقيتها")
    if not export:
        _check_source(root, data, paths, reel=reel)
    if not reel and export:
        uploaded = root / "thumb-a.jpg"
        if not uploaded.is_file() or digest(uploaded) != digest(paths[next(
                x["asset"] for x in data["packaging"]["concepts"] if x["id"] == data["packaging"]["selected_id"])]):
            _fail("المصغّرة التي يرفعها المصنع لا تطابق المفهوم المُجاز")
    return hashes


def _images(data, paths):
    from PIL import Image
    hashes = []
    concepts = data["packaging"]["concepts"]
    for row in concepts:
        for key in ("asset", "phone", "tv"):
            id_ = row["asset"] if key == "asset" else row[key]["asset"]
            if id_ not in paths:
                _fail("صورة معاينة المصغّرة غير موجودة: " + str(id_))
            with Image.open(paths[id_]) as img:
                if min(img.size) < 48 or img.width * img.height > 20_000_000:
                    _fail("قياس صورة دليل التغليف غير مناسب")
                img.verify()
            if key == "asset":
                with Image.open(paths[id_]) as img:
                    pixels = list(img.convert("L").resize((9, 8)).getdata())
                    hashes.append(tuple(pixels[y*9+x] > pixels[y*9+x+1]
                                        for y in range(8) for x in range(8)))
    if any(sum(p != q for p, q in zip(a, b)) < 8 for a, b in itertools.combinations(hashes, 2)):
        _fail("صور المفاهيم متشابهة بصريًا؛ تغييرات طفيفة لا تكفي")


def _required_times(data, reel):
    duration = data["duration_ms"]
    if reel:
        r = data["reel"]
        return {0, r["onset_ms"], r["climax_ms"], max(0, duration - 500)}
    story = data["story"]
    points = set(OPENING) | {story[k] for k in ("conflict_ms", "orientation_ms", "first_development_ms", "climax_ms")}
    for p in story["promises"]:
        points.update(p[k] for k in ("hint_ms", "start_ms", "partial_ms", "fulfill_ms"))
    points.update((a["start_ms"] + a["end_ms"]) // 2 for a in story["cta"])
    points.update(x["ms"] for x in story["curiosity"])
    points.update((a + min(a + 30000, duration)) // 2 for a in range(0, duration, 30000))
    points.add(data["end_screen"]["start_ms"])
    return points


def _check_source(root, data, paths, *, reel):
    checks = data.get("source_checks")
    if type(checks) is not dict or len(checks) > MAX_SAMPLES:
        _fail("إيصالات توقيت السيناريو ومخطط المشاهد مفقودة")
    required = _required_times(data, reel)
    if not {str(n) for n in required} <= set(checks):
        _fail("تنقص إثباتات التوقيت في السيناريو أو مخطط المشاهد")
    documents, used = {}, {}
    for key, att in checks.items():
        if not key.isascii() or not key.isdigit() or not 0 <= int(key) <= data["duration_ms"] or type(att) is not dict:
            _fail("توقيت أو إيصال نصي غير صالح")
        path = paths.get(att.get("asset"))
        if path is None or path.name not in FILM_SOURCE_NAMES or (reel and not path.is_relative_to(root / "reels") and path != root / "reels.json"):
            _fail("الإيصال النصي لا يشير إلى ملف السيناريو أو مخطط المشاهد")
        ref = att.get("source_id")
        excerpt = att.get("excerpt")
        if not isinstance(ref, str) or not ref.strip() or not _meaning(excerpt):
            _fail("معرّف الكتلة والمقتطف الحرفي مطلوبان عند " + key)
        timestamp = int(key)
        if not reel:
            story_scene = next((x for x in data["story"]["segments"] if x["start_ms"] <= timestamp < x["end_ms"]),
                               data["story"]["segments"][-1])
            if att.get("scene_id") != story_scene["id"]:
                _fail("مرجع الدليل لا يطابق مشهد التوقيت " + key)
            identity = (path, ref, excerpt)
            used.setdefault(identity, story_scene["id"])
            if used[identity] != story_scene["id"]:
                _fail("مقتطف كُرر لمشاهد مختلفة بلا دليل مستقل")
        if path not in documents:
            documents[path] = _load(path) if path.suffix == ".json" else path.read_text(encoding="utf-8")
        doc = documents[path]
        if isinstance(doc, dict):
            doc = next((doc[k] for k in ("blocks", "shots", "reels") if isinstance(doc.get(k), list)), [])
        if isinstance(doc, list):
            found = [row for row in doc if isinstance(row, dict)
                     and ref in (row.get("id"), row.get("file")) and excerpt in json.dumps(row, ensure_ascii=False)]
        else:
            found = [line for line in doc.splitlines() if ref in line and excerpt in line]
        if not found:
            _fail("المقتطف غير موجود حرفيًا في الكتلة المشار إليها عند " + key)


def require_pre(root):
    root = Path(root).resolve()
    pub, refs, data = _bundle(root)
    inputs = {PLAN: digest(root / PLAN)}
    if not pub.get("reels_only"):
        inputs.update(_check_scope(root, data["film"], reel=False,
                                   expected_title=pub.get("film", pub).get("title")))
    for slug in refs:
        inputs.update(_check_scope(root, data["reels"][slug], reel=True))
    return inputs


def probe_duration_ms(media):
    raw = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
        "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(media)], timeout=60).strip()
    return round(1000 * Fraction(raw.decode("ascii")))


def _sample(media, timestamp):
    base = ["ffmpeg", "-nostdin", "-v", "error", "-threads", "1", "-ss", f"{timestamp/1000:.3f}",
            "-i", str(media)]
    video = subprocess.check_output(base + ["-map", "0:v:0", "-frames:v", "1", "-vf",
        "scale=96:54,format=rgb24", "-threads", "1", "-f", "rawvideo", "-"], timeout=45)
    audio = subprocess.check_output(base + ["-map", "0:a:0", "-t", "0.100", "-ac", "1",
        "-ar", "8000", "-f", "s16le", "-"], timeout=45)
    if len(video) != 96*54*3 or not audio:
        _fail("لا عينة صورة وصوت قابلة للتحقق عند " + str(timestamp))
    return {"frame_sha256": hashlib.sha256(video).hexdigest(), "audio_sha256": hashlib.sha256(audio).hexdigest()}


def _sample_times(review, reel, measured_ms):
    times = _required_times(review, reel)
    for id_, kind in editorial_selection.selection_evidence(review, reel=reel):
        if kind == "timestamp":
            if type(id_) is not str or not id_.startswith("t:") or not id_[2:].isdigit():
                _fail("صيغة توقيت الدليل غير صالحة")
            times.add(int(id_[2:]))
    if not times or len(times) > MAX_SAMPLES or min(times) < 0 or max(times) > measured_ms:
        _fail("توقيت خارج التصدير أو عدد أدلة مفرط")
    return sorted(times)


def require_export(root, media, report, *, kind, reel_id=None, actual_title=None, duration_ms=None):
    root = Path(root).resolve()
    media = Path(media)
    require_pre(root)
    pub, refs, plan = _bundle(root)
    if kind not in ("film", "reel"):
        _fail("نوع التصدير غير معتمد")
    reel = kind == "reel"
    if reel and (reel_id != media.stem or reel_id not in refs):
        _fail("تقرير الريل لا يطابق معرف الملف المقرر")
    if not reel and (pub.get("reels_only") or media.name != "film.mp4"):
        _fail("الفيلم ليس تصديرًا مجازًا لهذا المشروع")
    selected = plan["reels"][reel_id] if reel else plan["film"]
    target_title = refs[reel_id].get("title") if reel else pub.get("film", pub).get("title")
    if actual_title is not None and target_title != actual_title:
        _fail("تغيّر عنوان الرفع عن الخطة")
    receipt = report.get("editorial_review")
    if (type(receipt) is not dict or type(receipt.get("schema")) is not int or receipt["schema"] != 1
            or receipt.get("plan_sha256") != digest(root / PLAN) or receipt.get("media_sha256") != digest(media)):
        _fail("إيصال الفحص النهائي غائب أو لا يطابق الخطة والتصدير")
    review = receipt.get("review")
    measured_ms = probe_duration_ms(media) if duration_ms is None else duration_ms
    if type(review) is not dict or type(review.get("duration_ms")) is not int or abs(review["duration_ms"] - measured_ms) > 50:
        _fail("مدة التقرير لا تطابق الملف المقيس")
    def concept_identity(x):
        p = x.get("packaging", {})
        keys = ("id", "title", "focus", "composition", "dramatic_element", "conflict")
        return p.get("selected_id"), [tuple(row.get(k) for k in keys) for row in p.get("concepts", [])]
    if not reel and (review.get("demand") != selected.get("demand") or concept_identity(review) != concept_identity(selected)):
        _fail("دليل الطلب أو مفهوم التغليف تغيّر بعد الفحص القبلي")
    if not reel and review.get("story", {}).get("main_question") != selected["story"]["main_question"]:
        _fail("السؤال الرئيسي تغيّر بعد اعتماد السيناريو")
    if not reel and review.get("end_screen", {}).get("prior_film") != selected["end_screen"]["prior_film"]:
        _fail("الفيلم المرتبط تغيّر بعد اعتماد الخطة")
    # Every archive source used to pick the topic remains the same exact file;
    # only the timecoded inspection is refreshed for the export.
    if not reel and any(review.get("assets", {}).get(i) != selected.get("assets", {}).get(i)
                       for i,k in editorial_selection.selection_evidence(selected, reel=False) if k == "source"):
        _fail("تغيّرت ملفات أدلة الطلب")
    _check_scope(root, review, reel=reel, export=True, expected_title=target_title)
    required = _sample_times(review, reel, measured_ms)
    samples = receipt.get("samples")
    if type(samples) is not dict or set(samples) != {str(ms) for ms in required}:
        _fail("عدد معاينات الصورة والصوت أو توقيتها لا يطابق المطلوب")
    for ms in required:
        seen = samples[str(ms)]
        if type(seen) is not dict or not _meaning(seen.get("visual_observation")) or not _meaning(seen.get("audio_observation")):
            _fail("وصف المراجِع للصورة والصوت مطلوب عند " + str(ms))
        actual = _sample(media, min(ms, max(0, measured_ms - 150)))
        if any(seen.get(k) != v for k, v in actual.items()):
            _fail("عينة الصورة أو الصوت لا تطابق التصدير عند " + str(ms))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    before = subs.add_parser("pre")
    before.add_argument("project", type=Path)
    cap = subs.add_parser("capture")
    cap.add_argument("project", type=Path)
    cap.add_argument("media", type=Path)
    cap.add_argument("--reel-id")
    cap.add_argument("--review", required=True, type=Path, help="التقييم الفعلي بعد التصدير، لا معطيات السيناريو")
    args = parser.parse_args()
    try:
        require_pre(args.project)
        if args.command == "capture":
            review = _load(args.review)
            duration = probe_duration_ms(args.media)
            times = _sample_times(review, args.reel_id is not None, duration)
            samples = {str(t): _sample(args.media, min(t, max(0, duration - 150))) for t in times}
            print(json.dumps(dict(schema=1, plan_sha256=digest(args.project / PLAN),
                media_sha256=digest(args.media), review=review, samples=samples), ensure_ascii=False, indent=2))
        else:
            print("المراجعة التحريرية قبل الإنتاج: ناجحة")
    except (ValueError, OSError, KeyError, TypeError, AttributeError, StopIteration, subprocess.SubprocessError) as exc:
        parser.exit(1, f"توقّف الفحص: {exc}\n")


if __name__ == "__main__":
    main()
