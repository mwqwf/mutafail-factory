# -*- coding: utf-8 -*-
"""جلب الفئات الجديدة من Freesound برخصة CC0 وحدها، بفحصٍ آليّ لكلّ مقطع (أمر المالك 2026-12-19).

لكلّ فئةٍ في `assets/sfx/search.json` ينقصها ملفّات: يبحث بالعبارات (فلتر CC0)، ولكلّ مرشّح:
  ١. يتحقّق من رخصة CC0 في صفحة الصوت نفسها (sfx_fetch.page_info) ومن مدّته.
  ٢. ينزّل المعاينة العامّة ويحوّلها إلى ogg opus أحادي 48kHz (30 ث حدّاً أقصى).
  ٣. يرفضه إن: كان نغمياً (tonal_gate)، أو سمع فيه المصنّف (PANNs/AudioSet) موسيقى أو آلة أو غناء ≥ 0.15،
     أو كلاماً ≥ 0.30، أو صوت امرأة ≥ 0.08، أو لم يسمع أحد الأصناف المتوقّعة ≥ 0.15.
  ٤. يقبله: يضيفه إلى curation.json وسطر رخصته إلى LICENSES.md.
ثم يُعاد قياس المكتبة (sfx_library.py build). ⛔ لا موسيقى ولا صوت امرأة، ولا ملفّ بلا رخصة.

    python3 tools/sfx_search.py [--only فئة ...]
"""
from __future__ import annotations

import argparse
import time
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfx_fetch  # noqa: E402
import sfx_sounds  # noqa: E402
import tonal_gate  # noqa: E402

SFX = sfx_fetch.SFX
MUSIC = ('Music', 'Musical instrument', 'Singing', 'Drum', 'Percussion', 'Orchestra', 'Choir', 'Synthesizer', 'Guitar',
         'Piano', 'Gong', 'Bell', 'Timpani', 'Drum kit', 'Bowed string instrument', 'Brass instrument', 'Flute',
         'Ambient music', 'Scary music', 'Background music', 'Theme music', 'Soundtrack music', 'Chant', 'Song',
         'Humming', 'Vocal music', 'A capella', 'Yodeling', 'Lullaby')  # الآهات بلا ترنّم (2026-12-21)
SPEECH = ('Speech', 'Conversation', 'Narration, monologue')
FEMALE = ('Female speech, woman speaking', 'Female singing', 'Girl', 'Woman', 'Baby cry, infant cry',
          'Child speech, kid speaking', 'Children shouting')
_SED = None


def classify(path: str) -> dict:
    """أعلى احتمالٍ لكلّ صنفٍ من AudioSet على المقطع كلّه."""
    global _SED
    import librosa
    import numpy as np
    from panns_inference import AudioTagging, labels
    if _SED is None:
        _SED = AudioTagging(checkpoint_path=None, device='cpu')
    y, _sr = librosa.load(path, sr=32000, mono=True)
    if len(y) < 32000:                     # ضربة دون ثلث ثانية تُسقط المصنّف كله (الشوط 51276791472)
        y = np.pad(y, (0, 32000 - len(y)))
    best = {}
    for i in range(0, max(1, len(y) - 32000 * 5 + 1), 32000 * 5):          # نوافذ 10 ث بخطوة 5
        clip, _emb = _SED.inference(y[None, i:i + 32000 * 10])
        for k, p in zip(labels, clip[0]):
            best[k] = max(best.get(k, 0.0), float(p))
    return best


