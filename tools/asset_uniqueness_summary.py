# -*- coding: utf-8 -*-
"""ملخص سجل حارس عدم التكرار (ops/guards/asset_uniqueness_log.jsonl).

الاستعمال: python tools/asset_uniqueness_summary.py [--top 10]
يعرض أكثر الصور والأصوات السابقة التي طابقت عناصر مرفوضة، وأكثر الأوصاف المرفوضة، وعدد الرفض لكل فلم ومرحلة.
"""
import argparse, collections, json
from pathlib import Path

LOG = Path(__file__).resolve().parent.parent / "ops" / "guards" / "asset_uniqueness_log.jsonl"

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--top", type=int, default=10)
    a.add_argument("--log", default=str(LOG))
    ns = a.parse_args()
    p = Path(ns.log)
    rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []
    rej = [r for r in rows if r.get("القرار") == "رفض"]
    print("سطور السجل: %d، منها رفض: %d" % (len(rows), len(rej)))
    for kind, title in (("صورة", "أكثر الصور السابقة تكرارًا"), ("صوت", "أكثر الأصوات السابقة تكرارًا"), ("وصف", "أكثر الأوصاف رفضًا")):
        c = collections.Counter(r.get("المطابق") or "" for r in rej if r.get("النوع") == kind)
        c.pop("", None)
        print("\n%s:" % title)
        for k, n in c.most_common(ns.top):
            print("  %3d  %s" % (n, k))
    print("\nالرفض لكل فلم ومرحلة:")
    c = collections.Counter((r.get("الفلم"), r.get("المرحلة")) for r in rej)
    for (f, s), n in sorted(c.items(), key=lambda kv: -kv[1])[: ns.top * 2]:
        print("  %3d  %s  %s" % (n, f, s))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
