#!/usr/bin/env python3
"""يأخذ سجلّ الحالة من master لمرحلتي التجهيز والرفع معاً، بلا فقد فيلمٍ سجّله الفرع.

درس خيبر 2026-12-22: مرحلة الفيلم تأخذ من master أربعة ملفات فقط، والرفع يأخذ ops/state كله،
فاختلفت بصمة إيصال ما قبل الإنتاج ورُفض الرفع بعد اكتمال الفيلم. صارت المرحلتان تستدعيان هذه الأداة نفسها.
وما في سجل الأفلام على الفرع وليس على master (أفلامٌ أضيفت ولم يُدمج فرعها) يبقى، فلا يضعف حارس التمايز.
"""
import json
import subprocess
from pathlib import Path

REGISTRY = Path("ops/state/film_registry.json")


def key(film):
    return film.get("video_id") or film.get("slug") or film.get("title")


def union(master, branch):
    """سجلّ master كما هو، وبعده ما انفرد به الفرع."""
    seen = {key(f) for f in master["films"]}
    return {**master, "films": master["films"] + [f for f in branch["films"] if key(f) not in seen]}


def main():
    branch = json.loads(REGISTRY.read_text(encoding="utf-8"))
    subprocess.run(["git", "fetch", "-q", "origin", "master"], check=True)
    subprocess.run(["git", "checkout", "origin/master", "--", "ops/state/"], check=True)
    master = json.loads(REGISTRY.read_text(encoding="utf-8"))
    merged = union(master, branch)
    kept = len(merged["films"]) - len(master["films"])
    if kept:
        REGISTRY.write_text(json.dumps(merged, ensure_ascii=False, indent=1), encoding="utf-8")
    print("✅ الحالة من master، وبقي من الفرع %d فيلمًا غير مسجَّل عليه" % kept)


if __name__ == "__main__":
    main()
