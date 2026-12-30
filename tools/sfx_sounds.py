# -*- coding: utf-8 -*-
"""معنى كلّ ملفّ مؤثّر: ما الذي يُسمع فيه فعلاً (أمر المالك 2026-12-23: «خطأ المؤثر في غير مكانه تكرر في خيبر»).

ما كان: الورقة تسمّي حدثاً عامّاً (crowd)، والمصيِّر يأخذ أيّ ملفّ من صنفه. فسُمع في خيبر صراخ رجال تحت همس الليل،
وصهيل شيطاني لفارس يلحق بالجيش، وموج بحر لريح الصحراء، وباب غرفة لحصن. والمراجعة قرأت اسم الحدث لا ما في الملفّ.

ما صار:
  • `assets/sfx/sounds.json` فيه لكلّ ملفّ صوته الواحد المسمّى (`sound`) أو سبب منعه (`ban`). ما لا سطر له لا يدخل فيلماً.
  • SOUNDS أدناه قاموس الأصوات، ولكلّ صوتٍ ما يجب أن يسمعه المصنّف الآليّ فيه.
  • EVENT_SOUNDS يربط كلّ حدثٍ بأصواته الجائزة؛ والحدث الذي له أكثر من صوت تختار له الورقة صوتاً بالاسم (`sound`).
  • `hear` يُسمع المكتبة كلّها للمصنّف في سير sfx-expand ويمنع ما خالف سمعُه اسمَه، فلا يعتمد المعنى على العنوان وحده.

    python3 tools/sfx_sounds.py check            # كلّ ملفّ له صوت أو سبب منع، وكلّ صوتٍ في القاموس
    python3 tools/sfx_sounds.py list [حدث]       # الأصوات المتاحة وعدد ملفّاتها (يُقرأ عند كتابة الورقة)
    python3 tools/sfx_sounds.py hear             # يحتاج panns-inference؛ يكتب heard.json ويمنع المخالف
"""
from __future__ import annotations

import functools
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SFX_DIR = os.path.join(os.path.dirname(HERE), 'assets', 'sfx')

_HORSE = ('Horse', 'Clip-clop', 'Neigh, whinny', 'Snort', 'Animal')
_WALK = ('Walk, footsteps', 'Shuffle', 'Run', 'Crunch', 'Rustle')
_METAL = ('Clang', 'Chink, clink', 'Clatter', 'Ding', 'Jingle, tinkle', 'Scrape', 'Tools', 'Cutlery, silverware', 'Metal', 'Sword')
_WIND = ('Wind', 'Wind noise (microphone)', 'Howl', 'Rustling leaves', 'Rustle')
_WATER = ('Water', 'Stream', 'Splash, splatter', 'Waves, surf', 'Ocean', 'Gurgling', 'Pour', 'Drip', 'Trickle, dribble', 'Waterfall',
          'Liquid', 'Slosh', 'Boat, Water vehicle')
_THUD = ('Thump, thud', 'Knock', 'Bang', 'Wood', 'Door', 'Slam', 'Smash, crash', 'Thunk', 'Crushing', 'Breaking', 'Tap', 'Slap, smack',
         'Whack, thwack', 'Boom', 'Explosion', 'Crack')
_PEOPLE = ('Crowd', 'Shout', 'Battle cry', 'Yell', 'Hubbub, speech noise, speech babble', 'Chatter', 'Cheering', 'Speech')
_BIRD = ('Bird', 'Bird vocalization, bird call, bird song', 'Chirp, tweet', 'Crow', 'Caw', 'Squawk')
_ROCK = ('Rattle', 'Crushing', 'Smash, crash', 'Scrape', 'Rustle', 'Crack', 'Breaking', 'Thunk', 'Rumble', 'Crunch', 'Clatter', 'Walk, footsteps')
_AIR = ('Whoosh, swoosh, swish', 'Wind', 'Whip', 'Arrow', 'Wind noise (microphone)')
_DEEP = ('Boom', 'Explosion', 'Thunder', 'Rumble', 'Thump, thud', 'Whoosh, swoosh, swish', 'Thunderstorm', 'Wind')
_INSECT = ('Insect', 'Cricket', 'Animal', 'Frog', 'Wild animals', 'Outside, rural or natural')

