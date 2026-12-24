# -*- coding: utf-8 -*-
"""يدمج ما قبلته أشواط البحث المتوازية (sfx-expand.yml) في المكتبة: الفئات موزّعة على الأشواط فلا يتكرّر اسم ملفّ.

    python3 tools/sfx_merge.py <مجلد فيه مجلد لكل شوط: *.ogg وsounds.json وcuration.json وLICENSES.md>
"""
from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path

SFX = Path(__file__).resolve().parents[1] / 'assets' / 'sfx'


def merge(parts: Path, sfx: Path = SFX) -> list[str]:
    rd = lambda p: json.loads(p.read_text(encoding='utf-8'))
    wr = lambda p, d: p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
    sounds, cur, lic = rd(sfx / 'sounds.json'), rd(sfx / 'curation.json'), (sfx / 'LICENSES.md').read_text(encoding='utf-8').rstrip('\n')
    ids, added = {int(e['id']) for e in cur['items']}, []
    for d in sorted(p for p in parts.iterdir() if p.is_dir()):
        s, c = rd(d / 'sounds.json')['files'], {e['file']: e for e in rd(d / 'curation.json')['items']}
        rows = {ln.split('|')[1].strip(): ln for ln in (d / 'LICENSES.md').read_text(encoding='utf-8').splitlines() if ln.startswith('| ') and '.ogg' in ln}
        for f in sorted(d.glob('*.ogg')):
            e = c.get(f.name)
            # بلا رخصةٍ أو معنى أو مصدرٍ لا يدخل، والمقطع الذي قبلته فئتان يدخل مرّةً واحدة
            if (sfx / f.name).exists() or not e or f.name not in rows or f.name not in s or int(e['id']) in ids:
                continue
            shutil.copy(f, sfx / f.name)
            sounds['files'][f.name] = s[f.name]
            cur['items'].append(e); ids.add(int(e['id']))
            lic += '\n' + rows[f.name]
            added.append(f.name)
    wr(sfx / 'sounds.json', sounds); wr(sfx / 'curation.json', cur)
    (sfx / 'LICENSES.md').write_text(lic + '\n', encoding='utf-8')
    return added


if __name__ == '__main__':
    got = merge(Path(sys.argv[1]))
    print('✓ أُضيف %d ملفاً: %s' % (len(got), ' '.join(got)))
