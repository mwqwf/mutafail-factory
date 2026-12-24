# -*- coding: utf-8 -*-
"""حارس تنوّع افتتاح المؤثّرات بين الأفلام (أمر المالك 2026-12-19: «لا تضعها بطريقةٍ توحي بقالب، مثلاً كلّ الأفلام مقدّمتها متشابهة»).

بصمة الافتتاح = تسلسل أحداث المؤثّرات التي تبدأ في أوّل OPEN_S ثانية من ورقة الإشارات (sfx_cues.json).
يفشل الفحص إذا:
  • تطابق التسلسل كلّه مع افتتاح أيٍّ من آخر WINDOW أفلام،
  • أو كان أوّل حدثٍ هو أوّل حدثٍ في الفيلم السابق مباشرة،
  • أو تطابقت مجموعة الأحداث (بلا ترتيب) مع أحد الفيلمين السابقين.
لا افتتاح مفروض: لا صمت ولا ضربة ولا غيرهما إلزاماً؛ المطلوب ألّا يتشابه.
السجلّ: ops/state/sfx_openings.json ({slug: {"events": [...], "date": "..."}}) بترتيب الإضافة.

    python3 tools/sfx_opening.py check  <proj> [--slug S]
    python3 tools/sfx_opening.py record <proj> --slug S      # بعد المونتاج الناجح
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfx_cues  # noqa: E402

LEDGER = os.path.join(os.path.dirname(HERE), 'ops', 'state', 'sfx_openings.json')
OPEN_S = 20.0
WINDOW = 5


def signature(proj: str) -> list[str]:
    blocks = json.load(open(os.path.join(proj, 'blocks.json'), encoding='utf-8'))
    sheet = json.load(open(os.path.join(proj, 'sfx_cues.json'), encoding='utf-8'))
    bt = sfx_cues.block_times(proj, blocks)
    by = {b['id']: b for b in blocks}
    timed = []
    for c in sheet.get('cues') or []:
        if c.get('event') not in sfx_cues.EVENTS or c.get('block') not in by:
            continue
        st, _en = sfx_cues.cue_window(c, bt, by)
        if st < OPEN_S:
            timed.append((st, c['event']))
    return [e for _t, e in sorted(timed)] or ['none']


def load() -> dict:
    return json.load(open(LEDGER, encoding='utf-8')) if os.path.exists(LEDGER) else {}


def errors(sig: list[str], ledger: dict, slug: str | None = None) -> list[str]:
    prev = [(k, v['events']) for k, v in ledger.items() if k != slug][-WINDOW:]
    errs = []
    for k, ev in prev:
        if ev == sig:
            errs.append('افتتاح المؤثّرات (%s) يطابق افتتاح «%s» حرفياً' % (' ← '.join(sig), k))
    if prev and prev[-1][1][0] == sig[0]:
        errs.append('أوّل مؤثّر «%s» هو أوّل مؤثّر الفيلم السابق «%s» — يُبدأ بغيره' % (sig[0], prev[-1][0]))
    for k, ev in prev[-2:]:
        if set(ev) == set(sig) and ev != sig:
            errs.append('أحداث الافتتاح نفسها التي في «%s» بترتيبٍ آخر' % k)
    return errs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=('check', 'record'))
    ap.add_argument('proj')
    ap.add_argument('--slug')
    a = ap.parse_args(argv)
    if not os.path.exists(os.path.join(a.proj, 'sfx_cues.json')):
        print('⛔ لا ورقة إشارات مؤثّرات (sfx_cues.json) — تُكتب مع السيناريو قبل أيّ توليد')
        return 1
    sig = signature(a.proj)
    led = load()
    errs = errors(sig, led, a.slug)
    for e in errs:
        print('⛔', e)
    if errs:
        return 1
    if a.cmd == 'record':
        if not a.slug:
            print('⛔ record يحتاج --slug'); return 2
        led[a.slug] = {'events': sig, 'date': dt.date.today().isoformat()}
        json.dump(led, open(LEDGER, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('✓ افتتاح المؤثّرات متمايز: %s' % ' ← '.join(sig))
    return 0


if __name__ == '__main__':
    sys.exit(main())
