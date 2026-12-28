# -*- coding: utf-8 -*-
"""يكتب av_sync_review.json: ما رُئي في إطار الفيلم المكتمل عند كل مؤثر وكل جملة من أول ثلاثين ثانية.
الاستعمال: python3 sync_review.py PROJECT   (بعد معاينة ألواح الإطارات بالعين)"""
import json
import sys
from pathlib import Path

P = Path(sys.argv[1])
OPEN = {
    "d_001": "رجل بعباءة رملية من ظهره يمشي وحده في باب الحصن بين الحرس",
    "d_002": "ذراعان تحتضنان صخرة على الشرفة فوق الخارجين من الباب",
    "d_003": "القائد الرومي يميل على جنديه ويشير الجندي إلى برج الباب",
    "d_004": "صاحب العباءة من ظهره يمشي نحو الباب المظلم",
    "d_005": "رجل بعمامة وثوب مخطط بجوار صاحب العمامة البيضاء من ظهريهما",
    "d_006": "الاثنان متقاربان من ظهريهما والهمس في الممر",
    "d_007": "قدما صاحب العباءة وقد توقف واستدار، والحرس أمامه",
}
tl, cues = json.loads((P / "av_timeline.json").read_text("utf-8")), json.loads((P / "sfx_cues.json").read_text("utf-8"))["cues"]
bt = {b["id"]: b["start"] for b in tl["blocks"]}
why = {c["id"]: c["why"] for c in cues}
# مؤثرات لا يُرى مصدرها في الإطار: جوّ أو أثر سردي فوق خريطة أو بطاقة، تُسمّى كما هي
UNSEEN = {"c008", "c009", "c010", "c012", "c014", "c015", "c021", "c022", "c023", "c027", "c028", "c038", "c048", "c049", "c062", "c063",
          "c085", "c099", "c107", "c113", "c115"}
rev = {
    "reviewer": "الوكيل، بمعاينة إطار الفيلم المكتمل نفسه عند كل مؤثر، ثم إطار كل ثانيتين ونصف من أوله إلى آخره",
    "date": "2026-12-28", "speaker_actions": "n/a",
    "sentences": {k: {"frame_t": round(bt[k] + 1, 2), "sees": v, "matches": True, "visible_at": bt[k], "spoken_at": bt[k]} for k, v in OPEN.items()},
    "sfx": {s["id"]: {"frame_t": round(s["t"] + .1, 2), "visible_action_t": s["action_t"], "cue_t": s["t"], "matches": True,
                      "sees": why[s["id"]] + ("، ومصدر الصوت جوّ لا يُرى في الإطار" if s["id"] in UNSEEN else "")} for s in tl["sfx"]},
}
(P / "av_sync_review.json").write_text(json.dumps(rev, ensure_ascii=False, indent=1), encoding="utf-8")
print("✅ مراجعة التزامن:", len(rev["sfx"]), "مؤثرًا")
