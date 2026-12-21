# -*- coding: utf-8 -*-
"""🔊 الأرشيف الاحترافي للمؤثّرات — أمر المالك 2026-12-21 («أضف مكتبة أو أرشيفاً ضخماً يغطّي جميع احتياجاتنا من المؤثّرات…
ومؤثّرات مهيبة أيضاً… وكلّ مؤثّر في مكانه المناسب»).

المصدر: أرشيف حزم Sonniss المجانية (GDC 2015–2026، أكثر من 200 غيغابايت، تسجيلات احترافية كاملة الجودة).
الرخصة: استعمال تجاري بلا نسب، ومنه يوتيوب المربح، و⛔ لا إعادة توزيع للملفات بذاتها
(https://sonniss.com/gdc-bundle-license/). لذلك لا يدخل أي ملف صوتي من الأرشيف هذا المستودع العام:
تُختار المقاطع في العدّاد وتُختم بالمفتاح العامّ (tools/seal.sh) وتُرفع إلى إصدار مسوّدة `sfx-pro` لا يراه إلا المالك،
ولا يفكّها إلا شوط المونتاج بالمفتاح الخاصّ. وفي المستودع فهرسها وحده (`assets/sfx/pro_index.json`).

الاختيار آليّ بثلاث طبقات، كلّها رافضة:
  ١. الاسم والمسار: فئة من مفردات المعارك والعصر (CATS)، ورفضٌ لكل ما يدلّ على موسيقى أو آلة أو صوت امرأة
     أو عصر حديث (BAN).
  ٢. tonal_gate: رفض كل مقطع نغميّ.
  ٣. مصنّف AudioSet (sfx_search.verdict): موسيقى أو آلة أو كلام أو صوت امرأة ⇒ رفض.

    python3 tools/sfx_pro.py select <مجلد_مفكوك> <مجلد_الخرج> --src <اسم_الحزمة> [--cap 40] [--no-classify]
    python3 tools/sfx_pro.py merge <مجلدات_الخرج...> --out <مجلد> [--cap 90]   # يوحّد ويقيس ويكتب pro_index.json
    python3 tools/sfx_pro.py sources                                            # روابط الحزم (لمصفوفة سير العمل)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'assets', 'sfx', 'pro_index.json')
SOURCES = os.path.join(ROOT, 'assets', 'sfx', 'pro_sources.json')

# الفئة ← (أنماط في المسار بأحرف صغيرة، نوع: spot قصير / bed فرش، أدنى مدة، أقصى مدة تُحفظ)
# الترتيب مهم: أول فئة تطابق تأخذ الملف (الأخصّ قبل الأعمّ).
CATS: list[tuple[str, str, str, float, float]] = [
    ('boom',       r'(sub ?drop|low ?boom|cinematic (hit|boom|impact)|trailer (hit|boom|impact)|\bboom|deep (hit|impact)|dsgn ?boom)', 'spot', 0.4, 12),
    ('impact',     r'(\bimpact|\bslam\b|\bthud|heavy hit|body ?fall|punch|\bhits?\b)', 'spot', 0.2, 8),
    ('whoosh',     r'(whoosh|swoosh|swish|\bwhsh|swipe|whip ?by)', 'spot', 0.2, 6),
    ('rumble',     r'(rumble|earthquake|tremor|quake|low ?end ?roll)', 'bed', 2, 40),
    ('sworddraw',  r'(unsheath|sheath|sword (draw|out|pull)|draw(ing)? (a )?sword|blade draw)', 'spot', 0.3, 5),
    ('swords',     r'(sword|blade|sabre|saber|katana|scimitar|\bclash|metal (clang|scrape)|weapon.*(clang|clash))', 'spot', 0.2, 8),
    ('shield',     r'(shield)', 'spot', 0.2, 6),
    ('armor',      r'(chain ?mail|chainmail|armou?r|mail shirt|plate rattle)', 'spot', 0.3, 10),
    ('spear',      r'(spear|lance|\bpike\b|javelin|halberd)', 'spot', 0.2, 6),
    ('bowstring',  r'(bow ?string|bow (release|draw|shot)|longbow|crossbow)', 'spot', 0.2, 5),
    ('arrows',     r'(arrow|volley)', 'spot', 0.2, 8),
    ('catapult',   r'(catapult|trebuchet|ballista|siege engine|mangonel)', 'spot', 0.5, 12),
    ('ram',        r'(battering ?ram|\bram (hit|impact)|door ?ram)', 'spot', 0.5, 10),
    ('horsesnort', r'(neigh|whinny|snort|horse (breath|blow|vocal))', 'spot', 0.3, 8),
    ('horses',     r'(gallop|horse.*(run|charge|canter|trot)|cavalry|horses?\b.*(group|herd))', 'bed', 2, 40),
    ('hooves',     r'(hoof|hooves|horse.*(walk|step)|horse)', 'spot', 0.5, 15),
    ('camels',     r'(camel|dromedary)', 'spot', 1, 20),
    ('battle',     r'(battle|melee|combat|skirmish|war ?(ambience|amb|scene)|fight(ing)? (crowd|group|army))', 'bed', 3, 45),
    ('crowd',      r'(war ?cry|battle ?cry|army|soldiers?|troops|warriors?|men (shout|yell|cheer|roar)|crowd (shout|roar|angry|riot|murmur|walla)|walla|\bmob\b|horde)', 'bed', 2, 40),
    ('marching',   r'(march(ing)?|troop.*(walk|step)|footsteps? (group|army|crowd))', 'bed', 3, 40),
    ('footsteps',  r'(footstep|\bsteps?\b|\bwalk(ing)?\b.*(sand|dirt|gravel|stone|grass|mud)|\bfs\b)', 'spot', 1, 20),
    ('debris',     r'(debris|rubble|crumble|stone (fall|drop|impact)|rock (fall|slide|drop|impact)|rocks|gravel (fall|pour))', 'spot', 0.5, 12),
    ('collapse',   r'(collapse|destruction|demolish|wall (break|fall)|tower fall|building (fall|break))', 'spot', 1, 15),
    ('gate',       r'(\bgate\b|castle door|wood(en)? door|heavy door|portcullis|drawbridge|door (slam|creak|open|close))', 'spot', 0.5, 10),
    ('chains',     r'(\bchains?\b|shackle|manacle|fetter)', 'spot', 0.3, 10),
    ('torch',      r'(torch)', 'bed', 2, 40),
    ('fire',       r'(campfire|bonfire|fire ?place|\bfire\b|flame|burn(ing)?|blaze|ember)', 'bed', 2, 45),
    ('thunder',    r'(thunder|lightning)', 'spot', 2, 30),
    ('rain',       r'(\brain\b|drizzle|downpour)', 'bed', 4, 45),
    ('sandstorm',  r'(sand ?storm|dust ?storm|blowing sand|sand.*wind)', 'bed', 4, 45),
    ('wind',       r'(\bwind\b|gust|howl(ing)? wind|desert (amb|wind|air)|\bwnd\b|breeze)', 'bed', 4, 45),
    ('sea',        r'(\bsea\b|ocean|wave|surf\b|shore)', 'bed', 4, 45),
    ('river',      r'(river|stream|creek|brook|waterfall|water (flow|run))', 'bed', 4, 45),
    ('night',      r'(cricket|night (amb|insect)|nocturnal|cicada)', 'bed', 4, 45),
    ('eagle',      r'(eagle|hawk|falcon|vulture)', 'spot', 0.5, 10),
    ('raven',      r'(raven|crow\b|crows\b)', 'spot', 0.5, 10),
    ('birds',      r'(birds?\b|songbird|dawn chorus)', 'bed', 3, 40),
    ('dogs',       r'(\bdogs?\b|jackal|wolf|wolves|hyena)', 'spot', 0.5, 15),
    ('tent',       r'(tent|canvas)', 'spot', 0.5, 15),
    ('banner',     r'(flag|banner|sail flap)', 'bed', 2, 30),
    ('cloth',      r'(cloth|fabric|robe|garment|linen)', 'spot', 0.3, 10),
    ('leather',    r'(leather|saddle|strap)', 'spot', 0.3, 10),
    ('page',       r'(page|paper|parchment|book|scroll)', 'spot', 0.3, 8),
    ('quill',      r'(quill|writing|scribble)', 'spot', 0.5, 15),
    ('heartbeat',  r'(heart ?beat|heartbeat|pulse)', 'spot', 1, 20),
    ('breath',     r'(breath|breathing|pant|exhale|inhale)', 'spot', 0.5, 10),
    ('desert',     r'(desert|dunes?|wilderness|canyon|valley|plain|steppe|cave)', 'bed', 6, 45),
]

# ⛔ ما يُرفض بالاسم قبل أي سماع: موسيقى وآلات، وصوت امرأة وطفل، وعصر حديث، وخيال علمي ورعب.
BAN = re.compile(
    # ⚠ 2026-12-21: كانت المقاطع بلا حدود كلمة فترفض أسماء سليمة كثيرة: sing في passing/closing/crossing/rising،
    # وstring في bow string، وengine في siege engine، وmech في mechanism، وcity في velocity، وtrain في strain…
    # فلم يخرج من الجزء الأول من GDC 2026 (1.3 غ.ب) إلا 17 مرشحاً. وكان sci-?fi لا يطابق «sci fi» بعد استبدال الشرطة.
    r'(music|musical|melod|\btonal\b|\bdrones?\b|\bpads?\b|synth|\brisers?\b|stinger|braam|choir|chant|'
    r'\bsing(s|ing|er|ers)?\b|\bsongs?\b|(?<!horse )vocal|\bvoices?\b|\bvox\b|'
    r'female|woman|women|\bgirls?\b|\blady\b|\bchild|\bkids?\b|\bbab(y|ies)\b|infant|laugh|giggle|scream(ing)? (female|woman|girl)|'
    r'\bguns?\b|gunshot|rifle|pistol|shotgun|bullet|shell casing|cannon|musket|machine ?gun|'
    r'\bcars?\b|vehicle|(?<!siege )\bengines?\b|\bmotor|\btrucks?\b|\bplanes?\b|aircraft|\bjets?\b|helicopter|\btrains?\b|\btrams?\b|\bbus\b|subway|traffic|'
    r'electric|electronic|laser|sci ?fi|robot|\bmechs?\b|\bmecha\b|computer|\bui\b|interface|\bphones?\b|beep|alarm|siren|\bradio|'
    r'explosion|explode|grenade|\bbombs?\b|firework|missile|rocket|glass|keyboard|\bmouse\b|zipper|plastic|cartoon|'
    r'magic|spell|fantasy|zombie|monster|creature|dragon|alien|horror|haunt|witch|wizard|scientist|\blab\b|ghost|demon|'
    r'toilet|kitchen|office|christmas|'
    r'stadium|applause|cheer(ing)? (sport|stadium)|\bsports?\b|\bcity\b|\burban\b|\bstreets?\b|\bparty\b|\bbar\b|\bpub\b|restaurant|'
    r'\bbells?\b|\bgong|\bdrums?\b|drumming|guitar|piano|(?<!bow )\bstrings?\b|violin|cello|\bhorns?\b|brass|trumpet|flute|whistle|clock|\bticks?\b|ticking|'
    r'chainsaw|power ?tool|\bdrill|modern|metal pipe|dumpster|elevator|air ?con|\bfans?\b|printer|television|\btv\b)', re.I)


AUDIO_EXT = ('.wav', '.aif', '.aiff', '.flac')


def categorize(path: str) -> str | None:
    """الفئة من المسار، أو None إن رُفض بالاسم أو لم يطابق شيئاً."""
    p = path.replace('\\', '/').lower()
    p = re.sub(r'[_\-.]+', ' ', p)
    if BAN.search(p):
        return None
    name = p.rsplit('/', 1)[-1]
    # اسم الملف أولاً (أدقّ)، ثم المسار كاملاً (اسم المكتبة)
    for hay in (name, p):
        for cat, rx, *_ in CATS:
            if re.search(rx, hay):
                return cat
    return None


def spec(cat: str) -> tuple[str, float, float]:
    for c, _rx, kind, lo, hi in CATS:
        if c == cat:
            return kind, lo, hi
    raise KeyError(cat)


def duration(path: str) -> float:
    try:
        return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                                    capture_output=True, text=True, timeout=60).stdout.strip())
    except (ValueError, subprocess.TimeoutExpired):
        return 0.0


def encode(src: str, dst: str, keep_s: float) -> bool:
    """أحادي 48 كيلوهرتز opus 96k، أول keep_s ثانية، بتلاشٍ خفيف في الآخر إن قُصّ."""
    d = duration(src)
    t = min(d, keep_s)
    af = 'aresample=48000'
    if d > keep_s:
        af += ',afade=t=out:st=%.2f:d=1.0' % max(0.0, t - 1.0)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-t', '%.2f' % t, '-ac', '1', '-af', af,
                        '-c:a', 'libopus', '-b:a', '96k', dst], capture_output=True, timeout=300)
    return r.returncode == 0 and os.path.exists(dst) and os.path.getsize(dst) > 1000


def cmd_select(a) -> int:
    sys.path.insert(0, HERE)
    import tonal_gate
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    cand: dict[str, list[tuple[str, str]]] = {}
    for dp, _dn, fn in os.walk(a.root):
        for f in fn:
            if not f.lower().endswith(AUDIO_EXT):
                continue
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, a.root)
            cat = categorize(rel)
            if cat:
                cand.setdefault(cat, []).append((full, rel))
    print('مرشّحون بالاسم: %d في %d فئة' % (sum(map(len, cand.values())), len(cand)), flush=True)
    idx, rej = {}, {}
    for cat, items in sorted(cand.items()):
        kind, lo, hi = spec(cat)
        # تنوّع: ترتيب حتميّ بالبصمة لا بالاسم، فلا تُؤخذ أول مكتبة وحدها
        items.sort(key=lambda x: hashlib.sha1(x[1].encode()).hexdigest())
        got = 0
        for full, rel in items:
            if got >= a.cap:
                break
            d = duration(full)
            if d < lo:
                rej[rel] = 'قصير %.1f' % d; continue
            h = hashlib.sha1(('%s|%s' % (a.src, rel)).encode()).hexdigest()[:10]
            name = '%s_p%s.ogg' % (cat, h)
            dst = os.path.join(out, name)
            if not encode(full, dst, hi):
                rej[rel] = 'ترميز'; continue
            tonal, why = tonal_gate.verdict(dst)
            if tonal:
                rej[rel] = 'نغمي: ' + why; os.remove(dst); continue
            if not a.no_classify:
                import sfx_search
                ok, why = sfx_search.verdict(dst, [])
                if not ok and not why.startswith('لا يُسمع المتوقّع'):
                    rej[rel] = why; os.remove(dst); continue
            idx[name] = {'category': cat, 'kind': kind, 'dur': round(min(d, hi), 2), 'src': a.src, 'orig': rel,
                         'license': 'Sonniss GDC bundle (royalty-free, no redistribution)'}
            got += 1
            print('  ✓ %-11s %s' % (cat, rel[-80:]), flush=True)
    json.dump({'files': idx, 'rejected': rej}, open(os.path.join(out, 'select.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('مقبول %d · مرفوض %d' % (len(idx), len(rej)))
    return 0


def cmd_merge(a) -> int:
    sys.path.insert(0, HERE)
    import shutil
    import sfx_library
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    allf: dict[str, dict] = {}
    for d in a.dirs:
        p = os.path.join(d, 'select.json')
        if not os.path.exists(p):
            continue
        for name, m in json.load(open(p, encoding='utf-8'))['files'].items():
            if os.path.exists(os.path.join(d, name)):
                allf[name] = dict(m, _dir=d)
    by: dict[str, list[str]] = {}
    for name, m in allf.items():
        by.setdefault(m['category'], []).append(name)
    idx = {}
    for cat, names in sorted(by.items()):
        names.sort(key=lambda n: hashlib.sha1(n.encode()).hexdigest())
        for n in names[:a.cap]:
            m = allf[n]
            shutil.copy(os.path.join(m.pop('_dir'), n), os.path.join(out, n))
            try:
                meas = sfx_library.measure(os.path.join(out, n))
            except Exception as e:  # noqa: BLE001 — مقطع لا يُقاس لا يدخل
                print('  ✗ قياس %s: %s' % (n, e)); os.remove(os.path.join(out, n)); continue
            idx[n] = dict(m, **{k: meas[k] for k in ('lufs', 'peak_dbfs', 'harsh_2_6k', 'status', 'eq', 'gain_db') if k in meas})
    counts = {}
    for m in idx.values():
        counts[m['category']] = counts.get(m['category'], 0) + 1
    doc = {'note': 'فهرس الأرشيف الاحترافي (Sonniss GDC). الملفات مختومة في إصدار sfx-pro، لا في المستودع (رخصة بلا إعادة توزيع).',
           'counts': dict(sorted(counts.items())), 'files': idx}
    json.dump(doc, open(os.path.join(out, 'pro_index.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('الأرشيف: %d مقطعاً في %d فئة' % (len(idx), len(counts)))
    for c, n in sorted(counts.items()):
        print('  %-11s %d' % (c, n))
    return 0


def cmd_sources(_a) -> int:
    print(json.dumps(json.load(open(SOURCES, encoding='utf-8'))['zips']))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('select'); s.add_argument('root'); s.add_argument('out'); s.add_argument('--src', required=True)
    s.add_argument('--cap', type=int, default=40); s.add_argument('--no-classify', action='store_true')
    m = sub.add_parser('merge'); m.add_argument('dirs', nargs='+'); m.add_argument('--out', required=True)
    m.add_argument('--cap', type=int, default=90)
    sub.add_parser('sources')
    a = ap.parse_args(argv)
    return {'select': cmd_select, 'merge': cmd_merge, 'sources': cmd_sources}[a.cmd](a)


if __name__ == '__main__':
    sys.exit(main())