# الصوت ⇒ ما يجب أن يسمعه المصنّف (AudioSet) في ملفّه
SOUNDS = {
    # خيل
    'عدو_خيل': _HORSE, 'خبب': _HORSE, 'خيل_عابرة': _HORSE, 'صهيل': ('Neigh, whinny', 'Horse', 'Animal'), 'نخير_خيل': ('Snort', 'Horse', 'Animal'),
    # سلاح
    'صليل': _METAL, 'احتكاك_نصال': _METAL, 'استلال': _METAL + _AIR, 'التحام': _METAL + _PEOPLE, 'سهم_عابر': _AIR, 'رشقة_سهام': _AIR,
    'وقع_سهم': _THUD + _AIR, 'وتر_قوس': _AIR + ('Bow and arrow', 'Twang', 'Thunk'), 'ضربة_ترس': _THUD + _METAL, 'قعقعة_دروع': _METAL + ('Rattle',),
    'رمح': _AIR + _THUD, 'منجنيق': _THUD + _AIR + ('Creak',), 'لكم_جسد': _THUD, 'سقوط_جسد': _THUD,
    # ناس
    'صياح_رجال': _PEOPLE, 'همهمة_جموع': _PEOPLE, 'مسير_جماعة': _WALK + ('Crowd',), 'خطو_رمل': _WALK, 'خطو_حصى': _WALK, 'خطو_حجر': _WALK,
    'لهاث': ('Breathing', 'Gasp', 'Pant', 'Sigh'), 'تنهد': ('Sigh', 'Breathing', 'Gasp'), 'أنين': ('Groan', 'Grunt', 'Whimper', 'Breathing', 'Screaming'),
    'نشيج': ('Crying, sobbing', 'Whimper', 'Sigh'),
    # بناء وأدوات
    'باب_خشب': ('Door', 'Creak', 'Squeak', 'Slam', 'Wood', 'Knock'), 'بوابة_حصن': ('Door', 'Creak', 'Squeak', 'Slam', 'Wood', 'Rumble', 'Clang', 'Scrape', 'Thump, thud'),
    'دك_باب': _THUD, 'انهيار_صخر': _ROCK, 'حصى_متساقط': _ROCK, 'ارتطام_حجر': _THUD + _ROCK, 'ارتطام_خشب': _THUD, 'سلاسل': _METAL + ('Rattle',),
    'رحى': _ROCK + ('Grind', 'Rub', 'Machine'), 'حبل_مشدود': ('Creak', 'Squeak', 'Rustle', 'Rub', 'Rope'), 'حفر_تراب': _ROCK + ('Shovel', 'Scratch'),
    'جلد_سرج': ('Creak', 'Rustle', 'Squeak', 'Rub', 'Crumpling, crinkling'), 'خفق_راية': ('Flap', 'Rustle', 'Wind', 'Wind noise (microphone)', 'Whip'),
    'خفق_خيمة': ('Flap', 'Rustle', 'Wind', 'Wind noise (microphone)'), 'حفيف_ثوب': ('Rustle', 'Flap', 'Rub', 'Crumpling, crinkling', 'Zipper (clothing)'),
    'تقليب_صفحات': ('Rustle', 'Crumpling, crinkling', 'Tearing', 'Writing', 'Paper'), 'كتابة_ريشة': ('Writing', 'Scratch', 'Rub', 'Rustle', 'Scrape'),
    # ماء
    'موج': _WATER + ('Wind',), 'جريان_نهر': _WATER + ('Rain',), 'سباحة': _WATER, 'خوض_ماء': _WATER + _WALK, 'قطرات_نفق': _WATER + ('Echo', 'Reverberation'),
    'غمر_تحت_الماء': _WATER + ('Rumble', 'Whale vocalization', 'Hum'),
    # جوّ
    'ريح_صحراء': _WIND, 'ريح_قوية': _WIND, 'ريح_خفيفة': _WIND, 'عاصفة_رمل': _WIND, 'مطر': ('Rain', 'Raindrop', 'Rain on surface', 'Water', 'Thunderstorm'),
    'رعد_بعيد': ('Thunder', 'Thunderstorm', 'Rumble', 'Rain'), 'رعد_قريب': ('Thunder', 'Thunderstorm', 'Rumble', 'Rain'),
    'ليل_صراصير': _INSECT, 'ليل_بري': _INSECT + _WIND + _BIRD, 'نار_موقدة': ('Fire', 'Crackle', 'Rain', 'Burst, pop'), 'نار_عظيمة': ('Fire', 'Crackle', 'Rumble', 'Wind'),
    'عصافير_فجر': _BIRD, 'صيحة_جارح': _BIRD + ('Hawk', 'Eagle', 'Animal'), 'نعيق': _BIRD, 'نباح_بعيد': ('Dog', 'Bark', 'Bow-wow', 'Animal'),
    'رغاء_إبل': ('Animal', 'Livestock, farm animals, working animals', 'Groan', 'Roar', 'Cattle, bovinae', 'Moo', 'Goat', 'Sheep', 'Growling'), 'فيلة': ('Animal', 'Roar', 'Trumpet', 'Wild animals'),
    # ريلز القصص (2026-12-24): زئير خافت وهمهمة، وخفق جناح طائر ينطلق
    'زمجرة_أسد': ('Roar', 'Growling', 'Roaring cats (lions, tigers)', 'Animal', 'Wild animals'),
    'رفرفة_طائر': ('Bird flight, flapping wings', 'Bird', 'Pigeon, dove', 'Flap', 'Animal'),
    'زمجرة_ذئب': ('Growling', 'Canidae, dogs, wolves', 'Animal', 'Dog', 'Domestic animals, pets', 'Wild animals'),
    'عواء_ذئب': ('Howl', 'Canidae, dogs, wolves', 'Animal', 'Dog', 'Wild animals'),
    'ثغاء_غنم': ('Sheep', 'Bleat', 'Goat', 'Livestock, farm animals, working animals', 'Animal'),
    'صرير_سفينة': ('Creak', 'Squeak', 'Wood', 'Boat, Water vehicle', 'Rub', 'Door'),
    # ريلز لحظات (2026-12-26): سرب زنابير
    'أزيز_سرب': ('Bee, wasp, etc.', 'Buzz', 'Insect', 'Fly, housefly', 'Mosquito'),
    # مهيب
    'دوي': _DEEP, 'هبة_ودوي': _DEEP, 'ارتطام_عميق': _DEEP + _THUD, 'هدير_أرض': _DEEP, 'حفيف_سريع': _AIR,
    'نبض': ('Heart sounds, heartbeat', 'Heart murmur', 'Throbbing', 'Thump, thud'),
}

