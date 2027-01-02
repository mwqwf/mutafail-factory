# -*- coding: utf-8 -*-
"""موازنة مؤثرات الريل قبل أي تصيير: يقيس حارس «الكلام أولًا» على المزج وحده، ويقترح خفض الضربة التي تزاحم الكلام بعينها.

    python3 tools/sfx_balance.py PROJECT WORK [e01 …]
    python3 tools/sfx_balance.py --check PROJECT WORK [e01 …]     حكم حارسي التجميع في ثوانٍ قبل أي تركيب، بلا كتابة
يكتب PROJECT/sfx_trim.json ‏{"الصورة|الترتيب": خفض بالديسيبل}، ويطبع ما خُفض. لا يرفع شيئًا ولا يغيّر حدّ الحارس.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import scipy.signal as g  # noqa: E402
from multiprocessing import Pool  # noqa: E402

import mkreel_short as mk  # noqa: E402
import reel_sfx  # noqa: E402
import voice_first as vf  # noqa: E402

GOAL, STEP, ROUNDS, MOST, BIN = vf.SHARE_MAX * 0.9, 3.0, 12, 6.0, 0.05      # لا خفض فوق 6 dB: ما زاد عليه يُبدَّل صوته أو موضعه


def bins(x):
    w = int(BIN * mk.SR); n = len(x) // w
    return (x[:n * w].reshape(-1, w).astype(np.float64) ** 2).sum(1)


def reel(r, blocks, sheet, work, starts, check=False):
    tl, voice = mk.timeline(r, blocks, work)
    n = int(tl["total"] * mk.SR)
    v = np.zeros(n, np.float32)
    for t, a in voice:
        i = int(t * mk.SR); v[i:i + len(a)] += a[:n - i]
    v *= 0.12 / np.sqrt(np.mean(v[np.abs(v) > 0.01] ** 2))
    trim = {}
    for im, cs in sheet["images"].items():
        for k, c in enumerate(cs):
            c["key"] = f"{im}|{k}"
    ev, bad = reel_sfx.place(tl, voice, r, blocks, sheet, mk.shots(tl, work, starts))
    if bad:
        raise SystemExit("\n".join(bad))
    sheet_db = [e["db"] for e in ev]
    first, rules = mk.effects(v, ev, tl["total"])[1:]
    if check:
        loud = [f"{e['t']:.1f} {e['sound']} {l:+.0f}" for e, l in zip([e for e in ev if not e.get("loop")], rules["hits"]) if l > 0]
        print("⛔" if first else "✅", r["id"], "\n".join(first), ("أعلى من الكلام: " + "، ".join(loud)) if loud else "", flush=True); return {}
    if not first:
        print("✅", r["id"], "بلا خفض", flush=True); return {}
                                         # يرفع الخافت كما يفعل التجميع، فيُقاس ما سيُسمع فعلاً
    base = [e["db"] for e in ev]
    solo = [reel_sfx.track([e], tl["total"]) for e in ev]                 # كل ضربة وحدها مرة واحدة، ثم يُجمع بالخفض

    def mixed():
        return sum(x * 10 ** (-trim.get(e["key"], 0) / 20) for e, x in zip(ev, solo))

    def near(fx=None):
        m = vf.measure(v, vf.clear(v, mixed(), mk.SR) if fx is None else fx, mk.SR)
        return {k: x for k, x in m.items() if k != "pauses"}
    parts = {}
    for a, b in vf.KEY_BANDS:                                             # طاقة كل ضربة في نطاق الحروف: المذنب بالقياس لا بالظن
        s = g.butter(4, [a, b], "band", fs=mk.SR, output="sos")
        parts["%d-%d" % (a, b)] = [bins(g.sosfilt(s, x)) for x in solo]
    for _ in range(ROUNDS):
        fx = vf.clear(v, mixed(), mk.SR); m = near(fx); worst = max((x["near"], k) for k, x in m.items())
        if worst[0] <= GOAL:
            break
        hits = [e for e in ev if not e.get("loop")]
        full = {e["key"] for e, l in zip(hits, vf.hit_levels(v, fx, mk.hits_of(hits), mk.SR)) if l < vf.HIT_MIN + 1 + STEP}      # خفضها يُسكتها، فيعيدها التجميع: يُخفض ما حولها
        votes = {}
        for k, x in m.items():
            for t in x["at"] if x["near"] > GOAL else []:
                i, j = max(0, int(t / BIN) - 1), int(t / BIN) + 5
                p = [(q[i:j].sum() * 10 ** (-trim.get(e["key"], 0) / 10), e["key"]) for e, q in zip(ev, parts[k]) if trim.get(e["key"], 0) < MOST and e["key"] not in full]
                if p:
                    votes[max(p)[1]] = votes.get(max(p)[1], 0) + 1
        if not votes:
            break
        for k in sorted(votes, key=votes.get, reverse=True)[:3]:          # الأكثر مزاحمة أولاً، فلا تخفت المؤثرات كلها
            trim[k] = trim.get(k, 0) + STEP
    for k in sorted(trim, key=trim.get, reverse=True):                    # يُردّ كل خفض لم يكن له أثر
        while trim[k] > 0:
            trim[k] -= STEP
            if max(x["near"] for x in near().values()) > GOAL:
                trim[k] += STEP; break
    trim = {k: x for k, x in trim.items() if x > 0}
    worst = max((x["near"], k) for k, x in near().items())
    for e, b in zip(ev, sheet_db):                                       # الحكم على الورقة كما سيقرؤها التجميع
        e["db"] = b - trim.get(e["key"], 0)
    left = mk.effects(v, ev, tl["total"])[1]; ok = not left
    print("\n".join(left), "✅" if ok else "⛔", r["id"], worst, {k: f"{x} {sheet['images'][k.split('|')[0]][int(k.split('|')[1])]['sound']}" for k, x in trim.items()}, flush=True)
    return trim if ok else {}                                             # خفض لم ينفع لا يُحفظ: يُبدَّل الصوت أو موضعه


def main(a):
    check = a[:1] == ["--check"]; a = a[check:]
    proj, work, only = Path(a[0]), Path(a[1]).resolve(), set(a[2:])
    load = lambda n: json.loads((proj / n).read_text(encoding="utf-8"))  # noqa: E731
    blocks, sheet = {b["id"]: b for b in load("blocks.json")}, load("sfx.json")
    starts = load("clip_starts.json") if (proj / "clip_starts.json").exists() else {}
    p = proj / "sfx_trim.json"
    out = json.loads(p.read_text()) if p.exists() else {}
    todo = [(r, blocks, sheet, work, starts, check) for r in load("reels.json") if not only or r["id"] in only]
    with Pool(min(3, len(todo))) as pool:
        for d in pool.starmap(reel, todo):
            for k, x in d.items():
                out[k] = round(out.get(k, 0) + x, 1)
    if check:
        return
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
