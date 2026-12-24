# -*- coding: utf-8 -*-
"""مشهد الخريطة الحيّة بمحرّك Remotion (أمر المالك 2026-12-19: «والأداة التي اقترحها الوكيل الآخر أيضاً أضفها»).

اختياريّ لكلّ لقطة: "map": {..., "engine": "remotion"}. وعند أيّ عطل (لا node، لا حزم، فشل التصيير) يرجع
mont_hybrid إلى tools/battlemap.py نفسه، فلا يتوقّف الفيلم.

⛔ لا يرسم صوراً: القاعدة والأسهم من كوديكس كما في battlemap. الجديد أنّ أسماء المواضع تُكتب بمحرّك المتصفّح
(تشكيلٌ واتجاهٌ صحيحان، ونابضٌ بإطار ذهبيّ)، وهو «نصٌّ مركَّب» مأذون فيه، ويمرّ بفحص text_gate كسائر النصوص.
الرخصة: مجانية للفرد وللشركة حتى 3 موظفين، مع الاستعمال التجاريّ (remotion-dev/remotion LICENSE.md).
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess as sp
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'remotion')
LOCAL_BROWSER = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'


def event_time(wt: list, word: str | None, default: float | None) -> float | None:
    """كـbattlemap.event_time بلا cv2: زمن الكلمة المنطوقة في اللقطة."""
    if not word:
        return default
    import kinetic
    return kinetic.find_word(wt, word, default if default is not None else 0.3)


def wanted(s: dict) -> bool:
    m = s.get('map')
    return isinstance(m, dict) and m.get('engine') == 'remotion'


def props(proj: str, s: dict, total: float, head: float = 0.0, wt: list | None = None) -> tuple[dict, list]:
    """(خصائص المشهد، [(مصدر، اسم في public)]). الأزمنة محلّية للمقطع: كلمة اللقطة + head."""
    spec, wt = s['map'], wt or []
    base = os.path.join(proj, 'images', s['file'])
    files = [(base, 'base_' + os.path.basename(base))]
    layers, arrows = [], 0
    for ly in spec.get('layers') or []:
        dflt = (0.3 + 0.8 * arrows) if ly.get('kind') == 'arrow' else 0.0
        arrows += ly.get('kind') == 'arrow'
        t0 = -10.0 if ly.get('shown') else event_time(wt, ly.get('word'), dflt)   # shown: رُسم في لقطة الخريطة السابقة
        name = 'L%d_%s' % (len(layers), os.path.basename(ly['file']))
        files.append((os.path.join(proj, ly['file']), name))
        tail = ly.get('tail') or [960, 540]
        dur = float(ly.get('dur', 1.5)) if ly.get('kind') == 'arrow' else 0.36
        layers.append({'file': name, 'tail': list(tail), 'start': round((t0 or 0.0) + head, 3), 'dur': dur})
    labels = []
    for lb in spec.get('labels') or []:
        t0 = -10.0 if lb.get('shown') else event_time(wt, lb.get('word'), None)
        labels.append({'text': lb['text'], 'x': lb['x'], 'y': lb['y'],
                       'start': round((t0 if t0 is not None else 0.4 + 0.5 * len(labels)) + head, 3)})
    return ({'base': files[0][1], 'layers': layers, 'labels': labels,
             'focus': list(spec.get('focus', [960, 540])), 'zoom': list(spec.get('zoom', [1.05, 1.25])),
             'seconds': round(total, 3)}, files)


def render(proj: str, s: dict, out: str, total: float, head: float = 0.0, wt: list | None = None) -> str:
    pr, files = props(proj, s, total, head, wt)
    pub = os.path.join(ROOT, 'public')
    os.makedirs(pub, exist_ok=True)
    for src, name in files:
        if not os.path.exists(src):
            raise FileNotFoundError(src)
        shutil.copyfile(src, os.path.join(pub, name))
    pj = os.path.join(ROOT, 'out', '%s.props.json' % s['id'])
    os.makedirs(os.path.dirname(pj), exist_ok=True)
    json.dump(pr, open(pj, 'w', encoding='utf-8'), ensure_ascii=False)
    frames = max(1, int(round(total * 25)))
    cmd = ['npx', 'remotion', 'render', 'src/index.ts', 'MapScene', os.path.abspath(out), '--props=' + pj,
           '--frames=0-%d' % (frames - 1), '--codec=h264', '--crf=18', '--log=error']
    br = os.environ.get('REMOTION_BROWSER') or (LOCAL_BROWSER if os.path.exists(LOCAL_BROWSER) else '')
    if br:
        cmd.append('--browser-executable=' + br)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    sp.run(cmd, cwd=ROOT, check=True, timeout=1800)
    return out


def render_or_fallback(proj, s, out, total, head=0.0, wt=None) -> str:
    """Remotion إن طُلب ونجح، وإلا battlemap — ويُطبع السبب، لا يُبتلع."""
    if wanted(s) and os.path.isdir(os.path.join(ROOT, 'node_modules')):
        try:
            return render(proj, s, out, total, head, wt)
        except Exception as e:  # noqa: BLE001 — الرجوع مقصود ويُسجَّل
            print('⚠️ remotion %s: %s — رجوعٌ إلى battlemap' % (s.get('id'), e), flush=True)
    elif wanted(s):
        print('⚠️ remotion %s: الحزم غير مثبّتة — رجوعٌ إلى battlemap' % s.get('id'), flush=True)
    import battlemap
    return battlemap.render(proj, s, out, total, head, wt)