# الحدث في الورقة ⇒ أصواته الجائزة. أكثر من صوت ⇒ تسمّيه الورقة.
EVENT_SOUNDS = {
    'hooves': ('خبب', 'عدو_خيل', 'خيل_عابرة'), 'gallop': ('عدو_خيل',), 'neigh': ('صهيل',), 'horse_snort': ('نخير_خيل',),
    'sword_clash': ('صليل', 'احتكاك_نصال'), 'battle': ('التحام',), 'sword_draw': ('استلال',), 'arrows': ('سهم_عابر', 'رشقة_سهام', 'وقع_سهم'),
    'bowstring': ('وتر_قوس',), 'shield': ('ضربة_ترس',), 'armor': ('قعقعة_دروع',), 'spear': ('رمح',), 'catapult': ('منجنيق',),
    'impact': ('ارتطام_عميق', 'لكم_جسد', 'سقوط_جسد', 'ارتطام_حجر', 'ارتطام_خشب'), 'ram': ('دك_باب',),
    'crowd': ('صياح_رجال', 'همهمة_جموع'), 'marching': ('مسير_جماعة',), 'footsteps': ('خطو_رمل', 'خطو_حصى', 'خطو_حجر'),
    'breath': ('لهاث',), 'sigh': ('تنهد',), 'groan': ('أنين',), 'sob': ('نشيج',),
    'gate': ('بوابة_حصن', 'باب_خشب'), 'collapse': ('انهيار_صخر',), 'debris': ('حصى_متساقط',), 'chains': ('سلاسل',),
    'millstone': ('رحى',), 'rope': ('حبل_مشدود',), 'digging': ('حفر_تراب',),
    'leather': ('جلد_سرج',), 'banner': ('خفق_راية',), 'tent': ('خفق_خيمة',), 'cloth': ('حفيف_ثوب',), 'page': ('تقليب_صفحات',), 'quill': ('كتابة_ريشة',),
    'sea': ('موج',), 'river': ('جريان_نهر',), 'swim': ('سباحة',), 'wade': ('خوض_ماء',), 'cave_drip': ('قطرات_نفق',), 'underwater': ('غمر_تحت_الماء',),
    'wind': ('ريح_صحراء', 'ريح_قوية', 'ريح_خفيفة'), 'desert': ('ريح_صحراء',), 'sandstorm': ('عاصفة_رمل', 'ريح_قوية'), 'rain': ('مطر',),
    'thunder': ('رعد_بعيد', 'رعد_قريب'), 'night': ('ليل_صراصير', 'ليل_بري'), 'fire': ('نار_موقدة', 'نار_عظيمة'), 'torch': ('نار_موقدة',),
    'birds': ('عصافير_فجر',), 'eagle': ('صيحة_جارح',), 'raven': ('نعيق',), 'dogs': ('نباح_بعيد',), 'camels': ('رغاء_إبل',),
    'boom': ('دوي', 'هبة_ودوي'), 'rumble': ('هدير_أرض',), 'whoosh': ('حفيف_سريع',), 'heartbeat': ('نبض',),
    'bees': ('أزيز_سرب',), 'drum_hit': (),
}

