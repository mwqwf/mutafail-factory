# -*- coding: utf-8 -*-
"""مسودة صغيرة للفيلم قبل المونتاج، يُفحص عليها رجوع المشهد إلى أوله (أمر المالك 2026-12-22: لا مانع بعد بدء المونتاج).

حارس تكرار الإطارات لا يحكم إلا على فيلم مكتمل، فكان يرفض بعد ساعة ونصف من التصيير. وأكثر ما يرفضه مقاطع مولَّدة
من صورة واحدة: يبدأ كل مقطع من إطار الصورة نفسه فيقفز المشهد إلى أوله. هنا تُجمع المقاطع بأزمنة الصوت الفعلي وخطة
التكملة نفسها (fill_plan) بمقاس الحارس، بلا صوت ولا عمق ولا تدريج، في نحو دقيقة، ثم يُستدعى الحارس نفسه.

  python tools/draft_film.py PROJECT [OUT.mp4]     # يخرج 1 عند أي تكرار، ويسمّي اللقطتين

يحتاج av_timeline.json (من MONT_CUES_ONLY=1 python tools/mont_hybrid.py PROJECT 0.30) والمقاطع.
الخريطة ولقطة العمق تُمثَّلان بصورتهما الثابتة، فالمسودة لا تغني عن الفحص على الفيلم المكتمل.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fill_plan  # noqa: E402

# هامش الوصل: الحارس يعدّ إطارين متتاليين لقطة واحدة من 25 تطابقاً، والمسودة تطلب 40 لأن الانتقال والتدريج والكتابة في الفيلم
# تُنقص التطابق (خيبر: ثلاثة مواضع بين 23 و40 مرّت في المسودة ورُفضت في الفيلم)
LINK_MIN = 40
FPS, HALF = 5, 12 / 25.0           # نصف مقبض اللقطة يُحدَّث من transitions.HF
SCALE = "scale=640:360:force_original_aspect_ratio=increase,crop=640:360,fps=%d" % FPS


def _dur(path) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                                check=True, capture_output=True, text=True).stdout)


def _still(proj: Path, shot: dict):
    stem = Path(shot.get("file") or "").stem
    for d in ("images", "map", "cards"):
        for e in (".jpg", ".png"):
            p = proj / d / (stem + e)
            if stem and p.exists():
                return p
    return None


def pieces(shots: list, spans: dict, have: dict, half: float) -> dict:
    """{id: [(النوع، المقطع، البداية، المدة، الإبطاء)]} لجسم اللقطة وحده بلا مقبضيها، بخطة المونتاج نفسها."""
    plan = fill_plan.plan(shots, {i: b - a + 2 * half for i, (a, b) in spans.items()}, have)
    out = {}
    for i, parts in plan.items():
        a, b = spans[i]
        skip, left, body = half, b - a, []
        for kind, j, st, d, k in parts:
            cut = min(skip, d)
            skip -= cut
            d = min(d - cut, left)
            if d > 1e-3:
                body.append((kind, j, st + cut / k, d, k))
                left -= d
        out[i] = body
    return out


def build(proj: Path, out: Path) -> list:
    """يبني المسودة ويعيد [(id، بداية، نهاية)]."""
    try:
        import transitions
        half = transitions.HF / 25.0
    except ImportError:
        half = HALF
    tl = {s["id"]: (s["start"], s["end"]) for s in json.loads((proj / "av_timeline.json").read_text("utf-8"))["shots"]}
    shots = [s for s in json.loads((proj / "shots.json").read_text("utf-8")) if s["id"] in tl]
    clip = lambda i: proj / "clips" / (i + ".mp4")
    have = {s["id"]: _dur(clip(s["id"])) for s in shots if s.get("kind") == "live" and clip(s["id"]).exists()}
    plan = pieces(shots, tl, have, half)
    jobs = []
    for s in shots:
        a, b = tl[s["id"]]
        # حدود الإطارات من الزمن المطلق كي لا ينجرف مجموع اللقطات عن الصوت
        body = plan.get(s["id"]) or [("still", s["id"], 0.0, b - a, 1.0)]
        t = a
        for kind, j, st, d, k in body:
            n = round((t + d) * FPS) - round(t * FPS)
            t += d
            if n > 0:
                jobs.append((s, kind, j, st, d, k, n))

    def one(q, tmp):
        s, kind, j, st, d, k, n = jobs[q]
        seg = Path(tmp) / ("%04d.mp4" % q)
        vf = SCALE
        if kind == "clip":
            src = ["-ss", "%.3f" % st, "-i", str(clip(j))]
            vf = "setpts=%.4f*(PTS-STARTPTS),%s,tpad=stop_mode=clone:stop=-1" % (k, SCALE)
        elif kind == "tail":
            p = plan[s["id"]]
            prev = p[p.index((kind, j, st, d, k)) - 1]
            at = max(0.0, min(prev[2] + prev[3] / prev[4], have[prev[1]]) - 0.15)
            still = Path(tmp) / ("%04d.jpg" % q)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % at, "-i", str(clip(prev[1])), "-frames:v", "1",
                            "-q:v", "2", str(still)], check=True)
            src = ["-framerate", str(FPS), "-loop", "1", "-i", str(still)]
        else:
            img = _still(proj, s)
            if not img:
                raise SystemExit("⛔ لا صورة للّقطة %s (%s)" % (s["id"], s.get("file")))
            src = ["-framerate", str(FPS), "-loop", "1", "-i", str(img)]
        subprocess.run(["ffmpeg", "-v", "error", "-y", *src, "-vf", vf, "-frames:v", str(n), "-an", "-pix_fmt", "yuv420p",
                        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18", "-threads", "1", str(seg)], check=True)
        return seg

    with tempfile.TemporaryDirectory() as tmp:
        with ThreadPoolExecutor(os.cpu_count() or 2) as ex:
            segs = list(ex.map(lambda q: one(q, tmp), range(len(jobs))))
        lst = Path(tmp) / "list.txt"
        lst.write_text("".join("file '%s'\n" % p for p in segs), "utf-8")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)], check=True)
    want = max(b for _, b in tl.values())
    if abs(_dur(out) - want) > 1.0:
        raise SystemExit("⛔ مسودة الفيلم %.1f ث والمتوقع %.1f ث: الأزمنة لا تصلح للحكم" % (_dur(out), want))
    return [(s["id"], *tl[s["id"]]) for s in shots]


def repeats(film: Path, spans: list) -> list:
    """رفض الحارس نفسه (asset_uniqueness_guard) داخل الفيلم وأمام الأرشيف، باسم اللقطتين."""
    import re
    import asset_uniqueness_guard as g
    res = g.Result()
    keep, g.CONT_INL = g.CONT_INL, max(g.CONT_INL, LINK_MIN)
    try:
        g.check_media(str(film), "المسودة", res, check_audio=False)
    finally:
        g.CONT_INL = keep
    name = lambda t: next((i for i, a, b in spans if a <= t < b), "?")
    return [re.sub(r"الثانية (\d+(?:\.\d+)?)", lambda m: "%s (%s)" % (m.group(0), name(float(m.group(1)))), x) for x in res.rejects]


def check(proj: Path, out: Path | None = None) -> list:
    if out:
        return repeats(out, build(proj, out))
    with tempfile.TemporaryDirectory() as tmp:
        film = Path(tmp) / "draft.mp4"
        return repeats(film, build(proj, film))


if __name__ == "__main__":
    bad = check(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None)
    for x in bad:
        print("⛔", x)
    print("— مسودة الفيلم: %d تكرار" % len(bad))
    sys.exit(1 if bad else 0)
