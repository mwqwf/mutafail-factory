# -*- coding: utf-8 -*-
"""تجربة الشوط كاملاً قبل وصول الوسائط (أمر المالك 2026-12-22: «تأكد أن أي شيء مهما كان لن يوقف المونتاج بعد بدئه»).

بروفة الرفع (export_audit.py before) تفحص الملفات، ولا تعرف ما يُسقط المونتاج نفسه: قرصًا امتلأ، أو ترميزًا، أو ختمًا.
فهنا يسير weekly-film.yml بخطواته كلها على نص الحلقة وصوتها الحقيقيين، ويُملأ ما لم يصل بصور ومقاطع مؤقتة مولّدة
حسابيًا (لا تصلح لفيلم، ولا تُرى إلا في التجربة)، ثم تُفحص الحمولة بكل حراس الرفع على الفيلم الناتج.

  python tools/rehearsal.py fill PROJECT                 # يملأ الناقص ويضع علامة REHEARSAL.json
  python tools/rehearsal.py passed PROJECT OUT           # إيصال نجاح التجربة على هذا النص والصوت
  python tools/rehearsal.py matches PROJECT RECEIPT      # هل سبقت تجربةٌ ناجحة المونتاجَ الحقيقي؟
  python tools/rehearsal.py reviews PAYLOAD FACTS.json   # مراجعات عين مؤقتة ليصل الفحص إلى قياسات الفيلم نفسها

⛔ ما يحمل REHEARSAL.json يرفضه publish_youtube.py، وسير العمل لا يرفع حمولة للتجربة أصلًا.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
MARK = "REHEARSAL.json"
NOTE = "تجربة شوط: قيمة مؤقتة لا مراجعة"


def rd(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def wr(p, d):
    Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def pattern(key: str, out: Path, size=(3344, 1882)):
    """صورة مجرّدة فريدة لكل اسم: بقع لونية ناعمة وحبيبات، بلا هيئة ولا كتابة."""
    import numpy as np
    from PIL import Image
    r = np.random.default_rng(int(hashlib.sha256(key.encode()).hexdigest()[:12], 16))
    soft = Image.fromarray(r.integers(30, 200, (6, 9, 3), dtype=np.uint8)).resize(size, Image.BICUBIC)
    mid = Image.fromarray(r.integers(0, 255, (60, 106, 3), dtype=np.uint8)).resize(size, Image.BICUBIC)
    fine = Image.fromarray(r.integers(0, 255, (size[1] // 2, size[0] // 2), dtype=np.uint8)).resize(size, Image.NEAREST).convert("RGB")
    out.parent.mkdir(parents=True, exist_ok=True)
    im = np.asarray(Image.blend(Image.blend(soft, mid, .3), fine, .12), np.float32)
    im = np.clip(120 + (im - 115) * 2.6, 0, 255)                  # تباين صورة حقيقية: حارس التلفاز رفض البقع الباهتة (الهرمزان)
    Image.fromarray(im.astype(np.uint8)).save(out, quality=88)


def overlay(out: Path, tail):
    """طبقة سهم مؤقتة: خط أحمر من ذيله على خلفية شفافة، ليسير كشف السهم في المونتاج كما يسير بالحقيقي."""
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (1920, 1080))
    x, y = tail or (300, 800)
    ImageDraw.Draw(im).line([(x, y), (960, 540)], fill=(200, 30, 30, 255), width=40)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)


def clip(img: Path, out: Path, seconds=6.0):
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "24", "-i", str(img), "-t", str(seconds), "-vf",
                    "scale=2304:1296,crop=1920:1080:x='64*t':y='30*t',format=yuv420p", "-c:v", "libx264", "-crf", "20",
                    "-preset", "veryfast", str(out)], check=True)


def _image(proj: Path, name: str):
    stem = Path(name).stem if name.endswith((".jpg", ".png")) else name
    return next((p for e in (".jpg", ".png") if (p := proj / "images" / (stem + e)).is_file()), None), stem


def fill(proj: Path) -> int:
    from concurrent.futures import ThreadPoolExecutor
    from visual_guard import CHECKS
    shots = rd(proj / "shots.json")
    mc = rd(proj / "motion_classes.json")
    rows = {r["id"]: r for r in mc["shots"]}
    made, jobs = {"images": [], "clips": [], "layers": []}, []
    for s in shots:
        img, stem = _image(proj, s["file"])
        if img is None:
            img = proj / "images" / (stem + ".jpg")
            pattern(stem, img)
            made["images"].append(stem)
        for ly in (s.get("map") or {}).get("layers", []):
            if ly.get("file") and not (proj / ly["file"]).is_file():
                overlay(proj / ly["file"], ly.get("tail"))
                made["layers"].append(ly["file"])
        if s.get("kind") == "live":
            c, r = proj / "clips" / (s["id"] + ".mp4"), rows[s["id"]]
            if not (c.is_file() and r.get("clip_sha256") == sha(c)):     # الغائب، والقديم الذي سُحب بعد المعاينة
                made["clips"].append(s["id"])
                # مدار يصيّر اللقطة بطولها، وجروك 6 ثوانٍ تكملها حركة العمق
                jobs.append((img, c, 6.0 if rows[s["id"]].get("engine") == "grok" else 14.0))
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda a: clip(*a), jobs))
    for i in made["clips"]:
        h = sha(proj / "clips" / (i + ".mp4"))
        rows[i]["clip_sha256"] = h
        if rows[i].get("engine") == "grok":
            rows[i]["generation_id"] = "grok-job:rehearsal/%s@%s" % (i, h[:16])
            rows[i].setdefault("why", NOTE)
    for r in rows.values():
        if r.get("engine") != "grok" and not r.get("review"):
            r["review"] = NOTE
    wr(proj / "motion_classes.json", mc)
    # بطاقات البصمة التي لم تصل (الهرمزان 2026-12-23: حارس البصمة F9 أوقف التجربة لغيابها)
    fp = rd(proj / "fingerprint.json") if (proj / "fingerprint.json").is_file() else {}
    made["cards"] = []
    for e in [*fp.get("source_cards", []), *fp.get("comparisons", []), *fp.get("maps", []), *fp.get("early_visual", [])]:
        a = str(e.get("asset") or "").strip()
        if a and not (proj / a).is_file():
            pattern(Path(a).stem, proj / a, (1920, 1080))
            made["cards"].append(a)
    vp = proj / "visual_review.json"
    rv = rd(vp) if vp.is_file() else {"reviewer": NOTE, "date": "2026-01-01", "shots": {}}
    for x in rd(proj / "shotlist.json"):
        e = rv["shots"].get(x["id"])
        if e and (proj / e["asset"]).is_file() and sha(proj / e["asset"]) == e["asset_sha256"]:
            continue
        img, stem = _image(proj, x["id"])
        if img is None:
            pattern(stem, proj / "images" / (stem + ".jpg"))
            img = proj / "images" / (stem + ".jpg")
        rv["shots"][x["id"]] = {"kind": "kb3d", "asset": "images/" + img.name, "asset_sha256": sha(img), "attempts": 1,
                                "frames": {"start": {"t": .1, "seen": True}, "mid": {"t": 1, "seen": True}, "end": {"t": 2, "seen": True}},
                                "checks": {c: "pass" for c in CHECKS}, "defects": [], "verdict": "pass", "note": NOTE}
    wr(vp, rv)
    wr(proj / MARK, made)
    print("🧪 تجربة شوط: صور مؤقتة %d، مقاطع مؤقتة %d من %d لقطة" % (len(made["images"]), len(made["clips"]), len(shots)))
    return 0


def reviews(pub: Path, facts: Path) -> int:
    """يملأ حقول العين وحدها؛ البصمة والإطارات والحركة من القياس الحقيقي للفيلم."""
    import av_sync_guard as a
    if not (pub / MARK).is_file():
        print("⛔ مراجعات مؤقتة لغير تجربة: مرفوض")
        return 1
    f = rd(facts)
    r = {k: f[k] for k in ("sha256", "format", "motion", "free_motion_trial")}
    r.update({k: NOTE for k in ("branding_review", "sfx_review", "mix_review", "face_review", "climax_review",
                                "opening_review", "thumbnail_review")})
    r["tv_review"] = {"thumbnail": NOTE, "scene": NOTE}
    wr(pub / "film.review.json", r)
    tl = rd(pub / "av_timeline.json")
    sl = rd(pub / "shotlist.json")
    b = {x["id"]: x for x in tl["blocks"]}
    rv = {"reviewer": NOTE, "speaker_actions": "n/a", "sentences": {}, "sfx": {}}
    for i in sorted(a.pivotal_blocks(tl, sl)):
        t = round((b[i]["start"] + b[i]["end"]) / 2, 2)
        rv["sentences"][i] = {"frame_t": t, "sees": NOTE, "matches": True, "visible_at": t, "spoken_at": t}
    for c in tl.get("sfx") or []:
        if c.get("silence"):
            continue
        rv["sfx"][c["id"]] = {"visible_action_t": c["action_t"], "cue_t": c["t"], "matches": True, "sees": NOTE}
    wr(pub / "av_sync_review.json", rv)
    if (pub / "late_findings.json").is_file():              # شبه صورة مؤقتة بأخرى لا يقول شيئاً عن صور الفيلم
        import late_findings
        if "shot_image_gate" in rd(pub / "late_findings.json"):
            late_findings.resolve(pub, "shot_image_gate", "بقع ملوّنة مؤقتة تشابهت مصادفة، ويحكم الحارس على صور الفيلم في المونتاج")
    return 0


def content_key(proj: Path, shots: Path | None = None) -> str:
    """ما تثبته التجربة: النص واللقطات والأصوات نفسها. الصور والمقاطع مؤقتة فيها، فوصولها لا يبطلها."""
    h = hashlib.sha256()
    for n in (Path(proj) / "blocks.json", shots or Path(proj) / "shots.json"):
        h.update(json.dumps(rd(n), ensure_ascii=False, sort_keys=True).encode())
    for p in sorted((Path(proj) / "audio").glob("*.wav")):
        h.update(p.name.encode() + sha(p).encode())
    return h.hexdigest()


def _placed(shots) -> list:
    """اللقطات بلا موضع أسماء الخرائط: موضعها يقيسه حارس map_labels قبل الإنتاج، ولا يغيّر شيئاً مما تثبته التجربة."""
    s = json.loads(json.dumps(shots))
    for x in s:
        for lb in (x.get("map") or {}).get("labels") or []:
            lb.pop("x", None), lb.pop("y", None)
    return s


PIXELS_ONLY = {"shot_image_gate", "media4k_contrast"}   # حكمان على بكسلات الصور المؤقتة وحدها


def reviewed_receipt(proj: Path) -> dict:
    """تجربة بلغت آخر الشوط ولم يبقَ فيها إلا حكم على ألوان الصور المؤقتة: لا تُعاد ساعة وربعاً لأجله.
    rehearsal_review.json يسمّي الشوط وما بقي وبمَ قيس على المقاطع الحقيقية؛ وأي مانع آخر فيه يبطله."""
    p = Path(proj) / "rehearsal_review.json"
    r = rd(p) if p.is_file() else {}
    f = r.get("findings") or {}
    good = r.get("run") and f and set(f) <= PIXELS_ONLY and all(len(str(v)) >= 40 for v in f.values())
    return r if good else {}


def matches(proj: Path, receipt: Path) -> int:
    """النص والصوت واللقطات نفسها. ويُقبل فرق واحد: إزاحة أسماء الخرائط، إن حُفظت اللقطات التي جُرّبت في rehearsed_shots.json."""
    want = rd(receipt).get("content") if receipt.is_file() else reviewed_receipt(proj).get("content")
    ok = want is not None and want == content_key(proj)
    old = Path(proj) / "rehearsed_shots.json"
    if want is not None and not ok and old.is_file():
        ok = want == content_key(proj, old) and _placed(rd(old)) == _placed(rd(Path(proj) / "shots.json"))
    print("✅ التجربة الكاملة نجحت على هذا النص والصوت" if ok else "↻ لا تجربة ناجحة على هذا النص والصوت")
    return 0 if ok else 1


def main(argv=None) -> int:
    a = sys.argv[1:] if argv is None else argv
    if len(a) == 3 and a[0] == "matches":
        return matches(Path(a[1]), Path(a[2]))
    if len(a) == 3 and a[0] == "passed":
        wr(a[2], {"content": content_key(Path(a[1]))})
        return 0
    if len(a) == 2 and a[0] == "fill":
        return fill(Path(a[1]).resolve())
    if len(a) == 3 and a[0] == "reviews":
        return reviews(Path(a[1]).resolve(), Path(a[2]).resolve())
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