# كم يسبق الصوتُ لحظةَ ضربته: الحفيف والهبّة يتصاعدان إليها، وما سواهما يبدأ معها
LEAD = {'حفيف_سريع': 0.5, 'هبة_ودوي': 1.2, 'سهم_عابر': 0.35, 'رشقة_سهام': 0.4, 'استلال': 0.15}

# أصوات خافتة لا يعرفها المصنّف (حفيف ثوب، جلد، زرد): سمع 40 مرشّحاً سليم العنوان في 2026-12-23 فلم يسمِّ واحداً منها.
# فيكفي العنوانُ الصريح بشرط ألا يسمع المصنّف شيئاً آخر واضحاً (OTHER_MAX)
TITLE_OK = {'حفيف_ثوب': re.compile(r'\b(cloth(es|ing)?|robes?|fabric|garment|cloak|cape|dress|linen|tunic)\b', re.I),
            'جلد_سرج': re.compile(r'\b(leather|saddle)\b', re.I),
            'قعقعة_دروع': re.compile(r'\b(armou?r|chain ?mail|mail shirt|knight|harness)\b', re.I),
            'رمح': re.compile(r'\b(spear|staff|javelin|lance|pole)\b', re.I),
            'خفق_راية': re.compile(r'\b(flag|banner)s?\b', re.I), 'خفق_خيمة': re.compile(r'\b(tent|canvas|tarp)\b', re.I)}
# همهمة الجموع كلامٌ مختلط لا يُفهم؛ يُقبل بعنوانه وحده لا كلّ كلام
WALLA = re.compile(r'\b(walla|murmur\w*|hubbub|mumbl\w*|crowd)\b', re.I)
VENUE = re.compile(r'(casino|slot|gambl|dice|poker|\bbar\b|pub\b|club|restaurant|caf[eé]|dinner|cinema|movie|theat|teatro|party|school|student|'
                   r'airport|station|museum|mall|stadium|applau|laugh|conversation|couple|tour|interval)', re.I)
