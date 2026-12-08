# -*- coding: utf-8 -*-
"""مشغّل البوّابات الآلية الموحّد للقناتين، يكتب إيصالًا لكل بوّابة (tools/gate_receipts.py).

  python tools/channel_gates.py pre PROJECT                         # قبل أي توليد
  python tools/channel_gates.py export PROJECT --export F.mp4 --report F.review.json   # قبل الرفع

القناة تُقرأ من production_review.json، والفروق بين القناتين من ops/channels/parity.json وحده. لا فرع في الكود لقناة.
تستدعيه pre_generate.py تلقائيًا، فلا يمرّ مسار بلا إيصالات.
"""
import argparse
import contextlib
import io
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import gate_receipts  # noqa: E402

CONFIG = ROOT / "ops/channels/parity.json"


def config():
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def channel_of(project):
    review = json.loads((Path(project) / "production_review.json").read_text(encoding="utf-8"))
    cfg = config()
    channel = review.get("channel")
    if channel not in cfg["channels"] or review.get("channel_id") != cfg["channels"][channel]["id"]:
        raise ValueError("قناة الحلقة أو معرّفها غير مطابق لملف الإعداد")
    return channel, cfg


def quiet(func, *args, **kwargs):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        result = func(*args, **kwargs)
    return result, buf.getvalue()


def lines(text, marks=("✗", "⛔")):
    return [ln.strip() for ln in text.splitlines() if ln.strip().startswith(marks)]


def reel_dirs(project):
    return [f.parent for f in sorted(Path(project).glob("reels/*/blocks.json"))]


def run_pre(project):
    import production_review, text_gate, thrill_gate, cta_gate, meta_gate, source_in_film_gate, work_start
    project = Path(project).resolve()
    channel, cfg = channel_of(project)
    results = {}

    def record(name, errors):
        results[name] = list(errors)
        gate_receipts.write(project, name, channel, not errors, errors)

    errs = []
    try:
        work_start.check(project, channel)
    except (OSError, ValueError, KeyError) as e:
        errs.append(str(e))
    record("work_start", errs)
    errs = []
    try:
        production_review.preflight(project)
        thumbs = len(json.loads((project / "thumbs.json").read_text(encoding="utf-8")).get("thumbs", []))
        if thumbs < cfg["common"]["min_thumbs_film"]:
            errs.append(f"{thumbs} مصغّرات للفيلم (المطلوب {cfg['common']['min_thumbs_film']} A/B/C)")
    except (OSError, ValueError, KeyError, TypeError) as e:
        errs.append(str(e))
    record("production_review", errs)

    errs = []
    for proj in [project, *reel_dirs(project)]:
        rc, out = quiet(text_gate.check_proj, str(proj), require_tashkeel=True)
        if rc:
            errs += [f"{proj.name}: {e}" for e in lines(out)] or [f"{proj.name}: text_gate رفض"]
    record("text_gate", errs)

    thumbs_file = project / "thumbs.json"
    e, _ = thrill_gate.check(project, thumbs_file if thumbs_file.exists() else None)
    record("thrill_gate", e)
    e, _ = cta_gate.check_proj(str(project))
    record("cta_gate", e)
    e, _ = meta_gate.check_proj(str(project))
    record("meta_gate", e)

    out = Path("/tmp") / ("policy_text_%s.json" % project.name)
    rc = subprocess.run([sys.executable, str(HERE / "policy_gate.py"), "text", str(project), "--out", str(out)],
                        capture_output=True, text=True)
    record("policy_text", [] if rc.returncode == 0 else lines(rc.stdout) or ["policy_gate text رفض"])

    slug = (json.loads((project / "publish.json").read_text(encoding="utf-8")).get("slug") if (project / "publish.json").is_file() else None)
    waived = [x for x in cfg["common"].get("owner_exceptions", []) if x.get("rule") == "sources_in_film" and x.get("project") == slug and x.get("order")]
    record("sources_not_in_film", [] if waived else source_in_film_gate.check_in_film(project))
    record("sources_in_description", source_in_film_gate.check_description(project, cfg["common"]["grade_terms"]))
    return results


def run_export(project, media, report_path):
    import media_qa, source_in_film_gate
    project, media = Path(project).resolve(), Path(media).resolve()
    channel, cfg = channel_of(project)
    report = json.loads(Path(report_path).read_text(encoding="utf-8"))
    sha = gate_receipts.sha256(media)
    inputs = {media.name: sha, "report": gate_receipts.sha256(report_path)}
    results = {}

    def record(name, errors):
        results[name] = list(errors)
        gate_receipts.write(project, name, channel, not errors, errors, inputs=inputs, export_sha=sha)

    (qa_errors, _), _out = quiet(media_qa.check, str(media), report.get("format") == "reel")
    record("media_qa", qa_errors)
    record("on_screen_sources", source_in_film_gate.check_on_screen(report))
    probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                                "-of", "json", str(media)]))
    errs = []
    cap = cfg["channels"][channel]["max_film_seconds"]
    if report.get("format") == "film" and float(probe["format"]["duration"]) > cap:
        errs.append(f"مدة الفيلم {float(probe['format']['duration']):.1f} ث تتجاوز سقف القناة {cap} ث")
    record("duration_cap", errs)
    # إيصالات الحارسين الشرطيين تُكتب من المشغّل نفسه، لا بسكربت جانبي
    if (ROOT / "tools" / "visual_guard.py").is_file():
        import visual_guard
        record("visual_guard", visual_guard.check(project))
    if (ROOT / "tools" / "av_sync_guard.py").is_file():
        import av_sync_guard
        if report.get("format") == "reel":
            rid = str(report.get("reel_id") or "").strip()
            if not rid:
                record("av_sync_guard", ["تقرير الريل يحتاج reel_id لحارس التزامن"])
            else:
                record("av_sync_guard", av_sync_guard.check(
                    project, "av_timeline_%s.json" % rid, "av_sync_review_%s.json" % rid))
        else:
            record("av_sync_guard", av_sync_guard.check(project))
    return results, sha


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("stage", choices=("pre", "export"))
    ap.add_argument("project", type=Path)
    ap.add_argument("--export", type=Path)
    ap.add_argument("--report", type=Path)
    a = ap.parse_args(argv)
    try:
        if a.stage == "pre":
            results = run_pre(a.project)
        else:
            if not (a.export and a.report):
                ap.error("يلزم --export و--report")
            results, _ = run_export(a.project, a.export, a.report)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as e:
        print("⛔ توقّف المشغّل:", e)
        return 1
    bad = {k: v for k, v in results.items() if v}
    for name, errors in results.items():
        print(("✗ " if errors else "✓ ") + name)
        for e in errors[:6]:
            print("    ", e)
    print("⛔ بوّابات رفضت: " + "، ".join(bad) if bad else "✅ كل بوّابات المرحلة اجتازت وسُجّلت إيصالاتها")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
