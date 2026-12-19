# -*- coding: utf-8 -*-
"""مفاتيح القنوات ومعرّفاتها لخانات التفويض (أمر المالك 2026-12-19: «تفويض القناتين أصلحه»).

لكلّ قناةٍ رمزُ تجديدٍ مختوم في خانتها token-<القناة>.* داخل الإصدار الخاصّ yt-oauth، فلا يُسقط تجديدُ قناةٍ الأخرى.
المصدر الوحيد للمعرّفات `production_review.CHANNELS`.

    python3 tools/yt_channel.py resolve <ملف.json>   # يقرأ الحقل "القناة" أو "channel" (إلزاميّ) ⇒ CH=… وCH_ID=…
    python3 tools/yt_channel.py env <مفتاح>           # CH=… وCH_ID=…
    python3 tools/yt_channel.py key <معرّف_القناة>    # المفتاح من المعرّف
    python3 tools/yt_channel.py publish <ملف_نشر.json>  # قناة ملفّ النشر: الحقل "channel"، أو hikayat لوسمٍ يبدأ بـhikayat-، وإلا history
"""
from __future__ import annotations

import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from production_review import CHANNELS  # noqa: E402


def env(key: str) -> str:
    if key not in CHANNELS:
        raise SystemExit('⛔ قناة مجهولة «%s» — المسموح: %s' % (key, ' '.join(sorted(CHANNELS))))
    return 'CH=%s\nCH_ID=%s' % (key, CHANNELS[key])


def resolve(path: str) -> str:
    d = json.load(io.open(path, encoding='utf-8'))
    key = d.get('القناة') or d.get('channel')
    if not key:
        raise SystemExit('⛔ %s بلا حقل "القناة" (history أو hikayat) — لكلّ قناةٍ تفويضها' % path)
    return env(key)


def key_of(cid: str) -> str:
    for k, v in CHANNELS.items():
        if v == cid:
            return k
    raise SystemExit('⛔ معرّف قناةٍ ليس من قنواتنا: ' + cid)


def publish_channel(path: str) -> str:
    d = json.load(io.open(path, encoding='utf-8'))
    key = d.get('channel') or ('hikayat' if str(d.get('release_tag', '')).startswith('hikayat-') else 'history')
    env(key)
    return key


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] == 'resolve':
        print(resolve(argv[1]))
    elif len(argv) == 2 and argv[0] == 'env':
        print(env(argv[1]))
    elif len(argv) == 2 and argv[0] == 'key':
        print(key_of(argv[1]))
    elif len(argv) == 2 and argv[0] == 'publish':
        print(publish_channel(argv[1]))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