OTHER_MAX = 0.25
_NEUTRAL = ('Silence', 'Inside, small room', 'Inside, large room or hall', 'Outside, rural or natural', 'Outside, urban or manmade', 'Animal',
            'Foley', 'Sound effect', 'Zipper (clothing)', 'Rub', 'Rustle', 'Pink noise', 'White noise', 'Static', 'Noise')


def quiet_match(sound: str, title: str, heard: dict) -> bool:
    """صوتٌ خافت يشهد له عنوانه، ولم يسمع المصنّف فيه شيئاً آخر واضحاً."""
    rx = TITLE_OK.get(sound)
    return bool(rx and rx.search(title or '')) and not any(
        v >= OTHER_MAX for k, v in heard.items() if k not in _NEUTRAL and k not in SOUNDS[sound])


# عنوانٌ فيه أحد هذه لا يُنزَّل أصلاً: حديثٌ أو خياليّ أو نغميّ لا موضع له في فيلم تاريخيّ
TITLE_BAN = re.compile(r'(demon|monster|zombie|ghost|horror|alien|creature|dragon|sci.?fi|robot|laser|urban|city|cities|suburb|traffic|street|road|car\b|cars\b|'
                       r'truck|train|engine|motor|machine|factory|chime|bell|music|melod|drum|synth|guitar|piano|violin|gong|riser|gun|pistol|rifle|bomb|'
                       r'firework|phone|computer|typewriter|christmas|kitchen|toilet|shower|bathroom|microwave|plastic|woman|women|female|girl|child|kids|baby|'
                       r'sneaker|concrete|asphalt|parking|elevator|office|game|8.?bit|cartoon|toy)', re.I)


# ⭐ أمر المالك 2026-12-24: «كل المؤثرات يجب أن يضبط في موضعه المناسب مثل الصرخات».
# الصوت العالي الذي يُميَّز بمعناه لا يُسمع إلا وفي الكلام المنطوق نفسه ما يدلّ عليه (جذور بلا تشكيل وبهمزة مسهّلة).
# وصف الصورة لا يكفي للصراخ، لأنه كُتب قبل أن تُصنع: سُمع صراخ رجال فوق سفن ساكنة وفوق «وحيداً نزل في الماء».
_FIGHT = ('سيف', 'سيوف', 'قتال', 'قاتل', 'معرك', 'التحم', 'اشتبك', 'هجم', 'هجوم', 'زحف', 'حملوا', 'حمل المسلمون', 'حملة', 'اقتحم', 'ضرب', 'بارز', 'مبارز',
          'طعن', 'صرع', 'حرب', 'حروب', 'انهزم', 'ننهزم', 'فهزم', 'هزمهم')
