# -*- coding: utf-8 -*-
"""يصيّر ما نقص من اللقطات، ويقف عند مهلة فيُستأنف من حيث وقف. python3 render_all.py WORK [ثوانٍ] [عمليات] [بادئات l01,l02]"""
import json, subprocess as sp, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; A = sys.argv[1:]; work = Path(A[0]); end = time.time() + float(A[1] if len(A) > 1 else 560); N = int(A[2]) if len(A) > 2 else 4; pre = tuple(A[3].split(",")) if len(A) > 3 else ("l0",)
mod = {"l01": "izz", "l02": "salah", "l03": "mansur", "l04": "samarqand", "l05": "haytham"}; sec = [s for s in json.loads((HERE / "seconds.json").read_text()) if s.startswith(pre)]; (work / "done").mkdir(parents=True, exist_ok=True)
todo = [s for s in sec if not (work / "done" / s).exists()]; P = {}
while (todo or P) and time.time() < end:
    for s, p in list(P.items()):
        if p.poll() is not None:
            del P[s]
            if p.returncode == 0: (work / "done" / s).touch()
            else: print("⛔", s, flush=True)
    while todo and len(P) < N:
        s = todo.pop(0); P[s] = sp.Popen([sys.executable, str(HERE / (mod[s[:3]] + ".py")), str(work), s, "--threads", "1", "--samples", "2"], stdout=sp.DEVNULL, stderr=open(work / (s + ".log"), "w"))
    time.sleep(1)
for p in P.values(): p.terminate(); p.wait()
print(len([s for s in sec if (work / "done" / s).exists()]), "/", len(sec))
