# -*- coding: utf-8 -*-
"""محاذاة كتل السيناريو على صوت الفيلم المنشور نفسه — لنسخ فيسبوك من أفلام الأرشيف.

درس أجنادين 2026-12-21: المصدر المختوم يعطي أزمنةً تنتهي عند 607.5 ث والفيلم المنشور 573.8 ث، فلو
حُفرت الترجمة بها لانزاحت. فتُفرَّغ كلمات الفيلم بـfaster-whisper بأزمنتها، وتُطابَق كلمات الكتل عليها
بالتسلسل (difflib)، فيُؤخذ لكل كتلة زمنُ أوّل كلمةٍ وآخر كلمةٍ طابقتا، ويُقدَّر الباقي بالاستيفاء.
النصّ المحفور يبقى نصّ السيناريو المدقَّق، والتفريغ للأزمنة وحدها.

الاستعمال: python tools/fb_align.py <مجلد_المشروع>  (فيه blocks.json وfilm.mp4) ⇐ يكتب film_bt.json
"""
from __future__ import annotations

import difflib
import json
import os
import re
import sys

DIAC = re.compile(r'[\u064B-\u0652\u0670\u0640]')
MIN_MATCH = 0.5
NONW = re.compile(r'[^\u0621-\u064A0-9]+')


def norm(w: str) -> str:
    w = DIAC.sub('', w)
    w = w.translate(str.maketrans('أإآٱىة', 'اااايه'))
    w = NONW.sub('', w)
    if w.startswith('ال') and len(w) > 3:
        w = w[2:]
    return w


def tokens(text: str) -> list:
    return [t for t in (norm(w) for w in text.split()) if t]


def align(blocks: list, words: list, dur: float) -> dict:
    """blocks: [(id, نصّ)] · words: [(كلمة، بداية، نهاية)] ⇐ {id: [بداية، نهاية]}"""
    sw, owner = [], []
    for i, (_, text) in enumerate(blocks):
        for t in tokens(text):
            sw.append(t); owner.append(i)
    aw = [norm(w) for w, _, _ in words]
    first = [None] * len(blocks); last = [None] * len(blocks)
    sm = difflib.SequenceMatcher(None, sw, aw, autojunk=False)
    mb = sm.get_matching_blocks()
    ratio = sum(n for _, _, n in mb) / max(1, len(sw))
    if ratio < MIN_MATCH:
        # الصوت ليس هذا النصّ (مصدرٌ لفيلمٍ آخر أو نسخةٌ بعيدة): لا تُحفر ترجمةٌ منزاحة
        raise SystemExit('⛔ طابق التفريغُ %.0f٪ فقط من كلمات الكتل (الحدّ %.0f٪)' % (ratio * 100, MIN_MATCH * 100))
    print('🎯 طابق التفريغ %.0f٪ من كلمات الكتل' % (ratio * 100))
    for a, b, n in mb:
        for k in range(n):
            i = owner[a + k]; st, en = words[b + k][1], words[b + k][2]
            if first[i] is None or st < first[i]:
                first[i] = st
            if last[i] is None or en > last[i]:
                last[i] = en
    # ما لم يطابق: استيفاءٌ بين أقرب جارين بحسب عدد الكلمات
    n = len(blocks)
    for i in range(n):
        if first[i] is None:
            p = next((j for j in range(i - 1, -1, -1) if last[j] is not None), None)
            q = next((j for j in range(i + 1, n) if first[j] is not None), None)
            a = last[p] if p is not None else 0.0
            b = first[q] if q is not None else dur
            span = list(range((p + 1) if p is not None else 0, q if q is not None else n))
            tot = sum(max(1, len(tokens(blocks[j][1]))) for j in span) or 1
            t = a
            for j in span:
                d = (b - a) * max(1, len(tokens(blocks[j][1]))) / tot
                if first[j] is None:
                    first[j], last[j] = t, t + d
                t += d
    out, prev = {}, 0.0
    for i, (bid, _) in enumerate(blocks):
        a = max(first[i], prev); b = max(last[i], a + 0.5)
        out[bid] = [round(a, 3), round(min(b, dur), 3)]
        prev = b
    return out


def transcribe(film: str) -> list:
    from faster_whisper import WhisperModel
    m = WhisperModel(os.environ.get('FB_ALIGN_MODEL', 'small'), device='cpu', compute_type='int8', cpu_threads=4)
    segs, _ = m.transcribe(film, language='ar', word_timestamps=True, vad_filter=True, beam_size=1)
    return [(w.word, w.start, w.end) for s in segs for w in (s.words or [])]


def main(proj: str) -> None:
    import subprocess
    film = os.path.join(proj, 'film.mp4')
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', film]))
    blocks = [(b['id'], b['text']) for b in json.load(open(os.path.join(proj, 'blocks.json'), encoding='utf-8')) if b.get('text')]
    words = transcribe(film)
    bt = align(blocks, words, dur)
    hit = sum(1 for w in words if w)  # للسجلّ
    print('🎯 محاذاة %d كتلة على %d كلمة مفرَّغة؛ آخر كتلة تنتهي %.1f ث والفيلم %.1f ث' % (len(bt), hit, max(b for a, b in bt.values()), dur))
    json.dump(bt, open(os.path.join(proj, 'film_bt.json'), 'w', encoding='utf-8'), ensure_ascii=False)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    main(sys.argv[1])