_MOUNT = ('فرس', 'خيل', 'خيول', 'حصان', 'جواد', 'فارس', 'فرسان', 'ركب')
SPEECH_STEMS = {
    'صياح_رجال': ('صاح', 'صرخ', 'صيح', 'صياح', 'هتف', 'وكبروا', 'فكبروا', 'كبر الناس', 'كبر المسلمون', 'تكبير', 'هجم', 'هجوم', 'زحف', 'حمل المسلمون',
                   'حملة', 'التحم', 'اشتبك', 'اقتحم', 'قتال', 'معرك'),
    'التحام': _FIGHT, 'صليل': _FIGHT, 'صهيل': _MOUNT, 'نخير_خيل': _MOUNT,
    'رعد_قريب': ('رعد', 'برق', 'عاصف', 'مطر', 'غيث', 'سحاب', 'غيم'), 'رعد_بعيد': ('رعد', 'برق', 'عاصف', 'مطر', 'غيث', 'سحاب', 'غيم', 'سماء'),
    'زمجرة_أسد': ('اسد', 'سبع', 'سباع', 'زار', 'زمجر', 'همهم'), 'أزيز_سرب': ('زنابير', 'زنبور', 'نحل', 'سرب'), 'زمجرة_ذئب': ('ذئب',), 'عواء_ذئب': ('ذئب', 'ذئاب'), 'ثغاء_غنم': ('غنم', 'شاة', 'شياه', 'راع'),
    'رغاء_إبل': ('ابل', 'ناقة', 'نوق', 'جمل', 'جمال', 'بعير', 'قافل'), 'فيلة': ('فيل', 'فيول'), 'نباح_بعيد': ('كلب', 'كلاب', 'ليل', 'حارس', 'حراس', 'فجر'),
    'صيحة_جارح': ('صحراء', 'صحار', 'قفر', 'جبل', 'جبال', 'سماء', 'نسر', 'صقر', 'طير', 'جارح', 'حديا', 'حدأة', 'حداة'), 'نعيق': ('غراب', 'قفر', 'خراب', 'مهجور', 'موت', 'قتل'),
    'أنين': ('جرح', 'جراح', 'الم', 'وجع', 'مرض', 'طعن', 'اسير', 'قيد', 'عطش', 'جوع'), 'نشيج': ('بكى', 'بكا', 'يبك', 'دمع', 'حزن'),
}
_PLAIN = re.compile(r'[\u064b-\u0652\u0670\u0640]')


def plain(t: str) -> str:
    return re.sub(r'[أإآ]', 'ا', _PLAIN.sub('', t or ''))


def speech_error(sound: str | None, text: str) -> str | None:
    """صوتٌ عالي المعنى فوق كلامٍ لا يدلّ عليه. None = سليم أو لا قاعدة له."""
    stems = SPEECH_STEMS.get(sound or '')
    if not stems or any(x in plain(text) for x in stems):
        return None
    return '«%s» فوق كلامٍ لا يدلّ عليه (يلزم في الجملة أحد: %s)' % (sound, '، '.join(stems[:8]))


# أصوات البشر وما يجوز أن يُسمع فيه بشر: ما سواها يُمنع ملفّه إن سمع المصنّف فيه كلاماً أو شهقة
HUMAN = {'صياح_رجال', 'همهمة_جموع', 'التحام', 'لهاث', 'تنهد', 'أنين', 'نشيج', 'مسير_جماعة'}
HUMAN_LABELS = set(_PEOPLE) | {'Gasp', 'Male speech, man speaking', 'Laughter', 'Screaming', 'Grunt', 'Whoop', 'Children shouting'}
HUMAN_MAX = 0.2


def misheard(sound: str, h: dict) -> str | None:
    """ما سمعه المصنّف غير ما يقوله الاسم: بشرٌ داخل صوتٍ غير بشريّ، أو شيءٌ آخر أوضح منه بضعفين.
    كان الحدّ «يُسمع منه 0.08» فمرّ حفرٌ هو مسدّس لعبة (0.73)، ومطرٌ هو قطار (0.76)، وعدو خيلٍ هو غليان ماء."""
    top = h.get('top', [])
    if sound not in HUMAN:
        sp = [t for t in top if t[0] in HUMAN_LABELS and t[1] >= HUMAN_MAX]
        if sp:
            return 'فيه صوت بشر: %s %.2f' % tuple(sp[0])
    other = [t for t in top if t[0] not in SOUNDS.get(sound, ()) and t[0] not in _NEUTRAL]
    if other and other[0][1] >= OTHER_MAX and other[0][1] > 2 * h.get('expected', 0):
        return 'المسموع أوضح: %s %.2f مقابل %.2f' % (other[0][0], other[0][1], h.get('expected', 0))
    return None


@functools.lru_cache(maxsize=8)
def _read(p: str, _stamp: int) -> dict:
    with open(p, encoding='utf-8') as fh:
        return json.load(fh)['files']


def table(sfx_dir: str = SFX_DIR) -> dict:
    p = os.path.join(sfx_dir, 'sounds.json')
    return _read(p, os.stat(p).st_mtime_ns) if os.path.exists(p) else {}


