# -*- coding: utf-8 -*-
"""قصّ مقطع الصورة الواحدة إلى لقطاتها متصلةً: اللقطة التالية تبدأ حيث انتهت سابقتها فلا يرجع المشهد إلى أوله (درس خيبر 2026-12-22).

  python3 tools/cut_image_clips.py <مجلد الفيلم في مستودع الصور> <shots.json> <film_bt.json>
يقرأ grok_job.json (file الصورة وshots لقطاتها)، ويكتب clips/<اللقطة>.mp4 صامتة 1080 بطول كلامها مع هامش الانتقال.
وclip_review.json (إن وُجد) يستبعد ما لم يُقبل بالعين، وحقلاه start وend يحصران القصّ في السليم من المقطع.
والمقطع الأقصر من كلامه يُبطَّأ كله بالتساوي حتى MAX_SLOW، وما فوقه يُسمّى ويخرج 1.
"""
import hashlib
import json
import os
import subprocess as sp
import sys
from concurrent.futures import ThreadPoolExecutor

HANDLE = 0.5      # هامش الانتقال بعد آخر لقطة
GAP = 0.3         # صمت ما بعد الكتلة
MAX_SLOW = 1.45


def need(shot, bt):
    return sum(bt[b][1] - bt[b][0] + GAP for b in shot["blocks"]) + float(shot.get("hold") or 0)


def plan(lens, have):
    """[(بداية، مدة)] في زمن المقطع الأصل ومعامل الإبطاء."""
    total = sum(lens) + HANDLE
    k = max(1.0, total / have)
    out, t = [], 0.0
    for n in lens:
        out.append((round(t / k, 3), round(min(n + HANDLE, total - t) / k, 3)))
        t += n
    return out, k


def dur(f):
    return float(sp.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=duration", "-of", "csv=p=0", f],
                        capture_output=True, text=True, check=True).stdout.strip().strip(","))


def main(media, shots_path, bt_path):
    rd = lambda p: json.load(open(p, encoding="utf-8"))
    shots, bt, bad = {s["id"]: s for s in rd(shots_path)}, rd(bt_path), []
    rp = os.path.join(media, "clip_review.json")
    seen = rd(rp)["clips"] if os.path.exists(rp) else None
    os.makedirs(os.path.join(media, "clips"), exist_ok=True)
    log = os.path.join(media, "clips_cut.json")          # ما قُصّ بالمصدر والحدود نفسها لا يُعاد
    done = rd(log) if os.path.exists(log) else {}
    jobs, pool = [], ThreadPoolExecutor(3)
    for it in rd(os.path.join(media, "grok_job.json"))["items"]:
        src = os.path.join(media, it["clip"])
        if not os.path.exists(src):
            bad.append("%s غائب" % it["clip"])
            continue
        r = {} if seen is None else seen.get(os.path.basename(it["clip"])[:-4], {"verdict": "لم يُعاين"})
        if r.get("verdict", "pass") != "pass":
            bad.append("%s ليس مقبولاً بالعين (%s)" % (it["clip"], r["verdict"]))
            continue
        skip = float(r.get("start") or 0)
        parts, k = plan([need(shots[i], bt) for i in it["shots"]], float(r.get("end") or dur(src)) - skip)
        if k > MAX_SLOW:
            bad.append("%s أقصر من كلامه (إبطاء %.2f)" % (it["clip"], k))
            continue
        with open(src, "rb") as f:
            sig = "%s|%.3f|%.4f|%s" % (hashlib.sha256(f.read()).hexdigest()[:16], skip, k, parts)
        outs = [os.path.join(media, "clips", i + ".mp4") for i in it["shots"]]
        if done.get(it["clip"]) == sig and all(map(os.path.exists, outs)):
            continue
        def cut(a, src=src, k=k, skip=skip):       # القيم تُثبَّت هنا: التنفيذ بعد انتهاء الحلقة
            i, (st, d) = a
            sp.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % (st + skip), "-t", "%.3f" % d, "-i", src, "-an", "-vf",
                    "setpts=%.4f*(PTS-STARTPTS),scale=1920:1080:flags=lanczos,fps=25" % k, "-c:v", "libx264", "-crf", "14",
                    "-preset", "veryfast", "-pix_fmt", "yuv420p", os.path.join(media, "clips", i + ".mp4")], check=True)
        jobs.append((it, sig, k, [(cut, a) for a in zip(it["shots"], parts)]))
    for it, sig, k, fut in [(a, b, c, [pool.submit(*x) for x in d]) for a, b, c, d in jobs]:      # عمليات قصّ متوازية
        for x in fut:
            x.result()
        done[it["clip"]] = sig
        with open(log, "w", encoding="utf-8") as f:
            json.dump(done, f, indent=1)
        print("✂️ %s ← %s (إبطاء %.2f)" % (" ".join(it["shots"]), it["clip"], k), flush=True)
    for b in bad:
        print("⛔ " + b)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
