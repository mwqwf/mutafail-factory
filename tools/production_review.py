"""أدلة إجازة النسخة قبل التوليد وفحص كل تصدير عند الرفع."""
import work_start
import lexical_guard
import visual_guard
import av_sync_guard
import media4k_guard
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from fractions import Fraction

SOURCES = ("script.md", "blocks.json", "publish.json", "choice.md", "meta.md",
           "production_plan.md", "thumbs.json", "studio_choice.md", "studio_script.md",
           "editor_review.md")
CHANNELS = {"history":"UCda-VgyvZwAH5_Pl1elVEnw","hikayat":"UC7owFa1Z0P8vv5tSzhRYfPw"}

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""):
            h.update(block)
    return h.hexdigest()

def preflight(root):
    review = read(root / "production_review.json")
    if review["decision"] != "approved" or review["channel"] not in CHANNELS:
        raise ValueError("إجازة التحرير أو هوية القناة ناقصة")
    if review["channel_id"] != CHANNELS[review["channel"]]:
        raise ValueError("معرّف القناة غير صالح")
    work_start.check(root, review["channel"])
    for name in (*SOURCES, "reels.json", "shotlist.json"):
        path = root / name
        if name not in SOURCES and not path.exists() and name not in review["sha256"]:
            continue
        if not path.read_bytes().strip() or digest(path) != review["sha256"].get(name):
            raise ValueError("مادة ناقصة أو تغيّرت بعد الإجازة: " + name)
    if len(read(root / "thumbs.json").get("thumbs", [])) < 2:
        raise ValueError("يلزم تصوران للمصغّرة قبل الإنتاج")
    # الحارس اللفظي الملزم (أمر المالك 2026-12-03): قبل التوليد وقبل كل تصدير ورفع، للقناتين.
    lexical_guard.require_clean(root)
    return review


FILM_SIZE = (3840, 2160)

def check_film_resolution(kind, width, height):
    """الأفلام الطويلة فقط: ffprobe يجب أن يقيس 3840×2160. الريلات العمودية مستثناة."""
    if kind == "film" and (int(width), int(height)) != FILM_SIZE:
        raise ValueError("فيلم طويل بلا قياس 3840×2160 (ffprobe)")

def check_export(root, media, report, destination):
    approval = preflight(root)
    if destination != approval["channel_id"] or report["sha256"] != digest(media):
        raise ValueError("وجهة الرفع أو بصمة التصدير تخالف النسخة المفحوصة")
    probe = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-count_frames", "-show_entries", "stream=nb_read_frames,duration,width,height:format=duration", "-of", "json", str(media)])
    metadata = json.loads(probe)
    stream = metadata["streams"][0]
    frames = int(stream["nb_read_frames"])
    duration = max(Fraction(stream["duration"]), Fraction(metadata["format"]["duration"]))
    if report["format"] not in {"film", "reel"} or frames <= 0:
        raise ValueError("نوع التصدير أو عدد إطاراته غير صالح")
    check_film_resolution(report["format"], stream["width"], stream["height"])
    if report["format"] == "film":
        if (approval["channel"] == "hikayat" and duration > 420) or (approval["channel"] == "history" and duration > 600):
            raise ValueError("تجاوز سقف مدة القناة")
        if approval["channel"] == "history":
            tv = report.get("tv_review")
            if not isinstance(tv, dict) or not all(isinstance(tv.get(key), str) and tv[key].strip() for key in ("thumbnail", "scene")):
                raise ValueError("يلزم فحص التلفاز للمصغّرة والمشاهد من التصدير")
    end = paid = 0
    for shot in report["motion"]:
        stop = shot["end_frame"]
        if type(stop) is not int or shot["start_frame"] != end or not end < stop <= frames:
            raise ValueError("فجوة أو تداخل في سجل الحركة")
        if shot["kind"] == "paid" and str(shot.get("generation_id") or "").strip():
            paid += stop - end
        elif shot["kind"] != "free":
            raise ValueError("نوع الحركة أو مرجع التوليد المدفوع غير صالح")
        end = stop
    if end != frames or paid * 4 < frames * 3:
        raise ValueError("تغطية الحركة أقل من 100% أو المدفوع أقل من 75%")
    for field in ("branding_review", "sfx_review", "mix_review", "face_review", "climax_review", "opening_review", "thumbnail_review"):
        if not isinstance(report.get(field), str) or not report[field].strip():
            raise ValueError("غياب دليل المعاينة: " + field)
    # أمر المالك 2026-12-03: حارس المصغّرة وحارس توافق العنوان للأفلام الطويلة
    import thumbnail_guard
    thumbnail_guard.check_project(root)
    if report["format"] == "film":
        import title_thumb_match_guard
        title_thumb_match_guard.check_project(root, kind="film")
    # أمر المالك 2026-12-02: الحارسان البصري والتزامن إلزاميان قبل التصدير والرفع (فيلمًا وريلًا)
    errs = visual_guard.check(root)
    if report["format"] == "reel":
        rid = str(report.get("reel_id") or "").strip()
        if not rid:
            raise ValueError("تقرير الريل يحتاج reel_id لحارس التزامن")
        errs += av_sync_guard.check(root, "av_timeline_%s.json" % rid, "av_sync_review_%s.json" % rid)
    else:
        errs += av_sync_guard.check(root)
    if errs:
        raise ValueError("الحارس البصري/التزامن رفض التصدير (%d): %s" % (len(errs), " | ".join(errs[:6])))
    # أمر المالك 2026-12-03: حراس 4K الشاملة (الفيديو والصوت والتزامن، والصور المصدرية، والتلفاز)
    media4k_guard.require(root, media, report["format"])

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--export", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--destination")
    args = parser.parse_args()
    try:
        if args.export or args.report or args.destination:
            if not all((args.export, args.report, args.destination)):
                parser.error("يلزم ملف التصدير وتقريره ومعرّف قناة الرفع")
            check_export(args.project, args.export, read(args.report), args.destination)
        else:
            preflight(args.project)
    except (OSError, ValueError, TypeError, KeyError, IndexError, subprocess.SubprocessError) as error:
        parser.exit(1, f"توقّف الفحص: {error}\n")

if __name__ == "__main__":
    main()