def files_for(event: str, sound: str | None = None, sfx_dir: str = SFX_DIR, measured: dict | None = None) -> list[str]:
    """أسماء الملفّات المقبولة لصوت الحدث: لها صوتٌ مسمّى، غير ممنوعة، ولم يرفضها القياس."""
    want = (sound,) if sound else EVENT_SOUNDS.get(event, ())
    m = measured or {}
    return sorted(f for f, e in table(sfx_dir).items() if e.get('sound') in want and not e.get('ban')
                  and (m.get(f) or {}).get('status') != 'reject')


def searched(sfx_dir: str = SFX_DIR) -> set:
    """الأصوات التي يجلبها توسيع المكتبة: لها فئة بحث في search.json."""
    p = os.path.join(sfx_dir, 'search.json')
    if not os.path.exists(p):
        return set()
    with open(p, encoding='utf-8') as f:
        return {c.get('sound') for c in json.load(f).get('categories', {}).values()} - {None}


def choice_error(event: str, sound: str | None, strict: bool, measured: dict | None = None, sfx_dir: str = SFX_DIR,
                 pending: set | None = None) -> str | None:
    """لماذا لا يُقبل هذا الصوت لهذا الحدث، وما المتاح بدلاً منه. None = سليم.
    pending: أصوات لها بحث مكتوب في search.json؛ غياب ملفّها لا يمنع الصوت ولا الصور (أمر المالك 2026-12-19) والمونتاج يمنعه."""
    allowed = EVENT_SOUNDS.get(event, ())
    if not allowed:
        return 'الحدث %s بلا صوتٍ مسمّى في القاموس' % event
    avail = lambda: '، '.join('%s (%d)' % (s, len(files_for(event, s, sfx_dir, measured))) for s in allowed)
    if sound and sound not in allowed:
        return 'الصوت «%s» ليس من أصوات %s؛ المتاح: %s' % (sound, event, avail())
    if strict and not sound and len(allowed) > 1:
        return 'الحدث %s يحتمل أصواتاً مختلفة، فسمِّ المقصود في sound: %s' % (event, avail())
    if not files_for(event, sound, sfx_dir, measured) and not {sound, *(() if sound else allowed)} & (pending or set()):
        return 'لا ملفّ مقبولاً للصوت %s؛ المتاح: %s. وسّع assets/sfx/search.json أو اختر حدثاً آخر' % (sound or event, avail())
    return None


def check(sfx_dir: str = SFX_DIR) -> list[str]:
    t, errs = table(sfx_dir), []
    for p in sorted(glob.glob(os.path.join(sfx_dir, '*.ogg'))):
        b = os.path.basename(p)
        if b not in t:
            errs.append('%s بلا معنى في sounds.json (sound أو ban)' % b)
    for f, e in t.items():
        if not e.get('ban') and e.get('sound') not in SOUNDS:
            errs.append('%s: صوتٌ خارج القاموس «%s»' % (f, e.get('sound')))
    hp = os.path.join(sfx_dir, 'heard.json')
    if os.path.exists(hp):
        with open(hp, encoding='utf-8') as fh:
            errs += ['مقبولٌ وهو غير ما يُسمع: ' + x for x in ban_misheard({f: dict(e) for f, e in t.items()}, json.load(fh))]
    used = {s for v in EVENT_SOUNDS.values() for s in v}
    errs += ['صوتٌ في الأحداث بلا تعريف: ' + s for s in sorted(used - set(SOUNDS))]
    return errs


def tag(name: str, sound: str, sfx_dir: str = SFX_DIR, **extra) -> None:
    p = os.path.join(sfx_dir, 'sounds.json')
    d = json.load(open(p, encoding='utf-8'))
    d['files'][name] = dict({'sound': sound}, **extra)
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def synthetic(f: str) -> bool:
    return f.split('_')[0] in ('boom', 'impact', 'rumble', 'whoosh') and int(re.sub(r'\D', '', f) or 99) <= 4


