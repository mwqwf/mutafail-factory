# -*- coding: utf-8 -*-
"""فحوص التصدير والنشر المتأخرة، مقدَّمةً إلى ما قبل التحريك والمونتاج (أمر المالك 2026-12-22).

«كل الحراس الذين يوقفون الإنتاج قدّمهم لما قبل الإنتاج». ما كان لا يظهر إلا عند تصدير الفيلم أو رفعه يُحسب هنا
من أزمنة الصوت الفعلي ومن مواد الحلقة، بقواعد الحراس نفسها لا بنسخة عنها:
  التزامن (av_sync_guard.check_timeline)، والمنطقة الآمنة وحجم النص (media4k_guard.evaluate_layout)، ومقاسات الصور
  والمقاطع (media4k_guard.evaluate_images)، وظهور بطاقات البصمة (fp_cards)، والمصغّرات (thumbnail_guard.check_image).
ويكتب av_timeline.json وtv_layout.json من الخطة نفسها التي يصيّرها المونتاج.

يستدعيه tools/mont_hybrid.py بعد الصوت مباشرة (MONT_CUES_ONLY=1، قبل التحريك) ثم أول المونتاج.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

LOGO = (1644, 136, 120)      # موضع الشعار في إطار 1920×1080: داخل قناع يوتيوب الرسمي للتلفاز (كان أعلاه فخرج منه)
TEMPO = 1.05                 # يضبطه run من voice_tempo


def spans(shots: list, durs: dict, gap: float) -> dict:
    """طول كل لقطة على الشاشة بلا مقابض، كما يحسبه المونتاج."""
    return {s["id"]: (float(s["hold"]) if s.get("hold") and not s["blocks"]
                      else sum(durs[b] + gap for b in s["blocks"]) / TEMPO) for s in shots}


def timeline(shots, blocks, bt, sp_, words, fills, have, cues) -> dict:
    t, out = 0.0, []
    for s in shots:
        L = sp_[s["id"]]
        e = {"id": s["id"], "start": round(t, 3), "end": round(t + L, 3), "blocks": s["blocks"]}
        if s["id"] in fills:
            tail = sum(p[3] for p in fills[s["id"]] if p[0] == "tail")
            e.update(kind="clip", clip_dur=round(sum(p[3] for p in fills[s["id"]] if p[0] == "clip"), 3), fill_kb3d_s=round(tail, 3))
        else:
            e["kind"] = "card" if s.get("kind") in ("map", "compare") else "kb3d"
        if s.get("hold") and not s["blocks"]:
            e["hold_reason"] = "وقفة مقصودة في السيناريو"
        out.append(e)
        t += L
    # الوقفة المقصودة بين كتلتين ليست فراغاً: تُعلَّم الكتلة التي تليها
    after, pend = set(), False
    for s in shots:
        if s.get("hold") and not s["blocks"]:
            pend = True
        elif s["blocks"]:
            if pend:
                after.add(s["blocks"][0])
            pend = False
    bl = [{"id": b["id"], "start": round(bt[b["id"]][0], 3), "end": round(bt[b["id"]][1], 3), "pause": b["id"] in after,
           "words": words.get(b["id"], [])} for b in blocks if b["id"] in bt]
    return {"blocks": bl, "shots": out, "sfx": cues}


def ink_height(im) -> int:
    """ارتفاع أصغر سطر مكتوب في البطاقة بالبكسل: صفوف الحبر الفاتح المتصلة."""
    import numpy as np
    a = np.asarray(im.convert("RGBA")).astype(int)
    lum = (a[..., 0] * 3 + a[..., 1] * 6 + a[..., 2]) // 10
    m = (a[..., 3] > 160) & (lum > 140)
    m[:, : max(1, m.shape[1] // 40)] = False                    # إطار البطاقة ليس كتابة
    m[:, -max(1, m.shape[1] // 40):] = False
    rows = m.sum(1)
    on = rows > 2                                               # الخطوط الفاصلة والنقاط أقصر من ثلث السطر فتسقط أدناه
    runs, start, gap = [], None, 0
    for i, v in enumerate(list(on) + [False] * 8):
        if v:
            start = i if start is None else start
            gap = 0
            last = i
        elif start is not None:
            gap += 1
            if gap > 3:
                runs.append(last - start + 1)
                start = None
    runs = [r for r in runs if r >= 0.35 * max(runs)] if runs else []
    return min(runs) if runs else 0


def map_labels(shots) -> list:
    """مربعات أسماء الخرائط من مواضعها في shots.json وحدها، فتُقاس قبل الإنتاج (launch_check) لا بعد الصوت."""
    els = []
    for s in shots:
        if s.get("map"):
            m = s["map"]
            fx, fy = m.get("focus", [960, 540])
            for z in m.get("zoom", [1.05, 1.25]):
                for lb in m.get("labels") or []:
                    cx = 960 + (lb["x"] - 960) * z + (960 - fx) * (z - 1)
                    cy = 540 + (lb["y"] - 540) * z + (540 - fy) * (z - 1)
                    w, h = 27 * len(lb["text"]) + 60, 96          # عرض تقديري محتاط لخط 52
                    els.append({"id": "%s:%s:%.2f" % (s["id"], lb["text"], z), "kind": "text", "text_height_px": 104,
                                "box": [round((cx - w / 2) * 2), round((cy - h / 2) * 2), w * 2, h * 2]})
    return els


def layout(proj, shots, texts, wt_of, sp_, duration: float) -> dict:
    """مربع كل كتابة وبطاقة وشعار في إطار 3840×2160، من عناصر الرسم نفسها."""
    import kinetic
    x, y, d = LOGO
    els = [{"id": "logo", "kind": "logo", "box": [x * 2, y * 2, d * 2, d * 2]}] + map_labels(shots)
    for s in shots:
        if not kinetic.has_fx(s):
            continue
        for n, e in enumerate(kinetic.shot_els(str(proj), s, wt_of(s), sp_[s["id"]], texts)[0]):
            if e.kind != "img":
                continue
            els.append({"id": "%s:%d" % (s["id"], n), "kind": "card" if s.get("_fp") else "text",
                        "text_height_px": ink_height(e.img) * 2,
                        "box": [round(e.x * 2), round(e.y * 2), e.img.width * 2, e.img.height * 2]})
    return {"elements": els, "duration": round(duration, 3)}


def thumbs(root: Path) -> list:
    import thumbnail_guard as tg
    p = root / "thumbs.json"
    if not p.exists():
        return ["thumbs.json غائب"]
    out = []
    for t in json.loads(p.read_text(encoding="utf-8")).get("thumbs") or []:
        f = str(t.get("file") or "")
        e = tg.check_image(root / f, t.get("text"))
        if e:
            out.append("المصغّرة %s: %s" % (f, e))
    return out


def run(proj, shots, blocks, durs, gap, bt, have, cue_times, hf: float) -> tuple[list, dict]:
    """(أخطاء، {fills}). have: مدد المقاطع الحيّة؛ hf: مقبض اللقطة بالثواني."""
    import av_sync_guard
    import fill_plan
    import fp_cards
    import kinetic
    import media4k_guard
    global TEMPO
    import voice_tempo
    TEMPO = voice_tempo.of(proj)
    root = Path(proj)
    errs = fp_cards.attach(str(proj), shots, blocks)
    sp_ = spans(shots, durs, gap)
    fills = fill_plan.plan(shots, {k: v + 2 * hf for k, v in sp_.items()}, have)
    texts = {b["id"]: b["text"] for b in blocks}
    if all(b["id"] in bt for b in blocks if not b.get("reel_only")):
        import cta_gate
        cta_gate.write_measured(root, blocks, bt)
    words = {}
    for b in blocks:
        if b["id"] in bt:
            t0 = bt[b["id"]][0]
            words[b["id"]] = [{"w": w, "start": round(t0 + a / TEMPO, 3), "end": round(t0 + z / TEMPO, 3)} for w, a, z in
                              kinetic.block_word_times(b["text"], os.path.join(str(proj), "audio", b["id"] + ".wav"), durs[b["id"]])]
    tl = timeline(shots, blocks, bt, sp_, words, fills, have, cue_times)
    json.dump(tl, open(root / "av_timeline.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    errs += ["التزامن: " + e for e in av_sync_guard.check_timeline(tl)]
    if (root / "cards").is_dir():                                # البطاقات تصل مع الوسائط، لا في مرحلة الصوت
        total = sum(sp_.values())
        lay = layout(proj, shots, texts, lambda s: kinetic.shot_word_times(str(proj), s, texts, durs, gap), sp_, total)
        json.dump(lay, open(root / "tv_layout.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        errs += ["التلفاز: " + e for e in media4k_guard.evaluate_layout(lay, total)]
        errs += ["الأصول: " + e for e in media4k_guard.evaluate_images(root)]
        errs += thumbs(root)
    return errs, {"fills": fills}
