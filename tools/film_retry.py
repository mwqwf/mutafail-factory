# -*- coding: utf-8 -*-
"""هل يُعاد شوط الفيلم الساقط من نفسه؟ (أمر المالك 2026-12-23)

عطل البنية يُعاد فورًا، ونفاد حصة الصوت يُعاد بعد تجددها، وخطأ المحتوى لا يُعاد: التكرار لا يصلحه.

    python tools/film_retry.py classify LOG [LOG...]      # يطبع now أو quota أو no
"""
from __future__ import annotations

import re
import sys

# ما يزول بالإعادة وحدها. تُفحص بعد أسباب المحتوى، فشوط فيه مانع محتوى لا يُعاد لأجل تحذير شبكة قديم في سجله
INFRA = re.compile(r"(HTTP 50[0-9]|HTTP/2 50[0-9]|status code: 50[0-9]|502 Bad Gateway|503 Service|Connection reset|Connection timed out|Could not resolve host|"
                   r"TLS handshake|unexpected EOF|early EOF|RPC failed|Read timed out|ReadTimeout|ConnectionError|Temporary failure|"
                   r"No space left on device|The runner has received a shutdown signal|lost communication with the server|"
                   r"The hosted runner|Unable to fetch some archives|Failed to download action|unable to access 'https://github.com|"
                   r"Could not install packages due to an OSError|HfHubHTTPError)", re.I)
QUOTA = re.compile(r"(✗ .*: nokeys|× nokeys|:nokeys\b|بعد تجدّد الحصّة)")
CONTENT = re.compile(r"(موانع الإطلاق: [1-9]|بوابة ما قبل الإنتاج: يُصلح|ورقة الإشارات: |فحوص التصدير المقدَّمة|بوّابة المقاطع منعت|لقطات حيّة بلا مقطع|"
                     r"مخالفةً بصريّة مانعة|AssertionError|Traceback \(most recent)")
TIME = re.compile(r"^\S+Z ", re.M)


def classify(log: str) -> str:
    # سطور السكربت نفسه تُطبع ملوّنة قبل تنفيذه، وفيها كلمات الأخطاء تعليقًا
    lines = [TIME.sub("", x) for x in log.splitlines() if "\x1b[36;1m" not in x and "[36;1m" not in x]
    tail = "\n".join(lines[-400:])
    if QUOTA.search(tail):
        return "quota"
    if INFRA.search(tail) and not CONTENT.search(tail):
        return "now"
    # خروج بلا أي سبب معروف قبل أول خطوة من خطوات المصنع (جلب الشيفرة، تهيئة بايثون): بنية
    if not CONTENT.search(tail) and len(lines) < 200 and "⛔" not in tail:
        return "now"
    return "no"


def main(argv=None) -> int:
    a = sys.argv[1:] if argv is None else argv
    if len(a) < 2 or a[0] != "classify":
        print(__doc__)
        return 2
    got = [classify(open(p, encoding="utf-8", errors="ignore").read()) for p in a[1:]]
    print("no" if "no" in got else "quota" if "quota" in got else "now")
    return 0


if __name__ == "__main__":
    sys.exit(main())
