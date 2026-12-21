# -*- coding: utf-8 -*-
"""بوّابة وصفة الأثر — قبل أيّ توليد (درس عمّورية 2026-12-21).

عمّورية لم تتجاوز نحو مئة مشاهدة في ساعاتها الأولى، وأفلامنا الناجحة تجاوزت عشرات الآلاف في المدّة نفسها. قيست تركيبة
الأفلام نفسها (ذات السلاسل 777 ألفاً، وجرجة 241 ألفاً، وأكيدر 199 ألفاً، والخندق 107 آلاف، والمفازة 83 ألفاً) فوُجد:
- **العنوان والمصغّرة:** كلّ ناجحٍ يسمّي بطلاً معروفاً ويُري إنساناً في مواجهة بانفعال ظاهر. مصغّرة عمّورية سورٌ بلا إنسان،
  وعنوانها بلا اسم بطل. ونحو 90٪ من مشاهدات الناجحة من التصفّح (الصفحة الرئيسة)، وهو يقوم على النقر.
- **الافتتاحية:** الناجحة تبدأ في قلب المشهد بفعلٍ واسم، وعمّورية بدأت بحكايةٍ معروفة ثمّ أعلنت منهجها («سنحفر في الكتب»).
- **الراوي:** الناجحة 73–82 كلمة في الدقيقة بوقفات، وعمّورية 99 بلا وقفات، وتوجيهها «فضوليّ حميم» و«سريع»
  لا «مهيب ثقيل» كالخندق.

ما يُفحص هنا يُفحص على النصّ والخطّة، فلا يوقف المونتاج بعد عملٍ طويل:
1. `hero` في titles.json (أو film_plan.json): اسم بطلٍ يظهر في العنوان الأول وفي أوّل ثلاث كتل.
2. لا كلام منهج أو كتب أو مصادر في أوّل ست كتل.
3. كلّ مصغّرة فيها إنسان، والأولى فيها مواجهة أو انفعال، ونصّها أربع كلمات على الأكثر.
4. توجيه الراوي: «مهيب/ثقيل» في نصف الكتل على الأقل، و«سريع» في 15٪ على الأكثر.

لا تفرض قالباً واحداً: البطل والعصر والبنية وتكوين المصغّرة تتغيّر من فيلم إلى فيلم (film_distinct_guard)،
والثابت هو ما أثبتت الأرقام أنه سبب الانتشار.

الاستعمال: python tools/formula_gate.py <مجلد_الحلقة>   ⇐ خروج 1 عند أيّ مخالفة
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

DIAC = re.compile(r'[\u064B-\u0652\u0670\u0640]')
OPEN_BLOCKS = 6
HERO_BLOCKS = 3
THUMB_WORDS = 4
GRAVE_MIN = 0.5
FAST_MAX = 0.15

META = {'كتاب', 'الكتاب', 'كتب', 'الكتب', 'كتابا', 'طبقة', 'طبقات', 'نحفر', 'سنحفر', 'المصادر', 'مصادر', 'المؤرخون',
        'المؤرخين', 'مؤرخ', 'رواية', 'الرواية', 'روايات', 'يحفظها', 'سنرى', 'سنعرف', 'سنكتشف', 'الفيلم', 'فيلمنا', 'حلقتنا'}
HUMAN_AR = {'رجل', 'رجال', 'فارس', 'فرسان', 'قائد', 'القائد', 'ملك', 'الملك', 'أمير', 'الأمير', 'جندي', 'جنود', 'محارب',
            'مقاتل', 'مقاتلون', 'بطل', 'شيخ', 'راهب', 'إمبراطور', 'الإمبراطور', 'سلطان', 'السلطان', 'خليفة', 'الخليفة',
            'دليل', 'الدليل', 'أسير', 'الأسير', 'حارس', 'خالد', 'علي', 'عمر', 'عمرو', 'هرمز', 'المعتصم', 'الفارس', 'الرجل'}
HUMAN_EN = re.compile(r'\b(man|men|rider|riders|horseman|warrior|warriors|soldier|soldiers|king|emperor|commander|general|knight|'
                      r'figure|champion|captive|guide|sultan|caliph|person|people|crowd)\b', re.I)
CLASH = re.compile(r'يواجه|مواجهة|مبارزة|يبارز|يصرخ|صارخ|غاضب|غضب|ذهول|مذهول|خوف|خائف|يتحدى|يشهر|سيف|رمح|يطارد|'
                   r'صدام|يقتحم|يهجم|\b(confront\w*|duel\w*|scream\w*|shout\w*|rage|fear\w*|charg\w*|sword\w*|clash\w*|face-?off|terrified|furious|defian\w*)\b', re.I)
GRAVE = re.compile(r'grave|epic|weight|weighty|solemn|majestic|deep and|commanding|مهيب|ثقيل|جليل', re.I)
FAST = re.compile(r'Pace:\s*(fast|quick|rapid|brisk and fast)', re.I)


def words(t: str) -> list:
    return re.findall(r'[\u0621-\u064A]+', DIAC.sub('', t or ''))


def _load(p: Path):
    try:
        return json.loads(p.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None


def check(root) -> list:
    root = Path(root)
    errs = []
    blocks = _load(root / 'blocks.json') or []
    titles = _load(root / 'titles.json') or {}
    plan = _load(root / 'film_plan.json') or {}
    thumbs = (_load(root / 'thumbs.json') or {}).get('thumbs', [])
    narr = [b for b in blocks if (b.get('role') or 'N') == 'N' and b.get('text')]

    hero = (titles.get('hero') or plan.get('hero') or '').strip()
    first_title = ((titles.get('pairs') or [{}])[0].get('title') or '')
    if not hero:
        errs.append('لا بطل مسمّى (hero في titles.json): كلّ أفلامنا التي انفجرت تسمّي بطلاً معروفاً في العنوان')
    else:
        h = ' '.join(words(hero))
        if h not in ' '.join(words(first_title)):
            errs.append('العنوان الأول لا يحمل اسم البطل «%s»' % hero)
        if h not in ' '.join(' '.join(words(b['text'])) for b in narr[:HERO_BLOCKS]):
            errs.append('البطل «%s» لا يظهر في أوّل %d كتل: الافتتاحية تبدأ به في قلب المشهد' % (hero, HERO_BLOCKS))

    meta = sorted({w for b in narr[:OPEN_BLOCKS] for w in words(b['text']) if w in META})
    if meta:
        errs.append('كلام منهج أو كتب في أوّل %d كتل (%s): الافتتاحية مشهدٌ لا إعلانُ طريقة' % (OPEN_BLOCKS, '، '.join(meta)))

    for i, t in enumerate(thumbs):
        # جمل النفي في الأمر («No woman… no Muslim face») ليست وصفاً لما في الصورة
        prompt = ' '.join(x for x in re.split(r'(?<=[.!])\s+', t.get('chatgpt_prompt', '') + ' ' + t.get('prompt', ''))
                          if not re.match(r'\s*(no|without|never|don\'t|do not)\b', x, re.I))
        desc = ' '.join([t.get('concept', ''), prompt])
        if not (HUMAN_EN.search(desc) or set(words(desc)) & HUMAN_AR):
            errs.append('المصغّرة %s بلا إنسان: الناجحة كلّها وجهٌ أو رجلٌ في مواجهة' % t.get('id', i))
        elif i == 0 and not CLASH.search(desc):
            errs.append('المصغّرة الأولى بلا مواجهة أو انفعال ظاهر')
        n = len(words(' '.join(t.get('text') or [])))
        if n > THUMB_WORDS:
            errs.append('نصّ المصغّرة %s %d كلمات (الحدّ %d)' % (t.get('id', i), n, THUMB_WORDS))

    if narr:
        dirs = [b.get('director') or b.get('style') or '' for b in narr]
        grave = sum(1 for d in dirs if GRAVE.search(d)) / len(dirs)
        fast = sum(1 for d in dirs if FAST.search(d)) / len(dirs)
        if grave < GRAVE_MIN:
            errs.append('توجيه الراوي مهيبٌ في %.0f٪ من الكتل فقط (الحدّ %.0f٪): الصوت غير مهيب' % (grave * 100, GRAVE_MIN * 100))
        if fast > FAST_MAX:
            errs.append('توجيه «سريع» في %.0f٪ من الكتل (الحدّ %.0f٪): الناجحة 73–82 كلمة في الدقيقة بوقفات' % (fast * 100, FAST_MAX * 100))
    return errs


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(__doc__)
        return 2
    errs = check(argv[0])
    for e in errs:
        print('⛔ ' + e)
    if not errs:
        print('✅ وصفة الأثر: البطل في العنوان والافتتاحية، ومصغّرات بإنسان ومواجهة، وراوٍ مهيب')
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main())
