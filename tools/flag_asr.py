#!/usr/bin/env python3
"""تحكيم رايات الإصغاء آلياً بتفريغ مستقلّ (faster-whisper large-v3) داخل الشوط نفسه.

درس الهرمزان 2026-12-23: رُفعت 17 راية، ونصوص أكثرها مضطربة من نموذج الإصغاء نفسه، وكان التحكيم ينتظر جلسةً تُنزّل النموذج.
الأداة لا توقف الشوط ولا تعدّل نتيجة الإصغاء: تكتب proj/flag_asr.json وتطبع لكل راية ما سُمع والكلمات الناقصة والزائدة.

  python tools/flag_asr.py proj

الحكم: «مطابق» حين تطابق الكلمات المسموعة المكتوبة، و«يُراجَع» لما سواه. ولا يُسمع بهذا التفريغ شكلُ آخر الكلمة.
"""
from __future__ import annotations

import difflib
import json
import os
import re
import sys

MODEL = 'large-v3'
SWAP = str.maketrans({'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ٱ': 'ا', 'ى': 'ي', 'ة': 'ه', 'ؤ': 'و', 'ئ': 'ي'})


def words(text: str) -> list[str]:
    text = re.sub(r'[\u064b-\u065f\u0670\u0640]', '', text)
    text = re.sub(r'[^\u0621-\u064a ]', ' ', text).translate(SWAP)
    return [re.sub(r'ي$', 'ا', re.sub(r'وا$', 'و', w)) for w in text.split()]     # «لقوا/لقو» و«كسرى/كسرا» لفظٌ واحد


def compare(written: str, heard: str) -> dict:
    """الفروق كلمةً كلمة؛ والكلمات المتلاصقة أو المفصولة في الإملاء لا تُعدّ فرقاً."""
    a, b = words(written), words(heard)
    diffs = []
    for op, i, j, k, m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != 'equal' and ''.join(a[i:j]) != ''.join(b[k:m]):
            diffs.append({'written': ' '.join(a[i:j]), 'heard': ' '.join(b[k:m])})
    return {'match': bool(a) and not diffs, 'diffs': diffs}


def flagged(proj: str) -> list[str]:
    with open(os.path.join(proj, 'listen_results.json'), encoding='utf-8') as fh:
        res = json.load(fh)
    return sorted(k for k, v in res.items() if isinstance(v, dict) and v.get('ok') is False)


def transcriber():
    from faster_whisper import WhisperModel
    model = WhisperModel(MODEL, device='cpu', compute_type='int8', cpu_threads=4)

    def run(path: str) -> str:
        segs, _ = model.transcribe(path, language='ar', beam_size=5, condition_on_previous_text=False, temperature=0.0)
        return ' '.join(s.text.strip() for s in segs)
    return run


def main(proj: str, hear=None) -> dict:
    with open(os.path.join(proj, 'blocks.json'), encoding='utf-8') as fh:
        text = {b['id']: b['text'] for b in json.load(fh)}
    ids = [i for i in flagged(proj) if i in text and os.path.exists(os.path.join(proj, 'audio', i + '.wav'))]
    out = {}
    if ids:
        hear = hear or transcriber()
    for i in ids:
        heard = hear(os.path.join(proj, 'audio', i + '.wav'))
        out[i] = {'heard': heard, **compare(text[i], heard)}
        print(('✓ %s مطابق' if out[i]['match'] else '⚑ %s يُراجَع') % i,
              ' · '.join('«%s» ⇐ «%s»' % (d['written'], d['heard']) for d in out[i]['diffs']), flush=True)
    with open(os.path.join(proj, 'flag_asr.json'), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print('تحكيم الرايات: %d راية، المطابق %d' % (len(out), sum(v['match'] for v in out.values())))
    return out


if __name__ == '__main__':
    main(sys.argv[1])
