# -*- coding: utf-8 -*-
"""سقّاطة ضد ترقيع الحراس لفيلم بعينه — أمر المالك 2026-12-19 («سد جميع الثغرات»).

درس «الكهف»: لكل سقوط عند النشر أُضيف ترقيع باسم الفيلم في أدوات الحراسة والنشر (تزويد الفصول، وإعادة تسمية
عنوان المصادر، وتجاوز مقيّد). كل ترقيع يُضعف الحارس للأفلام التالية. هذا الاختبار يجمّد العدد الحالي:
  1) اسم فيلم (slug) مكتوب داخل أداة أو سير عمل غير ما في القائمة المسموحة أدناه ⇒ فشل.
  2) عدد مواضع `owner_skip` في الأدوات وسير العمل لا يزيد على الحالي ⇒ التجاوز الجديد يمرّ بمراجعة المالك
     وتعديل هذا الرقم صراحةً في طلب الدمج نفسه.
الإصلاح الصحيح عند سقوط حارس: يُصلح السيناريو أو الخط لكل الأفلام، لا يُستثنى فيلم.
"""
import glob
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# ما كان قائمًا في 2026-12-19 (لا يُزاد إلا بأمر مالك صريح يُذكر في طلب الدمج)
ALLOWED = {
    # أمر المالك 2026-12-20: «ارفعه خاصّاً… أيّ حارس يمنع من رفعه خاصاً لا تلتفت له» — عمّورية خاصّاً حصراً
    ".github/workflows/sealed-publish.yml": {"hikayat-kahf", "amorium"},
    ".github/workflows/series-promo-repair.yml": {"series-promo"},
    ".github/workflows/set-privacy.yml": {"mutah"},
    ".github/workflows/set-thumbs.yml": {"mutah"},
    "tools/blind_judge.py": {"mutah"},
    "tools/fal_animate.py": {"alarcos", "manzikert"},
    "tools/opening_gate.py": {"mutah"},
    "tools/series_promo_review.py": {"series-promo"},
    "tools/thrill_gate.py": {"mutah"},
    "tools/yt_policy_guard.py": {"hikayat-kahf", "amorium"},
}
OWNER_SKIP_MAX = 20  # +1 من تفويض القناتين (PR 111)، و+1 أمر المالك 2026-12-20 لرفع عمّورية خاصّاً (owner_skip_kahf)


def _files():
    for pat in ("tools/*.py", "tools/*.js", ".github/workflows/*.yml"):
        for p in glob.glob(os.path.join(ROOT, pat)):
            rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
            if not os.path.basename(p).startswith("test_"):
                yield rel, open(p, encoding="utf-8", errors="ignore").read()


def _slugs():
    d = json.load(open(os.path.join(ROOT, "ops/state/film_registry.json"), encoding="utf-8"))
    films = d.get("films", d) if isinstance(d, dict) else d
    s = {f["slug"] for f in films if not f["slug"].startswith("yt-")}
    s |= {os.path.basename(p)[:-5] for p in glob.glob(os.path.join(ROOT, "ops/run/*.json"))}
    return {x for x in s if len(x) > 4}


class NoFilmSpecialCases(unittest.TestCase):
    def test_no_new_slug_in_tools(self):
        slugs, bad = _slugs(), []
        for rel, text in _files():
            for s in slugs:
                if re.search(r"[\"'/]" + re.escape(s) + r"[\"'./]", text) and s not in ALLOWED.get(rel, set()):
                    bad.append(f"{rel}: {s}")
        self.assertEqual(bad, [], "ترقيع باسم فيلم داخل أداة؛ أصلح الخط لكل الأفلام بدل استثناء فيلم")

    def test_owner_skip_does_not_grow(self):
        n = sum(t.count("owner_skip") for _, t in _files())
        self.assertLessEqual(n, OWNER_SKIP_MAX, f"تجاوزات المالك زادت إلى {n}؛ كل تجاوز جديد بأمر مالك صريح وتعديل الرقم في الطلب نفسه")


if __name__ == "__main__":
    unittest.main()