def verdict(path: str, expect: list[str], sound: str = '', title: str = '') -> tuple[bool, str]:
    tonal, why = tonal_gate.verdict(path)
    if tonal:
        return False, 'نغمي: ' + why
    p = classify(path)
    m = max((p.get(k, 0) for k in MUSIC), default=0)
    if m >= 0.15:
        return False, 'موسيقى/آلة %.2f' % m
    sp = max((p.get(k, 0) for k in SPEECH), default=0)
    walla = sound == 'همهمة_جموع' and sfx_sounds.WALLA.search(title) and not sfx_sounds.VENUE.search(title)
    if sp >= 0.30 and not walla:
        return False, 'كلام %.2f' % sp
    fe = max((p.get(k, 0) for k in FEMALE), default=0)
    if fe >= 0.08:
        return False, 'صوت امرأة %.2f' % fe
    ex = max((p.get(k, 0) for k in expect), default=0)
    if ex < 0.15 and sfx_sounds.quiet_match(sound, title, p):
        return True, 'مقبول بعنوانه، ولا يُسمع فيه غيره (المتوقّع %.2f، موسيقى %.2f)' % (ex, m)
    if ex < 0.15:
        top = sorted(p.items(), key=lambda kv: -kv[1])[:3]
        return False, 'لا يُسمع المتوقّع (%.2f)؛ الأعلى: %s' % (ex, ', '.join('%s %.2f' % t for t in top))
    return True, 'مقبول (المتوقّع %.2f، موسيقى %.2f)' % (ex, m)


class _Report(list):
    """يطبع كل سطر فور حدوثه: شوط 2026-12-19 أُلغي عند 60 د بلا أي سطر مطبوع."""
    def append(self, line):
        print(line, flush=True)
        super().append(line)


def search_ids(q: str, page: int = 1, dur: tuple | None = None) -> list[int]:
    # مرشّح المدّة في البحث نفسه (2026-12-19): الشوط الأول أنفق دقائق في تنزيل معاينات طولها 27 دقيقة ثم رفضها بالمدّة
    f = 'license:%22Creative+Commons+0%22'
    if dur:
        f += '+duration:%%5B%g+TO+%g%%5D' % dur
    url = ('https://freesound.org/search/?q=%s&f=%s&s=Rating+desc&page=%d'
           % (urllib.parse.quote_plus(q), f, page))
    t = sfx_fetch.get(url).decode('utf-8', 'ignore')
    out = []
    for m in re.finditer(r'/people/[^/"]+/sounds/(\d+)/', t):
        sid = int(m.group(1))
        if sid not in out:
            out.append(sid)
    return out


