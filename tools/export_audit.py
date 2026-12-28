# -*- coding: utf-8 -*-
"""بروفة الرفع: كل حراس النشر في شوط واحد يجمع أخطاءها كلها بلا رفع (أمر المالك 2026-12-22).

كان كل حارس في مسار الرفع يوقف عند أول مانع، فيُصلح واحد ويظهر التالي بعد شوط كامل. هنا تُستدعى دوال الحراس
نفسها (لا نسخ من قواعدها) ويُجمع كل ما ترفضه.

  python tools/export_audit.py before PROJECT          # قبل المونتاج: كل ما يُعرف بلا فيلم. يخرج 1 عند أي مانع
  python tools/export_audit.py facts PROJECT FILM OUT  # بعد المونتاج: البصمة وعدد الإطارات وسجل الحركة إلى export_facts.json
  python tools/export_audit.py reviewed PROJECT FACTS  # أصل أُعيد من نسخة معاينة: يربط نص المعاينة ببصمة الأصل
  python tools/export_audit.py pack PROJECT OUT        # حمولة النشر بكل ما تفتحه حراس الرفع، لا الفيلم ومصغّرته وحدهما
  python tools/export_audit.py clips PROJECT           # يحذف كل مقطع لا يطابق بصمته المقبولة بالعين، ويخرج 3 إن بقي ناقص
  python tools/export_audit.py after PROJECT [FILM]    # على الحمولة نفسها: كل حراس الرفع عدا ما يحتاج حساب القناة

ما لا يُقاس إلا على فيلم مكتمل يُسمّى في مخرجات before ولا يُعدّ ناجحًا.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

# ما تفتحه حراس الرفع داخل الحمولة: النصوص والمراجعات، والاستلام، والبطاقات والصور (fingerprint وvisual وmedia4k)
PAYLOAD_FILES = ("*.json", "*.md", "*.txt", "thumb*.jpg", "thumb*.png")
PAYLOAD_DIRS = ("work-start", "cards", "images", "map", "thumbs", "reels")
# حالة الشوط لا مادة النشر
PAYLOAD_SKIP = ("listen_results.json", "listen_report.json", "fal_ledger.json", "fal_pending.json", "fal_ledger_intro.json")
REVIEWS_AFTER = ("film.review.json", "av_sync_review.json")
FPS = 25


def rd(p: Path):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def sha(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def motion(proj: Path, spans: dict, total: int, fps: int = FPS) -> tuple[list, list]:
    """سجل الحركة الذي يطلبه production_review.check_motion، من تصنيف الحلقة motion_classes.json ومواضع اللقطات.
    spans: {id: (بداية، مدة)} بالثواني. يعيد (السجل، الأخطاء)."""
    rows = {s["id"]: s for s in rd(proj / "motion_classes.json")["shots"]}
    shots = [s for s in rd(proj / "shots.json") if s["id"] in spans]
    out, errs, at = [], [], 0
    for n, s in enumerate(shots):
        end = total if n == len(shots) - 1 else round(spans[shots[n + 1]["id"]][0] * fps)
        r = rows.get(s["id"])
        if not r:
            errs.append("%s بلا صنف في motion_classes.json" % s["id"])
            r = {}
        e = {"id": s["id"], "start_frame": at, "end_frame": end, "class": r.get("class")}
        if r.get("engine") == "grok":
            e.update(kind="paid", generation_id=r.get("generation_id"))
        else:
            e.update(kind="free", review=r.get("review"))
        out.append(e)
        at = end
    return out, errs


def _call(fn):
    """يحوّل أي رفض (استثناء أو خروج أو قائمة أخطاء) إلى قائمة نصوص."""
    try:
        r = fn()
    except SystemExit as e:
        return [str(e.code)] if e.code not in (0, None) else []
    except Exception as e:                       # خطأ غير متوقع في حارس مانعٌ أيضًا، لا نجاح
        return ["%s: %s" % (type(e).__name__, e)]
    return list(r) if isinstance(r, (list, tuple)) else []


def _tool(*args):
    r = subprocess.run([sys.executable, str(HERE / args[0]), *map(str, args[1:])], capture_output=True, text=True, cwd=ROOT)
    return [] if r.returncode == 0 else [((r.stdout + r.stderr).strip() or "فشل بلا بيان")[-600:]]


def _body(proj: Path):
    import yt_policy_guard as y
    film = rd(proj / "publish.json")["film"]
    errs = [] if 0 < len(film["title"]) <= 100 else ["العنوان فارغ أو فوق 100 حرف"]
    d = film["description"]
    if "{CHAPTERS}" in d:
        c = proj / "الفصول.txt"
        if not c.exists():
            return errs + ["الوصف يطلب الفصول وملف الفصول.txt غائب"]
        d = d.replace("{CHAPTERS}", c.read_text(encoding="utf-8").strip())
    if len(d) > 5000:
        errs.append("الوصف بعد الفصول %d حرفًا، ويوتيوب يقطعه عند 5000" % len(d))
    if len(d.encode("utf-8")) > 5000:
        print("ℹ️ الوصف %d بايتًا؛ حد يوتيوب المعلن 5000 بايت لا حرف" % len(d.encode("utf-8")))
        errs.append("الوصف %d بايتًا فوق حد يوتيوب 5000 بايت" % len(d.encode("utf-8")))
    bad = [c for c in "<>" if c in d or c in film["title"]]
    if bad:
        errs.append("علامتا الزاوية ممنوعتان في عنوان يوتيوب ووصفه")
    if sum(len(t) + 2 * (" " in t) + 1 for t in film.get("tags", [])) > 500:
        errs.append("الوسوم فوق 500 حرف")
    y.check_against_channel([], y.CHANNEL_IDS[y.project_channel(str(proj))], film["title"], d, rd(proj / "publish.json").get("topic", ""))
    return errs


def _playlist(proj: Path):
    known = rd(ROOT / "ops/state/playlists.json")["القوائم"].values()
    pl = rd(proj / "publish.json").get("playlistId")
    return [] if pl in known else ["قائمة التشغيل %s ليست في سجل القوائم" % pl]


def _cadence(proj: Path):
    import yt_policy_guard as y
    m = rd(proj / "publish.json")
    f = m.get("film") or {}
    at = m.get("publishAt") or m.get("publish_at") or f.get("publishAt") or f.get("publish_at")
    y.check_long_film_cadence(at, y.long_film_history(y.project_channel(str(proj))), slug=y.project_slug(proj))
    return []


def _thumb(proj: Path):
    import thumbnail_guard as t
    t.check_project(proj)
    import title_thumb_match_guard as m
    m.check_project(proj, kind="film")
    return []


def _uniq(proj: Path, stage: str):
    return _tool("asset_uniqueness_guard.py", proj, "--stage", stage, "--no-log")


def _policies_notice(y) -> list:
    """قبل المونتاج: تغيّر صفحة سياسات أو تعذّر جلبها يُنبَّه إليه ولا يوقفه، والرفع يمنعه (أمر المالك 2026-12-23)."""
    try:
        y.check_live_policies()
    except Exception as e:                               # noqa: BLE001
        print("::warning::السياسات الحية تحتاج مراجعة قبل الرفع:", e, flush=True)
    return []


def common(proj: Path, uploading: bool = True) -> list:
    """حراس النشر التي لا تحتاج الفيلم."""
    import production_review
    import visual_guard
    import yt_policy_guard as y
    p = str(proj)
    return [
        ("سجل الحراس", lambda: _tool("guard_registry.py", "check")),
        ("اللفظ الموهم", lambda: _tool("lexical_guard.py", proj)),
        ("إيصال ما قبل الإنتاج", lambda: _tool("preproduction_gate.py", "--require", proj)),
        ("سياسة النص", lambda: _tool("policy_gate.py", "text", proj)),
        ("استلام الحراس وإجازة الإنتاج", lambda: production_review.preflight(proj) and []),
        ("المصغّرات والعناوين", lambda: _thumb(proj)),
        ("المراجعة البصرية", lambda: visual_guard.check(proj)),
        ("الحقوق", lambda: y.check_rights(p)),
        ("الوتيرة", lambda: _cadence(proj)),
        ("تميّز الفيلم", lambda: y.check_film_distinct(p, False)),
        ("صيغ الصلاة والترضي", lambda: y.check_honorifics(p)),
        ("تنوّع العناوين", lambda: y.check_title_variety(p)),
        ("السياسات الحية", y.check_live_policies if uploading else lambda: _policies_notice(y)),
        ("قائمة التشغيل", lambda: _playlist(proj)),
        ("العنوان والوصف", lambda: _body(proj)),
    ]


def stale_clips(proj: Path) -> tuple[list, list]:
    """(مقاطع موجودة تخالف بصمتها المقبولة، لقطات حيّة بلا مقطع). حالة شوط سابق تحمل المقطع القديم باسمه نفسه، فيدخل الفيلم
    ما سحبته المعاينة (خيبر 2026-12-22: 17 مقطعًا مرفوضًا في khaybar-out)."""
    if not (proj / "motion_classes.json").is_file():
        return [], []
    rows = {r["id"]: r for r in rd(proj / "motion_classes.json")["shots"]}
    bad, miss = [], []
    for s in rd(proj / "shots.json"):
        if s.get("kind") != "live":
            continue
        c, want = proj / "clips" / (s["id"] + ".mp4"), rows.get(s["id"], {}).get("clip_sha256")
        if not c.is_file():
            miss.append(s["id"])
        elif sha(c) != want:
            bad.append(s["id"])
    return bad, miss


def clips(proj: Path) -> int:
    bad, miss = stale_clips(proj)
    # والمشتقات (Sxxx_reuse.mp4 من شوط سابق) تُبنى في المونتاج من المقطع المقبول، فقديمها يحمل المسحوب باسم آخر
    keep = {s["id"] + ".mp4" for s in rd(proj / "shots.json") if s.get("kind") == "live" and s["id"] not in bad}
    if (proj / "motion_classes.json").is_file():
        for f in (proj / "clips").glob("*"):
            if f.is_file() and f.name not in keep:
                f.unlink()
    if bad:
        print("↻ مقاطع قديمة حُذفت لأنها ليست المقبولة بالعين (%d): %s" % (len(bad), " ".join(bad)))
    if bad or miss:
        print("ناقص المقاطع: %d" % len(bad + miss))
    return 3 if bad or miss else 0


def missing_files(proj: Path) -> list:
    """كل ملف تطلبه اللقطات: صورتها، وطبقات خريطتها (الهرمزان 2026-12-23: غياب طبقة سهم أسقط المونتاج في لقطته العشرين)."""
    out = []
    for s in rd(proj / "shots.json"):
        stem = s["file"].rsplit(".", 1)[0]
        if not any((proj / "images" / (stem + e)).is_file() for e in (".jpg", ".png")):
            out.append("%s: الصورة %s غائبة" % (s["id"], s["file"]))
        out += ["%s: طبقة الخريطة %s غائبة" % (s["id"], x["file"]) for x in (s.get("map") or {}).get("layers", [])
                if x.get("file") and not (proj / x["file"]).is_file()]
    return out


def tv_light(proj: Path) -> list:
    """سطوع الفيلم وتباينه كما سيخرجان من المونتاج (تعريض كل صورة ثم نظرة فصلها)، بحدود حارس التلفاز نفسها.
    الهرمزان 2026-12-23: مقاطعه دون الحد، وكان ذلك لا يُعرف إلا على أصل 4K بعد ساعتي تصيير."""
    import cv2
    import look
    import media4k_guard
    import transitions
    shots, tl = rd(proj / "shots.json"), {}
    if (proj / "av_timeline.json").is_file():
        tl = {x["id"]: x["end"] - x["start"] for x in rd(proj / "av_timeline.json")["shots"]}
    paths = []
    for s in shots:
        c, stem = proj / "clips" / (s["id"] + ".mp4"), s["file"].rsplit(".", 1)[0]
        paths.append(c if s.get("kind") == "live" and c.is_file() else
                     next((q for e in (".jpg", ".png") if (q := proj / "images" / (stem + e)).is_file()), None))
    if None in paths:
        return []                                        # الغائب يسمّيه missing_files
    secs = transitions.sections_of(shots, rd(proj / "sections.json"))
    luts = look.exposures(paths, [s["file"] for s in shots])
    looks, out = {k: look.Look(k, (480, 270)) for k in set(secs)}, []
    for s, p, sec, lut in zip(shots, paths, secs, luts):
        fr = look.sample(p)
        if len(fr):
            g = cv2.cvtColor(look.Exposed(looks[sec], lut)(fr[len(fr) // 2]), cv2.COLOR_RGB2GRAY) / 255.0
            out += [(float(g.mean()), float(g.std()))] * max(1, round(tl.get(s["id"], 4)))
    return media4k_guard.evaluate_luma(out)


def report(steps) -> int:
    from concurrent.futures import ThreadPoolExecutor
    n = 0
    with ThreadPoolExecutor(3) as ex:                    # أكثر الوقت في أدوات مستقلة تعمل عمليات منفصلة
        results = [(name, ex.submit(_call, fn)) for name, fn in steps]
    for name, r in results:
        e = r.result()
        n += bool(e)
        print(("⛔ " if e else "✅ ") + name, flush=True)
        for x in e[:40]:
            print("    •", x, flush=True)
    print("— الموانع: %d من %d حارسًا" % (n, len(steps)))
    return 1 if n else 0


def before(proj: Path) -> int:
    import production_review as pr
    import yt_policy_guard as y

    def planned():
        tl = {s["id"]: (s["start"], s["end"] - s["start"]) for s in rd(proj / "av_timeline.json")["shots"]}
        end = max(a + d for a, d in tl.values())
        total = round(end * FPS)
        m, errs = motion(proj, tl, total)
        if not errs:
            pr.check_motion(total, m, False, rd(proj / "motion_classes.json").get("free_motion_trial"),
                            pr.body_free_order(rd(proj / "publish.json").get("slug")))
        if pr.preflight(proj)["channel"] == "history" and end > pr.history_cap_seconds():
            errs.append("مدة الفيلم المتوقعة تتجاوز سقف القناة")
        y.check_fingerprint(str(proj), end)
        return errs

    def accepted():
        bad, miss = stale_clips(proj)
        return ["%s: المقطع ليس المقبول بالعين" % i for i in bad] + ["%s: لقطة حيّة بلا مقطع" % i for i in miss]

    def draft():
        import draft_film
        bad = draft_film.check(proj)
        if os.environ.get("REHEARSAL") == "1":   # وسائط التجربة المؤقتة من صورة واحدة ترجع إلى أولها حتماً
            print("⚠ تجربة: رجوع المشاهد للإعلام فقط:", len(bad))
            return []
        return bad

    rc = report(common(proj, uploading=False) + [("ملفات اللقطات والخرائط حاضرة", lambda: missing_files(proj)), ("سطوع الفيلم وتباينه على التلفاز", lambda: tv_light(proj)),
                                ("المقاطع هي المقبولة بالعين", accepted), ("سجل الحركة والبصمة والمدة على زمن الصوت", planned),
                                ("تكرار الأوصاف والمشاهد", lambda: _uniq(proj, "prompts")),
                                ("تكرار الصور", lambda: _uniq(proj, "images")),
                                ("رجوع المشهد إلى أوله في مسودة الفيلم", draft)])
    print("ما لا يُقاس إلا على الفيلم المكتمل: ترميز 4K وصوته، والمشاهدة الآلية للسياسات والافتتاحية، وتكرار الإطارات، "
          "ومراجعة العين (%s)." % "، ".join(REVIEWS_AFTER))
    import upload_window
    print(upload_window.line(*upload_window.for_project(str(proj))))
    return rc


def facts(proj: Path, film: Path, out: Path) -> int:
    import media4k_guard
    p = media4k_guard.probe(film)
    n = int(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                                     "stream=nb_read_packets", "-of", "csv=p=0", str(film)], text=True).strip().strip(","))
    m, errs = motion(proj, {k: tuple(v) for k, v in rd(proj / "timeline.json").items()}, n)
    for e in errs:
        print("⛔", e)
    out.write_text(json.dumps({"sha256": sha(film), "format": "film", "frames": n, "motion": m,
                               "free_motion_trial": rd(proj / "motion_classes.json").get("free_motion_trial"),
                               "probe": p}, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print("✅ حقائق التصدير: %d إطارًا" % n)
    return 1 if errs else 0


def reviewed(proj: Path, facts_file: Path) -> int:
    """يكتب film.review.json لأصل 4K المعاد من نسخة المراجعة: نص المعاينة من film_review_notes.json، والبصمة والحركة من القياس.
    ولا يُقبل إلا إذا كان المصدر والإصلاح هما اللذين عوينا بالبصمة."""
    n, m, f = rd(proj / "film_review_notes.json"), rd(proj / "master_source.json"), rd(facts_file)
    if (n["source_sha256"], n["patch_sha256"]) != (m["source_sha256"], m["patch_sha256"]):
        print("⛔ المعاينة المكتوبة لنسخة غير التي خرج منها الأصل")
        return 1
    r = {k: f[k] for k in ("sha256", "format", "motion", "free_motion_trial")}
    r.update({k: v for k, v in n.items() if not k.endswith("sha256")})
    (proj / "film.review.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print("✅ مراجعة الفيلم مربوطة ببصمة الأصل")
    return 0


def pack(proj: Path, out: Path) -> int:
    out.mkdir(parents=True, exist_ok=True)
    for pat in PAYLOAD_FILES:
        for f in proj.glob(pat):
            if f.name not in PAYLOAD_SKIP:
                shutil.copy2(f, out / f.name)
    for d in PAYLOAD_DIRS:
        if (proj / d).is_dir():
            shutil.copytree(proj / d, out / d, dirs_exist_ok=True)
    film = proj / "film.mp4"
    try:                                                  # رابط صلب: نسختان من أصل 4K تملآن قرص العدّاء
        os.link(film, out / "film.mp4")
    except OSError:
        shutil.copy2(film, out / "film.mp4")
    print("✅ الحمولة: %d ملفًا" % sum(1 for x in out.rglob("*") if x.is_file()))
    return 0


def after(proj: Path, film: Path) -> int:
    import production_review as pr
    import yt_policy_guard as y

    def export():
        r = rd(film.with_suffix(".review.json"))
        pr.check_export(proj, film, r, pr.preflight(proj)["channel_id"])
        return []

    import late_findings
    return report(common(proj) + [("ملاحظات المونتاج المتأخرة", lambda: late_findings.open_findings(proj)),
                                  ("تقرير التصدير وكل ما يتفرع عنه", export),
                                  ("البصمة على مدة الفيلم", lambda: y.check_fingerprint(str(proj), y.shape(str(film))[2]) or [])])


def main(argv=None) -> int:
    a = sys.argv[1:] if argv is None else argv
    if len(a) == 2 and a[0] == "before":
        return before(Path(a[1]).resolve())
    if len(a) == 2 and a[0] == "clips":
        return clips(Path(a[1]).resolve())
    if len(a) == 4 and a[0] == "facts":
        return facts(Path(a[1]).resolve(), Path(a[2]).resolve(), Path(a[3]).resolve())
    if len(a) == 3 and a[0] == "reviewed":
        return reviewed(Path(a[1]).resolve(), Path(a[2]).resolve())
    if len(a) == 3 and a[0] == "pack":
        return pack(Path(a[1]).resolve(), Path(a[2]).resolve())
    if len(a) in (2, 3) and a[0] == "after":
        p = Path(a[1]).resolve()
        return after(p, Path(a[2]).resolve() if len(a) == 3 else p / "film.mp4")
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
