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
           "production_plan.md", "thumbs.json",
           "editor_review.md")  # جولات مساعد يوتيوب أُلغيت نهائياً بأمر المالك 2026-12-19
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


# Owner approved free hybrid work for these two scripts only (2026-12-04).
# The script digests keep this narrow exception from following reused slugs.
HYBRID_SCOPE = {
    "short-arnat-cup-2026-12-04": ("cup-arnat", "epWqFbFtPy0",
        "e355030de10c9b5bde7fd40f8af31e29934d9e474ab80d1616ac5cad0219b9ea"),
    "short-khalid-hadir-2026-12-04": ("hadir-mercy", "7n_bLN8Bkmk",
        "5bbf8798a3f0710d058dfd7a5af79c38bf457e56ceec4294c3d95cad1c0c5fc2"),
}
# Narrator-only "the king" revision of the same account. The direct quote is unchanged.
HYBRID_SCRIPT_VARIANTS = {
    "short-arnat-cup-2026-12-04": frozenset({"32afd3a71515e5aa137719c4eafd215b9867a12430e287a6546199ab95f307c4"}),
}
HYBRID_EXCEPTION = "battles-private-hybrid-2026-12-04"

def hybrid_scope(meta, approval):
    scope = HYBRID_SCOPE.get(meta.get("slug"))
    if (scope and approval["channel"] == "history"
            and approval["channel_id"] == CHANNELS["history"]
            and approval["sha256"].get("script.md") in ({scope[2]} | HYBRID_SCRIPT_VARIANTS.get(meta["slug"], set()))):
        return scope
    return None

def hybrid_motion_allowed(meta, approval, report, media_name):
    scope = hybrid_scope(meta, approval)
    if report.get("motion_exception") != HYBRID_EXCEPTION or scope is None:
        return False
    rid, film, _ = scope
    reels = meta.get("reels") or []
    return (report.get("format") == "reel" and report.get("reel_id") == rid
            and media_name == rid + ".mp4" and len(reels) == 1
            and reels[0].get("file") == media_name
            and reels[0].get("privacy") == "private"
            and "https://youtu.be/" + film in reels[0].get("description", "")
            and not any(meta.get(k) or reels[0].get(k) for k in ("publicNow", "publishAt")))

# ⭐ قاعدة لكل لقطة (اختيار المالك 2026-12-21، بعد دراسة مدار): تحلّ محلّ أرضية «75٪ مدفوع» الثابتة.
# كل لقطة مجانية تحمل صنفها `class`، فتذهب إلى أرخص أداة تجتاز مراجعة العين:
#   camera_ambient (كاميرا وأجواء: دخان، لهب، غبار، رايات) وlight_life (أشخاص أو خيل بحركة خفيفة)
#     ⇐ مسموحة مجاناً (مدار) بشرط مراجعة عين مسمّاة `review`، وبعد تجربة مقارنة ناجحة مسجّلة في التقرير
#     `free_motion_trial` = {"status": "passed", "ref": ...}.
#   card وmap ⇐ مجانية دائماً (بطاقات النص والخرائط).
#   body (حركة أجسام حقيقية: عدو، اقتحام، زحف) ⇐ مدفوعة، ولا تُقبل مجانية إلا بأمر مالك مسجّل للفيلم باسمه
#     (ops/locks.json، المفتاح body_free_motion) ومراجعة عين لكل لقطة.
# سجلّ بلا أي `class` في لقطاته المجانية (الأفلام السابقة) يبقى على القاعدة القديمة 75٪.
FREE_CLASSES = ("camera_ambient", "light_life", "card", "map")
TRIAL_CLASSES = ("camera_ambient", "light_life")


def body_free_order(slug):
    """أمر المالك المسمّى لهذا الفيلم وحده بتحريك أجسام مجاني (ops/locks.json، المفتاح body_free_motion)، أو None."""
    from datetime import date
    locks = read(Path(__file__).resolve().parent.parent / "ops" / "locks.json")
    return next((e["owner_decision"] for e in locks.get("exceptions", []) if e.get("key") == "body_free_motion" and slug and e.get("slug") == slug
                 and str(e.get("owner_decision") or "").strip() and date.today().isoformat() <= e.get("expires", "")), None)


