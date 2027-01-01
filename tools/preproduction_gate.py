# -*- coding: utf-8 -*-
"""بوابة ما قبل الإنتاج — أمر المالك 2026-12-03.

لا يبدأ إنتاج فيلم أو ريل في أي من القناتين (لا صوت ولا صور ولا تحريك ولا مونتاج) حتى يجتاز
السيناريو نفسه وتغليفه كل الحراس النصية التي تنطبق عليه، فلا يُعاد المونتاج لخطأ نصي.
تشغّل البوابة بأدوات هذه النسخة من المصنع:
  lexical_guard (الألفاظ والدلالات واتجاه الأفعال)، text_gate (الإملاء والتشكيل)، lint (التنقص والتمريض)،
  thrill_gate (التشويق)، cta_gate (نداء الاشتراك)، meta_gate (البيانات)، policy_gate text (السياسات)،
  title_thumb_match_guard (عنوان مستقل لكل مصغّرة)، reel_originality_guard (كل ريل قصة تامة غير مكرّرة)،
  film_distinct_guard (الفيلم مختلف جوهريًا عن كل أفلام القناتين: الصيغة والزاوية والبنية والمدة والعنوان والمصغّرة والوصف)،
  honorifics_spoken_script (متطلبات حارس نطق الصيغ نفسه على نص السيناريو: كل ذكر يستلزم صيغة يجب أن تكون
  صيغته مكتوبة بعده في النص قبل أي توليد، فلا يُكتشف نقصها عند المونتاج بعد توليد الصوت — أمر المالك 2026-12-18)،
  sources_not_in_film (لا مصدر في كلام الراوي)،
  sources_in_description (المصادر ودرجاتها في الوصف).
وتكتب `preproduction_receipt.json` ببصمة كل مدخل نصي وكل أداة. يرفض `work_start.check`
(ومنه pre_generate وproduction_review وبوابة النشر المختوم) وأدوات الرسم والمونتاج عبر envpaths
أيَّ حلقة بلا إيصال ناجح مطابق للنص الحالي ولأدوات النسخة الحالية.

الاستعمال: python tools/preproduction_gate.py PROJECT            # يشغّل الحراس ويكتب الإيصال
           python tools/preproduction_gate.py --require PROJECT  # يتحقق من الإيصال (بوابة النشر)
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
RECEIPT = "preproduction_receipt.json"
INPUTS = ("script.md", "script_lines.txt", "blocks.json", "publish.json", "thumbs.json", "titles.json",
          "reels.json", "lexical_review.json", "meta.md", "cards.json", "chapters.json", "sections.json", "film_plan.json",
          "fingerprint.json", "queue_items.json", "routed_assets.json", "shotlist.json", "shots.json", "style_bible.json",
          "claims.json", "sfx_cues.json", "late_guards.json")
TOOLS = ("preproduction_gate.py", "lexical_guard.py", "data/lexical_rules.json", "text_gate.py",
         "data/text_gate_mistakes.json", "lint.py", "thrill_gate.py", "cta_gate.py", "meta_gate.py",
         "policy_gate.py", "title_thumb_match_guard.py", "reel_originality_guard.py",
         "data/reel_originality_rules.json", "film_distinct_guard.py", "format_structures.py", "yt_policy_guard.py",
         "fingerprint_guard.py", "cards_guard.py", "queue_contract_guard.py",
         "../ops/state/film_registry.json", "../ops/state/cards_ledger.json",
         "../ops/state/deletion_cleanup.json", "../ops/state/ypp_review.json", "image_prompts.py",
         "title_variety_guard.py", "../ops/state/published_metadata_catalog.json",
         "honorifics_guard.py", "data/honorifics_rules.json", "honorifics_spoken_guard.py",
         "asset_uniqueness_guard.py", "asset_index.py", "sfx_cues.py", "sfx_sounds.py", "sfx_opening.py", "locks.py", "../ops/locks.json",
         "../ops/state/sfx_openings.json", "late_guards_guard.py", "fp_cards.py")
SOURCE_WORDS = ("رواه", "أخرجه", "اخرجه", "المصدر", "مصادر", "المصادر", "صححه", "حسنه", "إسناده", "اسناده",
                "بسند", "الألباني", "الالباني", "تاريخ الطبري", "البداية والنهاية", "سير أعلام النبلاء",
                "صحيح البخاري", "صحيح مسلم")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprint(root: Path) -> dict:
    inputs = {n: sha(root / n) for n in INPUTS if (root / n).exists()}
    reels = root / "reels"
    if reels.is_dir():
        for p in sorted(reels.glob("*/blocks.json")):
            inputs[str(p.relative_to(root))] = sha(p)
    tools = {t: sha(HERE / t) for t in TOOLS if (HERE / t).exists()}
    return {"inputs": inputs, "tools": tools}


def _run(args) -> tuple[bool, str]:
    r = subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, cwd=HERE.parent)
    return r.returncode == 0, (r.stdout + r.stderr).strip()[-1500:]


def _sources_not_in_film(root: Path) -> tuple[bool, str]:
    sys.path.insert(0, str(HERE))
    import lexical_guard
    hits = []
    for where, cat, text in lexical_guard.collect(root):
        if cat == "desc":
            continue
        plain = lexical_guard.norm(text)
        for w in SOURCE_WORDS:
            if lexical_guard.norm(w) in plain:
                hits.append(f"{where}: «{w}»")
    return (not hits), ("مصدر أو درجة في كلام الراوي أو على الشاشة: " + "؛ ".join(hits[:8])) if hits else "لا مصدر داخل الفيلم"


def _sources_in_description(root: Path) -> tuple[bool, str]:
    p = root / "publish.json"
    if not p.exists():
        return False, "publish.json غائب: الوصف ومصادره شرط قبل الإنتاج"
    pub = json.loads(p.read_text(encoding="utf-8"))
    film = pub.get("film", pub)
    desc = str(film.get("description", ""))
    ok = "المصادر" in desc
    return ok, "المصادر في وصف الفيلم" if ok else "وصف الفيلم بلا قسم «المصادر» ودرجاتها"


def _reels_lock(root: Path) -> tuple[bool, str]:
    sys.path.insert(0, str(HERE))
    import locks
    chans = set()
    for f in (root / "work-start").glob("*.json") if (root / "work-start").is_dir() else []:
        try:
            c = json.loads(f.read_text(encoding="utf-8")).get("channel")
        except (ValueError, OSError):
            continue
        if c:
            chans.add(c)
    errs = [e for c in sorted(chans) for e in locks.check_reels_project(root, c)]
    return (not errs, " · ".join(errs) or "لا ريلز في قناة مجمّدة")


def _publish_plan(root: Path, today=None) -> tuple[bool, str]:
    """قواعد النشر التي كانت لا تُفحص إلا عند الرفع (أمر المالك 2026-12-19: «الحراس مبكرة قدر المستطاع»).

    G15 وتيرة الأفلام الطويلة قبل قرار المراجعة: يُحسب أقرب يوم يجوز فيه الرفع؛ فإن لم يبقَ يوم قبل
    التجميد رُفض الفيلم الآن لا بعد الصوت والصور والتحريك. وG7 الحقوق: rights.json بلا موسيقى ورخص معروفة.
    """
    import datetime as dt
    sys.path.insert(0, str(HERE))
    import yt_policy_guard as y
    msgs = []
    try:
        y.check_rights(str(root))
    except SystemExit as e:
        return False, str(e.args[0] if e.args else e)
    film = {}
    try:
        pub = json.loads((root / "publish.json").read_text(encoding="utf-8"))
        film = pub.get("film") or {}
        when = pub.get("publishAt") or pub.get("publish_at") or film.get("publishAt") or film.get("publish_at")
    except (OSError, ValueError):
        when = None
    hist = y.long_film_history(y.project_channel(root))
    today = today or dt.datetime.now(dt.timezone.utc)
    if when:
        try:
            y.check_long_film_cadence(when, hist, slug=y.project_slug(root))
        except SystemExit as e:
            return False, str(e.args[0] if e.args else e)
        msgs.append("موعد النشر %s يجتاز الوتيرة" % when)
    else:
        first = None
        for i in range(0, 60):
            t = (today + dt.timedelta(days=i)).replace(hour=17, minute=0, second=0, microsecond=0)
            try:
                y.check_long_film_cadence(t, hist, slug=y.project_slug(root))
                first = t
                break
            except SystemExit:
                continue
        if not first:
            return False, "G15: لا يوم يجوز فيه رفع فيلم طويل في الستين يوماً القادمة"
        msgs.append("أقرب يوم يجوز فيه الرفع: %s" % first.date().isoformat())
    return True, " · ".join(msgs)


def _voice_lock(root: Path) -> tuple[bool, str]:
    """قفل الراوي على ورقة الأصوات قبل الصوت (كان يُفحص في سير الصوت وحده)."""
    if not (root / "casting.json").exists():
        return False, "casting.json غائب: الأصوات تُختار وتُسجَّل قبل أي توليد (tools/casting.py)"
    r = subprocess.run([sys.executable, str(HERE / "casting.py"), "check", str(root), "--render"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return False, (r.stdout + r.stderr).strip()[-600:]
    # ما يفحصه شوط الصوت قبل أول كتلة (ملاحظات المخرج لكل كتلة) يُفحص هنا، لا بعد الختم
    sys.path.insert(0, str(HERE))
    import apply_voices
    bl = json.loads((root / "blocks.json").read_text(encoding="utf-8"))
    bad = apply_voices.check(bl.get("blocks", bl) if isinstance(bl, dict) else bl)
    if bad:
        return False, "ملاحظات المخرج ناقصة في %d كتلة (casting.py apply): %s" % (len(bad), " · ".join(bad[:6]))
    lk = json.loads((HERE.parent / "ops" / "locks.json").read_text(encoding="utf-8"))
    nar = (json.loads((root / "casting.json").read_text(encoding="utf-8")).get("narrator") or {}).get("voice")
    if nar != lk.get("narrator_voice"):
        return False, "راوي casting.json «%s» غير الصوت المقفول «%s»" % (nar, lk.get("narrator_voice"))
    r = subprocess.run([sys.executable, str(HERE / "locks.py"), "audio", str(root), "--slug", root.name,
                        "--model", str(lk.get("tts_model"))], capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr).strip()[-600:]


def _production_approval(root: Path) -> tuple[bool, str]:
    """ما يطلبه pre_generate في شوط الصوت (إجازة الإنتاج واستلام الحراس والإقرار) يُفحص هنا قبل الختم.

    لا يُستدعى production_review.preflight نفسه لأنه يطلب إيصال هذه البوابة (دوران)؛ بل أجزاؤه كلها.
    """
    sys.path.insert(0, str(HERE))
    import factory_ack
    import production_review as pr
    import work_start
    try:
        rv = pr.read(root / "production_review.json")
    except (OSError, ValueError):
        return False, "production_review.json غائب: إجازة الإنتاج تُكتب بعد editor_review.md وقبل الختم"
    if rv.get("decision") != "approved" or pr.CHANNELS.get(rv.get("channel")) != rv.get("channel_id"):
        return False, "إجازة الإنتاج أو هوية القناة ناقصة"
    for name in pr.SOURCES:
        path = root / name
        if not path.exists() or not path.read_bytes().strip() or pr.digest(path) != rv.get("sha256", {}).get(name):
            return False, "مادة ناقصة أو تغيّرت بعد الإجازة: " + name
    _, current = work_start.snapshot(rv["channel"])
    recs = [json.loads(f.read_text(encoding="utf-8")) for f in (root / "work-start").glob("*.json")] \
        if (root / "work-start").is_dir() else []
    if not any(r.get("channel") == rv["channel"] and r.get("revision") == current for r in recs):
        return False, "استلام الحراس قديم: python tools/work_start.py %s %s …" % (root.name, rv["channel"])
    try:
        factory_ack.require(root)
    except Exception as e:  # noqa: BLE001
        return False, "الإقرار المختبَر: %s" % e
    return True, "الإجازة والاستلام والإقرار مطابقة"


def _montage_assets(root: Path) -> tuple[bool, str]:
    """كل عنصرٍ مرئيّ يحتاجه المونتاج والنشر له أمر صناعة قبل أي توليد (عمّورية 2026-12-19: بطاقات المصادر والمقارنات
    والخريطتان أعلنتها البصمة ولا أمر لها، فكان F9 سيوقف النشر بعد العمل كله، وcards.py يسقط على خريطةٍ بلا مواصفة)."""
    queued = set()
    for name in ("queue_items.json", "asset_items.json"):   # صور اللقطات، ثم البطاقات وطبقات الخرائط وقواعدها
        qp = root / name
        if qp.exists():
            queued |= {str(it.get("file")) for it in json.loads(qp.read_text(encoding="utf-8")) if isinstance(it, dict)}
    errs = []
    fp = json.loads((root / "fingerprint.json").read_text(encoding="utf-8")) if (root / "fingerprint.json").exists() else {}
    for key in ("source_cards", "comparisons", "maps", "early_visual"):
        for e in fp.get(key) or []:
            a = str((e or {}).get("asset") or "").strip() if isinstance(e, dict) else ""
            if a and a not in queued:
                errs.append("%s: %s بلا أمر صناعة في queue_items.json" % (key, a))
    shots = json.loads((root / "shots.json").read_text(encoding="utf-8")) if (root / "shots.json").exists() else []
    for sh in shots:
        if sh.get("kind") != "map":
            continue
        m = sh.get("map")
        if not isinstance(m, dict) or "layers" not in m or not (m["layers"] or m.get("labels")):
            errs.append("%s: خريطة بلا مواصفة حيّة (focus وlayers وlabels) لـtools/battlemap.py" % sh.get("id")); continue
        for ly in m["layers"]:
            if str(ly.get("file")) not in queued:
                errs.append("%s: طبقة الخريطة %s بلا أمر صناعة" % (sh.get("id"), ly.get("file")))
        if "images/%s" % sh.get("file") not in queued:
            errs.append("%s: قاعدة الخريطة images/%s بلا أمر صناعة" % (sh.get("id"), sh.get("file")))
    if shots and (root / "blocks.json").exists():
        try:
            sys.path.insert(0, str(HERE))
            import cards
            cards.manifest(root)
        except Exception as e:  # noqa: BLE001 — أي سقوط هنا كان سيقع عند المونتاج
            errs.append("بطاقات الكتابة (tools/cards.py) تسقط: %s" % e)
    return (not errs, "\n".join(errs[:12]) or "كل بطاقة وخريطة لها أمر صناعة")


def _map_labels(root: Path) -> tuple[bool, str]:
    """أسماء الخرائط داخل المنطقة الآمنة من مواضعها وحدها (الهرمزان 2026-12-23: عُرف خروجها بعد وصول الخرائط)."""
    import film_checks
    import media4k_guard
    p = root / "shots.json"
    shots = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else []
    errs = media4k_guard.evaluate_layout({"elements": film_checks.map_labels(shots)}, 0)
    return not errs, "\n".join("⛔ " + e for e in errs) or "أسماء الخرائط داخل المنطقة الآمنة"


def _fp_cards(root: Path) -> tuple[bool, str]:
    if not all((root / n).exists() for n in ("fingerprint.json", "shots.json", "blocks.json")):
        return True, "لا بصمة أو لا لقطات بعد"
    sys.path.insert(0, str(HERE))
    import fp_cards
    errs = fp_cards.missing(root)
    return (not errs, " · ".join(errs[:6]) or "كل بطاقة بصمة مربوطة بموضعها")


def checks(root: Path) -> list[tuple[str, bool, str]]:
    root = Path(root).resolve()
    if not any((root / n).exists() for n in ("script.md", "script_lines.txt", "blocks.json")):
        return [("script", False, "لا سيناريو في الحلقة (script.md أو script_lines.txt أو blocks.json)")]
    out = [("lexical_guard", *_run([HERE / "lexical_guard.py", root])),
           ("text_gate", *_run([HERE / "text_gate.py", root]))]
    for name in ("script_lines.txt", "script.md"):
        if (root / name).exists():
            out.append(("lint:" + name, *_run([HERE / "lint.py", root / name])))
    if (root / "blocks.json").exists():
        thrill = [HERE / "thrill_gate.py", root]
        if (root / "thumbs.json").exists():
            thrill += ["--thumbs", root / "thumbs.json"]
        out.append(("thrill_gate", *_run(thrill)))
        out.append(("cta_gate", *_run([HERE / "cta_gate.py", root])))
        # درس عمّورية 2026-12-21: بطلٌ مسمّى في العنوان والافتتاحية، ومصغّرات بإنسانٍ ومواجهة، وراوٍ مهيب غير لاهث
        out.append(("formula_gate", *_run([HERE / "formula_gate.py", root])))
    out.append(("meta_gate", *_run([HERE / "meta_gate.py", root])))
    with tempfile.TemporaryDirectory() as tmp:
        out.append(("policy_gate_text", *_run([HERE / "policy_gate.py", "text", root, "--out", Path(tmp) / "p.json"])))
    out.append(("title_thumb_match_guard", *_run([HERE / "title_thumb_match_guard.py", root, "--kind", "film"])))
    if (root / "reels.json").exists() or (root / "publish.json").exists():
        out.append(("reel_originality_guard", *_run([HERE / "reel_originality_guard.py", root])))
    out.append(("film_distinct_guard", *_run([HERE / "film_distinct_guard.py", root])))
    # أمر المالك 2026-12-16: تنوّع صيغ العناوين وافتتاح الأوصاف وترتيبها عن الأفلام المرفوعة على القناتين
    out.append(("title_variety_guard", *_run([HERE / "title_variety_guard.py", root])))
    out.append(("fingerprint_guard", *_run([HERE / "fingerprint_guard.py", root])))
    # أمر المالك 2026-12-16: الصلاة على النبي ﷺ عند كل ذكر، والترضي عن الصحابة، والترحم على أعلام المسلمين
    out.append(("honorifics_guard", *_run([HERE / "honorifics_guard.py", root])))
    # أمر المالك 2026-12-18: متطلبات حارس نطق الصيغ تُفرض على نص السيناريو نفسه قبل أي توليد؛
    # ما لا يُكتب في النص لا يُنطق في الصوت، فلا يُكتشف النقص عند المونتاج بعد العمل الطويل
    out.append(("honorifics_spoken_script", *_run([HERE / "honorifics_spoken_guard.py", root, "--script"])))
    # أمر المالك 2026-12-14: لا يُدفع طابور صور بلا شرط قبول لكل صورة، ولا مصغرات وعناوين بلا دليل وتمايز
    out.append(("queue_contract_guard", *_run([HERE / "queue_contract_guard.py", root])))
    # أمر المالك 2026-12-16: لا وصف صورة مكرر داخل الفلم أو من فلم سابق (قبل أي توليد)
    out.append(("asset_uniqueness_guard", *_run([HERE / "asset_uniqueness_guard.py", root, "--stage", "prompts"])))
    # أمر المالك 2026-12-19: ورقة المؤثّرات بقواعد كلّ حدث، وتمايز افتتاحها عن الأفلام السابقة، قبل أيّ توليد لا عند المونتاج
    if (root / "blocks.json").exists():
        out.append(("map_labels", *_map_labels(root)))
        out.append(("sfx_cues", *_run([HERE / "sfx_cues.py", "lint", root, "--no-library"])))  # المكتبة شرط المونتاج
        out.append(("sfx_opening", *_run([HERE / "sfx_opening.py", "check", root, "--slug", os.environ.get("SLUG") or root.name])))
    # أمر المالك 2026-12-19: الريلز مجمّدة نهائياً في قناة المعارك (القناة من سجل استلام العمل)
    out.append(("reels_lock", *_reels_lock(root)))
    out.append(("sources_not_in_film", *_sources_not_in_film(root)))
    out.append(("sources_in_description", *_sources_in_description(root)))
    # أمر المالك 2026-12-19: ما كان لا يُكتشف إلا عند الرفع أو في سير الصوت يُفحص هنا قبل أي توليد
    out.append(("publish_plan", *_publish_plan(root)))
    out.append(("voice_lock", *_voice_lock(root)))
    out.append(("production_approval", *_production_approval(root)))
    out.append(("montage_assets", *_montage_assets(root)))
    # عمّورية 2026-12-19: لقطاتٌ بلا شعور وأمر تحريكٍ واحد لكل الصور كانت ستُكتشف عند التحريك؛ الآن قبل أي توليد
    if (root / "shots.json").exists():
        out.append(("motion_plan", *_run([HERE / "motion_plan.py", "lint", root])))
    # أمر المالك 2026-12-22: بطاقات البصمة تُربط بكلامها الآن (لم تظهر في خيبر ولم يُعرف إلا بمشاهدة الفيلم)،
    # وكل حارس لا يمكن تقديمه كاملًا يُقرأ وتُكتب خطة اجتيازه قبل البدء
    out.append(("fp_cards", *_fp_cards(root)))
    out.append(("late_guards_guard", *_run([HERE / "late_guards_guard.py", "check", root])))
    out.append(("guard_registry", *_run([HERE / "guard_registry.py", "check"])))
    return out


def run(root) -> int:
    root = Path(root).resolve()
    results = checks(root)
    for name, ok, log in results:
        print(("✅ " if ok else "✗ ") + name + ("" if ok else "\n    " + log.replace("\n", "\n    ")))
    passed = all(ok for _, ok, _ in results)
    receipt = dict(fingerprint(root), passed=passed, checks={n: ok for n, ok, _ in results},
                   at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    (root / RECEIPT).write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    print("✅ بوابة ما قبل الإنتاج: يجوز بدء الإنتاج" if passed else
          "⛔ بوابة ما قبل الإنتاج: يُصلح السيناريو أولًا؛ لا صوت ولا صور ولا تحريك ولا مونتاج")
    return 0 if passed else 1


def require(root) -> None:
    root = Path(root)
    p = root / RECEIPT
    if not p.exists():
        raise ValueError("لا إيصال لبوابة ما قبل الإنتاج: python tools/preproduction_gate.py " + str(root))
    rec = json.loads(p.read_text(encoding="utf-8"))
    if rec.get("passed") is not True:
        raise ValueError("إيصال بوابة ما قبل الإنتاج راسب؛ أصلح السيناريو وأعد تشغيلها")
    now = fingerprint(root)
    if rec.get("inputs") != now["inputs"]:
        changed = sorted(set(rec.get("inputs", {}).items()) ^ set(now["inputs"].items()))
        raise ValueError("تغيّر نص الحلقة بعد بوابة ما قبل الإنتاج: " + "، ".join(sorted({k for k, _ in changed})))
    if rec.get("tools") != now["tools"]:
        raise ValueError("إيصال بوابة ما قبل الإنتاج صدر من أدوات غير أدوات هذه النسخة من المصنع؛ أعد تشغيلها")


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) == 2 and argv[0] == "--require":
        try:
            require(argv[1])
        except ValueError as e:
            print("⛔", e)
            return 1
        print("✅ إيصال ما قبل الإنتاج مطابق للنص الحالي ولأدوات هذه النسخة")
        return 0
    if len(argv) != 1:
        print(__doc__)
        return 2
    return run(argv[0])


if __name__ == "__main__":
    sys.exit(main())