def ban_misheard(files: dict, heard: dict) -> list[str]:
    """يمنع كل ملفّ يخالف مسموعُه اسمَه، مما سُمع قديماً أو الآن. ما قُبل بعنوانه (by) له فحصه."""
    out = []
    for f, e in files.items():
        if e.get('ban') or e.get('by') in ('title', 'walla') or f not in heard or synthetic(f):
            continue
        why = misheard(e['sound'], heard[f])
        if why:
            e['ban'] = 'سمع المصنّف: ' + why
            out.append('%s (%s): %s' % (f, e['sound'], why))
    return out


HEAR_MIN = 0.08          # أقلّ احتمالٍ لأحد الأصوات المتوقّعة
MUSIC_MAX = 0.25


def hear(sfx_dir: str = SFX_DIR) -> int:
    """المصنّف يسمع كلّ ملفّ لم يُسمع بعد: ما لا يُسمع فيه صوتُه المسمّى، أو سُمعت فيه موسيقى أو امرأة، يُمنع."""
    import sfx_search
    hp = os.path.join(sfx_dir, 'heard.json')
    heard = json.load(open(hp, encoding='utf-8')) if os.path.exists(hp) else {}
    sp = os.path.join(sfx_dir, 'sounds.json')
    d = json.load(open(sp, encoding='utf-8'))
    for f, e in sorted(d['files'].items()):
        p = os.path.join(sfx_dir, f)
        if f in heard or not os.path.exists(p):
            continue
        pr = sfx_search.classify(p)
        top = [[k, round(v, 2)] for k, v in sorted(pr.items(), key=lambda kv: -kv[1])[:5]]
        ex = max((pr.get(k, 0) for k in SOUNDS.get(e.get('sound'), ())), default=0.0)
        mu = max((pr.get(k, 0) for k in sfx_search.MUSIC), default=0.0)
        fe = max((pr.get(k, 0) for k in sfx_search.FEMALE), default=0.0)
        heard[f] = {'top': top, 'expected': round(ex, 2), 'music': round(mu, 2), 'female': round(fe, 2)}
        synth = synthetic(f)
        if e.get('ban') or synth:                                 # المولَّد ضجيجٌ مرشَّح صنعناه، ومعناه معلوم
            continue
        if e.get('by') == 'title' and quiet_match(e['sound'], e.get('title'), pr) or e.get('by') == 'walla' and ex >= HEAR_MIN:
            ex = max(ex, HEAR_MIN)
        why = ('صوت امرأة %.2f' % fe if fe >= 0.15 else 'موسيقى أو آلة %.2f' % mu if mu >= MUSIC_MAX and mu > ex
               else 'لا يُسمع فيه «%s» (%.2f)؛ المسموع: %s' % (e['sound'], ex, top[0][0]) if ex < HEAR_MIN else '')
        if why:
            e['ban'] = 'سمع المصنّف: ' + why
        print('%-18s %-14s %.2f  %s  %s' % (f, e.get('sound'), ex, top[0], '⛔ ' + why if why else '✓'), flush=True)
    ban_misheard(d['files'], heard)
    json.dump(heard, open(hp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
    json.dump(d, open(sp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return 0


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv) or ['check']
    if a[0] == 'hear':
        return hear()
    if a[0] == 'list':
        import sfx_cues
        m = sfx_cues.manifest()
        for ev, ss in EVENT_SOUNDS.items():
            if len(a) > 1 and ev != a[1]:
                continue
            print('%-12s %s' % (ev, '، '.join('%s %d' % (s, len(files_for(ev, s, measured=m))) for s in ss)))
        return 0
    errs = check()
    for e in errs:
        print('⛔', e)
    if not errs:
        t = table()
        print('✓ معاني المكتبة: %d ملفاً مقبولاً و%d ممنوعاً' % (sum(1 for e in t.values() if not e.get('ban')), sum(1 for e in t.values() if e.get('ban'))))
    return 1 if errs else 0


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    sys.exit(main())