def check_motion(frames, motion, allow_hybrid=False, trial=None, body_order=None):
    end = paid = 0
    per_shot = any(s.get("kind") == "free" and s.get("class") for s in motion)
    for shot in motion:
        stop = shot["end_frame"]
        if type(stop) is not int or shot["start_frame"] != end or not end < stop <= frames:
            raise ValueError("فجوة أو تداخل في سجل الحركة")
        if shot["kind"] == "paid" and str(shot.get("generation_id") or "").strip():
            paid += stop - end
        elif shot["kind"] != "free":
            raise ValueError("نوع الحركة أو مرجع التوليد المدفوع غير صالح")
        elif per_shot and not allow_hybrid:
            c = shot.get("class")
            if c == "body":
                if not body_order:
                    raise ValueError("لقطة حركة أجسام حقيقية مجانية: تبقى لجروك المدفوع")
                if not str(shot.get("review") or "").strip():
                    raise ValueError("لقطة أجسام مجانية بأمر المالك بلا مراجعة عين مسمّاة")
                end = stop
                continue
            if c not in FREE_CLASSES:
                raise ValueError("لقطة مجانية بلا صنف صالح (%s)" % c)
            if c in TRIAL_CLASSES:
                if not str(shot.get("review") or "").strip():
                    raise ValueError("لقطة مجانية من صنف %s بلا مراجعة عين مسمّاة" % c)
                if not (isinstance(trial, dict) and trial.get("status") == "passed" and str(trial.get("ref") or "").strip()):
                    raise ValueError("لقطات مدار قبل نجاح تجربة المقارنة المسجّلة (free_motion_trial)")
        end = stop
    if end != frames:
        raise ValueError("تغطية الحركة أقل من 100%")
    if not allow_hybrid and not per_shot and paid * 4 < frames * 3:
        raise ValueError("تغطية الحركة أقل من 100% أو المدفوع أقل من 75%")

FILM_SIZE = (3840, 2160)

def check_film_resolution(kind, width, height):
    """الأفلام الطويلة فقط: ffprobe يجب أن يقيس 3840×2160. الريلات العمودية مستثناة."""
    if kind == "film" and (int(width), int(height)) != FILM_SIZE:
        raise ValueError("فيلم طويل بلا قياس 3840×2160 (ffprobe)")

def history_cap_seconds():
    import format_structures
    return int(max(f["duration_min_range"][1] for f in format_structures.FORMATS.values()) * 60)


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
        # أمر المالك 2026-12-20 («أصلح ذلك الحارس»): سقف 600 ث كان يمنع كل فيلم معارك فوق عشر دقائق ويناقض أمر
        # «ثماني دقائق فأكثر بلا حشو»؛ السقف الآن أعلى حدّ في نطاقات صيغ الأفلام نفسها (format_structures)
        if approval["channel"] == "history" and duration > history_cap_seconds():
            raise ValueError("تجاوز سقف مدة القناة")
        if approval["channel"] == "history":
            tv = report.get("tv_review")
            if not isinstance(tv, dict) or not all(isinstance(tv.get(key), str) and tv[key].strip() for key in ("thumbnail", "scene")):
                raise ValueError("يلزم فحص التلفاز للمصغّرة والمشاهد من التصدير")
    allowed = hybrid_motion_allowed(read(root / "publish.json"), approval, report, media.name)
    if report.get("motion_exception") and not allowed:
        raise ValueError("استثناء التحريك لا ينطبق على هذا الريل")
    check_motion(frames, report["motion"], allowed, report.get("free_motion_trial"), body_free_order(read(root / "publish.json").get("slug")))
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
    # أمر المالك 2026-12-16: لا صورة ولا وصف ولا صوت محيط مكرر في الفلم أو الريل النهائي قبل الرفع
    import asset_uniqueness_guard
    asset_uniqueness_guard.require_export(root, media, report)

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