def duration(path: str) -> float:
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', nargs='*')
    ap.add_argument('--first', nargs='*', default=[], help='فئات تُبحث أولاً (ما يحتاجه الفيلم الجاري)')
    ap.add_argument('--budget-min', type=float, default=0, help='سقف زمني بالدقائق؛ يُحفظ المقبول ويُنهى قبله')
    ap.add_argument('--tries', type=int, default=12, help='أقصى مرشحين يُفحصون لكل فئة')
    ap.add_argument('--shard', default='1/1', help='حصّة هذا الشوط من الفئات: 2/6 = الثانية من ستّ')
    a = ap.parse_args(argv)
    k, of = (int(x) for x in a.shard.split('/'))
    t0 = time.monotonic()
    out_of_time = lambda: a.budget_min and (time.monotonic() - t0) > a.budget_min * 60
    spec = json.load(open(os.path.join(SFX, 'search.json'), encoding='utf-8'))
    cur_p = os.path.join(SFX, 'curation.json')
    cur = json.load(open(cur_p, encoding='utf-8'))
    known = {int(e['id']) for e in cur['items']}
    lic_p = os.path.join(SFX, 'LICENSES.md')
    report = _Report()
    first = a.first or spec.get('first') or []
    only = a.only or spec.get('only') or list(spec['categories'])    # search.json: only لإكمال فئات بعينها في دقائق
    cats = sorted(((n, c) for n, c in spec['categories'].items() if n in only), key=lambda kv: first.index(kv[0]) if kv[0] in first else len(first))[k - 1::of]
    for cat, c in cats:
        if out_of_time():
            report.append('⏱ انتهى السقف الزمني (%s د) قبل %s؛ المقبول محفوظ' % (a.budget_min, cat)); break
        sound = c['sound']
        expect = c.get('expect') or list(sfx_sounds.SOUNDS[sound])
        measured = json.load(open(os.path.join(SFX, 'manifest.json'), encoding='utf-8'))['files']
        # المقبول وحده يُحسب: الممنوع كان يملأ العدد فلا يُبحث عن بديله
        have = sum(1 for f, e in sfx_sounds.table(SFX).items() if e.get('sound') == sound and not e.get('ban')
                   and os.path.exists(os.path.join(SFX, f)) and (measured.get(f) or {}).get('status') != 'reject')
        want = int(c.get('want', spec['want']))  # لكل فئة عددها (2026-12-21: الأرشيف الضخم)
        tried = 0
        for q in c['q']:
            if have >= want or tried >= a.tries or out_of_time():
                break
            try:
                ids = search_ids(q, dur=(c['min_s'], c['max_s']))
            except Exception as e:  # noqa: BLE001 — صفحة البحث تعذّرت: تُسجَّل وتُكمل الفئات الأخرى
                report.append('%s: تعذّر البحث «%s»: %s' % (cat, q, e)); continue
            for sid in ids:
                if have >= want or tried >= a.tries or out_of_time():
                    break
                if sid in known:
                    continue
                tried += 1
                known.add(sid)
                try:
                    info = sfx_fetch.page_info(sid)
                except Exception as e:  # noqa: BLE001
                    report.append('%s %d: تعذّرت الصفحة %s' % (cat, sid, e)); continue
                if not info['cc0'] or not info['preview']:
                    report.append('%s %d: ليس CC0' % (cat, sid)); continue
                if sfx_sounds.TITLE_BAN.search(info.get('title') or ''):
                    report.append('%s %d «%s»: عنوانٌ لا موضع له في فيلم تاريخي' % (cat, sid, info['title'])); continue
                nums = [int(m.group(1)) for m in (re.search(r'_(\d+)\.ogg$', x) for x in glob.glob(os.path.join(SFX, '%s_*.ogg' % cat))) if m]
                name = '%s_%d.ogg' % (cat, max(nums, default=0) + 1)
                dst = os.path.join(SFX, name)
                with tempfile.TemporaryDirectory() as td:
                    mp3 = os.path.join(td, 'p.mp3')
                    open(mp3, 'wb').write(sfx_fetch.get(info['preview']))
                    d0 = duration(mp3)
                    if not (c['min_s'] <= d0 <= c['max_s']):
                        report.append('%s %d: المدّة %.1f خارج الحدّ' % (cat, sid, d0)); continue
                    tmp = os.path.join(td, 'x.ogg')
                    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-t', '30', '-ac', '1', '-ar', '48000',
                                    '-c:a', 'libopus', '-b:a', '96k', tmp], check=True)
                    ok, why = verdict(tmp, expect, sound, info.get('title') or '')
                    report.append('%s %d «%s»: %s' % (cat, sid, info['title'], why))
                    if not ok:
                        continue
                    os.replace(tmp, dst)
                d = duration(dst)
                e = {'id': sid, 'category': cat, 'file': name, 'start': 0, 'dur': round(min(30.0, d), 1)}
                cur['items'].append(e)
                json.dump(cur, open(cur_p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
                lic = open(lic_p, encoding='utf-8').read().rstrip('\n') + '\n' + sfx_fetch.license_row(e, info, d) + '\n'
                open(lic_p, 'w', encoding='utf-8').write(lic)
                by = {'by': 'title'} if sound in sfx_sounds.TITLE_OK else {'by': 'walla'} if sound == 'همهمة_جموع' else {}
                sfx_sounds.tag(name, sound, SFX, **(dict(by, title=info['title']) if by else {}))
                have += 1
        report.append('— %s: %d من %d' % (cat, have, want))
    return 0


if __name__ == '__main__':
    sys.exit(main())
