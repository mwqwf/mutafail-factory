# -*- coding: utf-8 -*-
"""يصيّر ما نقص من اللقطات بأربع عمليات، ويقف عند مهلة فيُستأنف من حيث وقف. python3 render_all.py WORK [ثوانٍ]"""
import json, subprocess as sp, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; work = Path(sys.argv[1]); end = time.time() + float(sys.argv[2] if len(sys.argv) > 2 else 560)
sec = json.loads((HERE / "seconds.json").read_text()); mod = {"h01": "dam", "h02": "wings", "h03": "ants"}
todo = [s for s in sec if not (work / "done" / s).exists()]; (work / "done").mkdir(parents=True, exist_ok=True); P = {}
while (todo or P) and time.time() < end:
    for s, p in list(P.items()):
        if p.poll() is not None:
            del P[s]
            if p.returncode == 0: (work / "done" / s).touch()
            else: print("⛔", s, flush=True)
    while todo and len(P) < 4:
        s = todo.pop(0); P[s] = sp.Popen([sys.executable, str(HERE / (mod[s[:3]] + ".py")), str(work), s, "--threads", "1"], stdout=sp.DEVNULL, stderr=open(work / (s + ".log"), "w"))
    time.sleep(1)
for p in P.values(): p.terminate(); p.wait()
print(len(list((work / "done").glob("*"))), "/", len(sec), "إطارات", len(list((work / "frames").glob("*/*.png"))))
