# -*- coding: utf-8 -*-
"""المؤثّرات بإشاراتٍ من السيناريو لا بالحشو — أمر المالك 2026-11-27:
«المؤثّرات الحالية غير كافية وأحياناً مزعجة في بعض الأماكن، فكلّ مؤثّر يجب أن يكون له مكانه المناسب لا أن يوضع عشوائياً».

ما كان (تدقيق أجنادين، `ops/PRODUCTION_QUALITY_2026-11-27.md`): مؤثّرٌ لكلّ لقطة (146 من 146) يُشتقّ بكلمةٍ جزئية،
يُختار ملفّه بالبذرة من 2–3 ملفّات فيتكرّر أوّله نفسه، ويُشغَّل بمستوى ثابت مهما كانت جهارته، وحفيفٌ على كلّ انتقال.

ما صار: ورقة إشارات `<proj>/sfx_cues.json` يكتبها كاتب السيناريو/المونتير، كلّ إشارةٍ فيها حدثٌ مسمّى من EVENTS
مربوطٌ بكلمةٍ في نصّ الكتلة (anchor) أو بوصفٍ بصريّ صريح (visual)، ومعها سببها (why). لا شيء خارج الورقة يُسمع.

    {"key_blocks": ["d_046"],                       # جملٌ مفتاحية: لا مؤثّر فوقها (غير silence)
     "cues": [{"id": "c01", "block": "d_001", "event": "wind", "anchor": "خيل", "dur": 9,
               "why": "الافتتاح على كثيب مكشوف", "level": -24}]}

البوّابة (`lint` على الورقة قبل المونتاج، و`mix_gate` على المسار المصيَّر بعده) تفشل عند:
  • حدثٍ مجهول أو بلا سبب، أو مرساةٍ ليست في نصّ الكتلة ولا وصف بصريّ (غير مُسوَّغ).
  • مؤثّرٍ فوق جملةٍ مفتاحية (حديث نبويّ، شهادة، ذروة) — الصمت وحده يُسمح فيها.
  • كثافةٍ فوق DENSITY_SPOT نقطةً في أيّ دقيقة، أو أكثر من BEDS_MAX فرشٍ متزامن، أو نقطتين أقرب من SPOT_GAP ث.
  • تكرار: الحدث النقطيّ نفسه أكثر من REPEAT_MAX مرّات في دقيقة، أو الملفّ نفسه قبل REUSE_S ثانية.
  • مستوى تحت الكلام أعلى من −18 dB نسبةً للصوت (الفرش ≤ −22)، أو مستوى بين الجمل أعلى من −8.
  • بعد التصيير: نافذةُ كلامٍ يعلو فيها المسار عن −12 dB نسبةً للصوت، أو وسيطٌ أعلى من −18، أو ذروةٌ فوق −6 dBFS،
    أو حدّةٌ (2–6 كيلوهرتز) فوق 0.45 في النوافذ المسموعة، أو مؤثّرٌ مسموعٌ فوق جملةٍ مفتاحية.
⛔ لا موسيقى ولا آلات ولا طبول: الأحداث كلّها أصواتٌ طبيعية من `assets/sfx` (CC0) وتمرّ بـ`tonal_gate`.

⭐ الإصدار الثاني (أمر المالك 2026-12-23: «خطأ المؤثر في غير مكانه تكرر… والمؤثرات تحتاج زيادة في الكمية والجودة»).
الورقة الجديدة تحمل "v": 2، ومعها:
  • "sound" في كلّ إشارةٍ يحتمل حدثُها أكثر من صوت (crowd: همهمة_جموع لا صياح_رجال). معاني الملفّات في sfx_sounds.py.
  • "with": [{"event","sound","lag","level"}] طبقاتٌ تُسمع مع الضربة نفسها (صليل + ارتطام + قعقعة دروع).
  • "ambience": [{"from": كتلة, "event", "sound", "why"}] جوّ كلّ مشهدٍ من أوّل الفيلم إلى آخره، بدل الجوّ العشوائي لكلّ لقطة.
  • لحظة الضربة داخل الملفّ مقيسة فتقع على الكلمة نفسها، وزمن الكلمة من وقفات الصوت الفعليّ لا من عددها.
  • كثافةٌ أعلى (RULES_V2). والمصيِّر يصلح مزيجه بنفسه (heal) فلا يوقف المونتاج في آخره.

    python3 tools/sfx_cues.py lint   <proj>                 # فحص الورقة
    python3 tools/sfx_cues.py draft  <proj>                 # مسودّة إشاراتٍ من الكلمات (اقتراحٌ يُراجَع، لا يُستعمل كما هو)
    python3 tools/sfx_cues.py render <proj> <voice.wav> <out.wav>   # يصيّر المسار المدكوك تحت الكلام
    python3 tools/sfx_cues.py gate   <proj> <voice.wav> <sfx.wav>   # فحص المسار المصيَّر
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SFX_DIR = os.path.join(os.path.dirname(HERE), 'assets', 'sfx')
SR = 48000
SEC_PER_WORD = 0.5627            # معايرة أجنادين (حين لا يوجد صوتٌ مولَّد بعد)
HARAKAT = re.compile(r'[\u064b-\u0652\u0670\u0640]')

# الحدث ⇒ (صنف المكتبة، النوع، المستوى الافتراضيّ تحت الكلام dB نسبةً للصوت)
# spot = نقطة قصيرة لحظة الفعل · bed = فرشُ مكانٍ متّصل بتلاشٍ طويل · silence = إسكاتُ كلّ المؤثّرات
EVENTS = {
    'drum_hit': ('drum', 'spot', -20),  # ضربة حدث مفردة من ملف CC0 مفحوص
    'hooves': ('hooves', 'spot', -20), 'gallop': ('horses', 'bed', -22), 'horse_snort': ('horsesnort', 'spot', -20),
    'sword_clash': ('swords', 'spot', -19), 'battle': ('battle', 'bed', -22), 'sword_draw': ('sworddraw', 'spot', -19),
    'arrows': ('arrows', 'spot', -20), 'wind': ('wind', 'bed', -24), 'crowd': ('crowd', 'bed', -23),
    'footsteps': ('footsteps', 'spot', -21), 'marching': ('marching', 'bed', -23), 'camels': ('camels', 'spot', -21),
    'fire': ('fire', 'bed', -23), 'night': ('night', 'bed', -26), 'sea': ('sea', 'bed', -24),
    'banner': ('banner', 'bed', -24), 'tent': ('tent', 'bed', -24), 'leather': ('leather', 'spot', -22),
    'breath': ('breath', 'spot', -22), 'silence': (None, 'silence', None),
    # ⭐ توسيع 2026-12-19 (أمر المالك: «كل واحدة ضع لها قاعدة ووسّع حارس المؤثرات ليشملها»، ops/research/sfx-expansion-2026-12-19.md)
    'impact': ('impact', 'spot', -19), 'whoosh': ('whoosh', 'spot', -21), 'rumble': ('rumble', 'bed', -26),
    'thunder': ('thunder', 'spot', -20), 'rain': ('rain', 'bed', -25), 'sandstorm': ('sandstorm', 'bed', -24),
    'heartbeat': ('heartbeat', 'spot', -22), 'chains': ('chains', 'spot', -21), 'gate': ('gate', 'spot', -21),
    'collapse': ('collapse', 'spot', -19), 'debris': ('debris', 'spot', -22), 'catapult': ('catapult', 'spot', -20),
    'ram': ('ram', 'spot', -20), 'bowstring': ('bowstring', 'spot', -21), 'shield': ('shield', 'spot', -20),
    'cloth': ('cloth', 'spot', -24), 'page': ('page', 'spot', -24), 'quill': ('quill', 'spot', -24),
    'eagle': ('eagle', 'spot', -23), 'raven': ('raven', 'spot', -23), 'dogs': ('dogs', 'spot', -23),
    'river': ('river', 'bed', -25), 'torch': ('torch', 'bed', -24), 'birds': ('birds', 'bed', -26),
    # ⭐ المهيب والأرشيف الاحترافي (أمر المالك 2026-12-21: «مؤثرات مهيبة… كل مؤثر في مكانه المناسب»)
    'boom': ('boom', 'spot', -16), 'armor': ('armor', 'spot', -20), 'spear': ('spear', 'spot', -19),
    'desert': ('desert', 'bed', -24),
    # ⭐ الحزن والألم (أمر المالك 2026-12-21: «الآهات غير المخالفة للشريعة والأنين الحزين عند موقف حزين»):
    # أصوات رجال وحدها، بلا ترنّم ولا غناء ولا صوت امرأة أو طفل (يرفضها sfx_search.verdict والحارس النغمي).
    'sigh': ('sigh', 'spot', -21), 'groan': ('groan', 'spot', -21), 'sob': ('sob', 'spot', -23),
    # ⭐ توسيع 2026-12-23 (أمر المالك: «استعمال الكثير من الأصوات والمؤثرات»)
    'neigh': ('horses', 'spot', -20), 'millstone': ('millstone', 'bed', -23), 'rope': ('rope', 'spot', -22),
    'digging': ('digging', 'spot', -22), 'swim': ('swim', 'bed', -22), 'wade': ('wade', 'spot', -21),
    'cave_drip': ('cavedrip', 'bed', -23), 'underwater': ('underwater', 'bed', -22),
}
# طول الحدث النقطيّ حين لا تحدّده الورقة: الدويّ والرعد والانهيار تُسمع كاملة، ولا تُبتر عند 1.6 ث
SPOT_DUR = {'boom': 4.0, 'thunder': 5.0, 'collapse': 4.0, 'gate': 3.0, 'neigh': 2.2, 'horse_snort': 2.0, 'debris': 2.5, 'ram': 2.5,
            'groan': 2.2, 'sigh': 2.4, 'footsteps': 3.0, 'hooves': 3.0, 'camels': 2.5, 'chains': 2.2, 'wade': 2.5, 'digging': 2.5,
            'eagle': 2.0, 'raven': 2.0}

# قاعدة كلّ حدثٍ جديد: stems = لا يُستعمل إلا إن كان في نصّ الكتلة أو الوصف البصريّ ما يسوّغه (جذورٌ بلا تشكيل)،
# film_max = أقصى مرّاتٍ في الفيلم كلّه (فلا يصير توقيعاً صوتياً مكرّراً)، min_gap = أدنى فاصلٍ بين مرّتين منه (ث).
# الحدث بلا stems تسوّغه المرساة والسبب كسائر الأحداث، وقاعدته في السقف والفاصل.
_DOC = ('كتاب', 'كتب', 'روى', 'رواي', 'ذكر', 'نقل', 'مخطوط', 'صفح', 'تاريخ', 'مورخ', 'ديوان', 'قصيد', 'شعر', 'خبر',
        'اخبار', 'سجل', 'رسال')
_SAD = ('حزن', 'بكى', 'بكا', 'بكي', 'يبك', 'دمع', 'مات', 'موت', 'قتل', 'استشهد', 'شهيد', 'فقد', 'اسى', 'ودع', 'رثا', 'رثي', 'صبر',
        'مصيب', 'فاجع', 'نعى', 'دفن', 'قبر', 'اسف', 'كرب')
_PAIN = ('جرح', 'جراح', 'طعن', 'ضرب', 'وجع', 'رمد', 'اشتكى', 'يشتكي', 'صرع', 'اصاب', 'اصيب', 'سقط', 'نزف', 'اسير',
         'قيد', 'عطش', 'جوع', 'مرض', 'حمى')
EVENT_RULES = {
    'impact': {'film_max': 6, 'min_gap': 20},          # الضربة تفقد أثرها إن كثرت
    'whoosh': {'film_max': 8, 'min_gap': 8},
    'rumble': {'film_max': 4},                          # فرشٌ عميق تحت التوتّر، لا تحت الفيلم كلّه
    'silence': {'film_max': 6},                         # أداةٌ متاحة لا قاعدة (المالك 2026-12-19: «ليس ملزماً أن نبدأ بالصمت»)
    'thunder': {'stems': ('رعد', 'برق', 'عاصف', 'مطر', 'غيم', 'سحاب', 'سماء', 'شتاء'), 'film_max': 3, 'min_gap': 30},
    'rain': {'stems': ('مطر', 'غيث', 'سيل', 'شتاء', 'عاصف', 'سحاب'), 'film_max': 3},
    'sandstorm': {'stems': ('ريح', 'رياح', 'عاصف', 'رمل', 'غبار', 'صحراء', 'بادي', 'قفر', 'كثيب'), 'film_max': 3},
    'heartbeat': {'film_max': 2, 'min_gap': 90},        # ترقّبٌ نادر، لا إيقاعٌ متكرّر
    'chains': {'stems': ('اسر', 'اسير', 'قيد', 'قيود', 'سبي', 'سبايا', 'سجن', 'اغلال'), 'film_max': 4},
    'gate': {'stems': ('باب', 'بواب', 'ابواب', 'حصن', 'مدين', 'قلع', 'دخل', 'فتح', 'سور'), 'film_max': 4},
    'collapse': {'stems': ('سور', 'جدار', 'برج', 'انهدم', 'هدم', 'ثغر', 'سقط', 'حصن', 'خرب', 'انهار'), 'film_max': 3},
    'debris': {'stems': ('سور', 'جدار', 'برج', 'هدم', 'ثغر', 'حجار', 'ركام', 'خرب', 'احرق', 'حرق', 'انهار'), 'film_max': 4},
    'catapult': {'stems': ('منجنيق', 'مجانيق', 'رمي', 'رمو', 'حصار', 'حاصر', 'حجار'), 'film_max': 4},
    'ram': {'stems': ('كبش', 'دباب', 'باب', 'حصار', 'حاصر', 'سور'), 'film_max': 3},
    'bowstring': {'stems': ('قوس', 'سهم', 'سهام', 'رمي', 'رمو', 'نبل', 'رماه', 'رماة'), 'film_max': 5},
    'shield': {'stems': ('ترس', 'تروس', 'درع', 'دروع', 'الصف', 'صفوف', 'التحم', 'قتال', 'سيف', 'سيوف', 'اشتبك'), 'film_max': 5},
    'cloth': {'film_max': 6},
    'page': {'stems': _DOC, 'film_max': 8, 'min_gap': 10},
    'quill': {'stems': _DOC, 'film_max': 4, 'min_gap': 20},
    'eagle': {'film_max': 2, 'min_gap': 60},
    'raven': {'film_max': 2, 'min_gap': 60},
    'dogs': {'stems': ('كلب', 'كلاب', 'حراس', 'حارس', 'ليل', 'قري', 'معسكر'), 'film_max': 2},
    'river': {'stems': ('نهر', 'انهار', 'ماء', 'مياه', 'دجل', 'فرات', 'نيل', 'وادي', 'عبر', 'جسر', 'سيل'), 'film_max': 3},
    'torch': {'stems': ('مشعل', 'مشاعل', 'نار', 'نيران', 'ليل', 'احرق', 'حرق', 'حريق'), 'film_max': 4},
    'birds': {'stems': ('فجر', 'صباح', 'بستان', 'شجر', 'ربيع', 'طير', 'طيور', 'حديق'), 'film_max': 3},
    # الضربة المهيبة العميقة: للكشف الكبير والقرار والمصرع لا لكل جملة، فتبقى مهيبة
    'boom': {'film_max': 8, 'min_gap': 25},
    'armor': {'stems': ('درع', 'دروع', 'سلاح', 'شاك', 'مغفر', 'خوذ', 'لام', 'فارس', 'فرسان', 'جيش', 'صف', 'برز', 'بارز'),
              'film_max': 6},
    'spear': {'stems': ('رمح', 'رماح', 'طعن', 'قنا', 'حرب', 'سنان', 'راي'), 'film_max': 5},
    'desert': {'stems': ('صحراء', 'بادي', 'قفر', 'فلا', 'رمل', 'وادي', 'طريق', 'مسير', 'سار', 'ليل', 'واح', 'نخل'),
               'film_max': 4},
    # الحزن لا يُستعمل إلا حيث في النص ما يسوّغه، ونادراً حتى لا يصير بكائية
    'sigh': {'stems': _SAD, 'film_max': 4, 'min_gap': 45},
    'groan': {'stems': _PAIN, 'film_max': 4, 'min_gap': 45},
    'sob': {'stems': _SAD, 'film_max': 2, 'min_gap': 120},
    'neigh': {'film_max': 5, 'min_gap': 20},
    'millstone': {'stems': ('رحى', 'الرحى', 'طحن', 'يطحن'), 'film_max': 2},
    'swim': {'stems': ('سبح', 'سباح', 'يسبح', 'ماء', 'نهر'), 'film_max': 3},
    'underwater': {'stems': ('سبح', 'سباح', 'ماء', 'غاص', 'نفق'), 'film_max': 2},
    'cave_drip': {'stems': ('نفق', 'كهف', 'غار', 'سرب', 'مدخل', 'قناة', 'ماء'), 'film_max': 3},
    'digging': {'stems': ('حفر', 'خندق', 'يحفر', 'تراب', 'دفن', 'قبر'), 'film_max': 4},
    'rope': {'stems': ('حبل', 'حبال', 'قيد', 'وثاق', 'موثق', 'اسير', 'ربط', 'شد'), 'film_max': 4},
}
UNDER_MAX = -14.0       # أعلى مستوى لأيّ مؤثّر تحت الكلام (نسبةً للصوت) — رُفع 2026-12-21: مؤثرات عمّورية لم تُسمع
BED_UNDER_MAX = -20.0   # أعلى مستوى للفرش تحت الكلام
GAP_MAX = -4.0          # أعلى مستوى بين الجمل
DENSITY_SPOT = 10       # أقصى نقاط في أيّ 60 ث
BEDS_MAX = 2            # أقصى فرشٍ متزامن
CUE_OUT = 0.30          # أقصى خروجٍ لبداية المؤثّر عن جملته (ث)
SPOT_GAP = 3.0          # أدنى فاصل بين نقطتين (ث)
REPEAT_MAX = 2          # أقصى تكرارٍ للحدث النقطيّ نفسه في 60 ث
REUSE_S = 60.0          # لا يُعاد الملفّ نفسه قبل هذه المدّة
CEIL_UNDER = -11.0      # سقف المسار تحت الكلام لحظةً بلحظة (dB نسبةً لغلاف الكلام)
GAP_CEIL_DBFS = -8.0    # سقفه بين الجمل
WIN_FAIL = -9.0         # بعد التصيير: نافذة كلامٍ يعلو فيها المسار فوق هذا (نسبةً للصوت) ⇒ فشل
MEDIAN_FAIL = -15.0
PEAK_FAIL = -6.0        # dBFS للمسار
# ⭐ الكثافة الدنيا (أمر المالك 2026-12-21: «المؤثرات التي أمرت بإضافتها بكثرة… لم أرها»): عمّورية 31 إشارة في 10 دقائق
#    ففراغاتٌ طويلة بلا حدث. كلّ دقيقة فيها MIN_PER_MIN إشارةً مسمّاة على الأقل، ولا نافذة MAX_BARE ثانيةً بلا مؤثّر حيّ.
MIN_PER_MIN = 5.0
MAX_BARE = 25.0
MIN_BOOM = 2           # المهيب: ضربتان عميقتان على الأقل في الفيلم الطويل (للكشف والقرار والمصرع)
# الورقة "v": 2 — أمر المالك 2026-12-23: زيادة الكمية والجودة. الطبقات (with) تُحسب في الكثافة ولا تُحسب نقاطاً متزاحمة.
RULES_V1 = {'density_spot': DENSITY_SPOT, 'spot_gap': SPOT_GAP, 'beds_max': BEDS_MAX, 'min_per_min': MIN_PER_MIN, 'max_bare': MAX_BARE,
            'min_boom': MIN_BOOM, 'min_layered': 0, 'film_max_x': 1.0, 'min_sounds': 0}
RULES_V2 = {'density_spot': 14, 'spot_gap': 2.0, 'beds_max': 3, 'min_per_min': 10.0, 'max_bare': 12.0, 'min_boom': 3,
            'min_layered': 8, 'film_max_x': 1.5, 'min_sounds': 18}
AMB_LEVEL = -30.0       # جوّ المشهد تحت الكلام؛ ويرتفع بين الجمل AMB_LIFT
AMB_LIFT = 7.0
# ⭐ وقفة الراوي أوضح موضعٍ للمؤثّر (الهرمزان 2026-12-23: قيست التجربة فإذا المؤثّرات كلّها فوق أول الجملة فيغطّيها الكلام، والوقفات شبه خالية)
PAUSE_MIN = 1.0         # وقفةٌ أطول من هذا يُسمع فيها حدث جملتها ثانيةً
PAUSE_LEVEL = -7.0      # مستواه نسبةً للكلام
PAUSE_REACH = 6.5       # لا يعود حدثٌ مضى عليه أكثر من هذا (ث)
PAUSE_EVENTS = {'chains', 'footsteps', 'hooves', 'breath', 'heartbeat', 'armor', 'cloth', 'wade', 'arrows', 'leather', 'rope', 'digging', 'swim',
                'camels', 'horse_snort', 'torch', 'crowd', 'marching', 'gallop', 'battle', 'fire', 'river', 'cave_drip', 'millstone'}  # ما يتكرّر طبعاً؛ لا ضربة مفردة
SPOT_BOOST_V2 = 3.0     # الورقة v2: النقطة تحت الكلام أعلى بهذا، وسقفها UNDER_MAX
AMB_LIFT_V2 = 11.0
AMB_FADE = 2.0          # تداخل جوّ مشهدٍ في الذي بعده (ث)
HARSH_FAIL = 0.45
KEY_FAIL = -35.0        # فوق الجمل المفتاحية: المسار تحت هذا (نسبةً للصوت)
# كلام النبي ﷺ المنقول (قال/يقول قبل ذكره، أو «:»/قال بعده قريباً)، والشهادة — لا مجرّد ذكره في السرد
KEY_AUTO = re.compile(r'((قال|فقال|يقول|ويقول)( له| لهم| لاصحابه)? (النبي|رسول الله)|(النبي|رسول الله) صلى الله عليه وسلم[^.!؟]{0,30}'
                      r'(قال|يقول|:)|اشهد ان لا اله الا الله|يجب ما كان قبله)')


def plain(t: str) -> str:
    return HARAKAT.sub('', t or '').replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')


def words(t: str) -> list[str]:
    return [w for w in re.split(r'[\s،؛:.!؟?«»…\-]+', plain(t)) if w]


# ── الأزمنة ──────────────────────────────────────────────────────────────────────────────────────
def wav_dur(p: str) -> float:
    with wave.open(p, 'rb') as w:
        return w.getnframes() / float(w.getframerate())


class Times(dict):
    """أزمنة الكتل، ومعها أزمنة كلماتها من وقفات الصوت الفعليّ: words = {كتلة: [(كلمة، بداية، نهاية)]} على زمن الفيلم."""
    words: dict = {}


def with_words(proj: str, blocks: list[dict], bt: dict, tempo: float = 1.05) -> Times:
    """يُرفق زمن كلّ كلمة. كان زمن المرساة يُقدَّر بترتيب الكلمة وحده، فتسبق الضربةُ كلمتها أو تتأخر بثانية وأكثر في
    الجمل ذات الوقفات الطويلة. kinetic.block_word_times يربط علامات الوقف بصمت الصوت نفسه."""
    out = Times(bt); out.words = {}
    try:
        import kinetic
    except ImportError:                                 # جلسةٌ بلا مكتبات الصورة: يبقى التقدير بالحروف
        return out
    for b in blocks:
        w = os.path.join(proj, 'audio', b['id'] + '.wav')
        if b['id'] in bt and os.path.exists(w):
            d, t0 = wav_dur(w), bt[b['id']][0]
            span = bt[b['id']][1] - t0
            k = span / d if d else 1 / tempo
            out.words[b['id']] = [(x, t0 + a * k, t0 + z * k) for x, a, z in kinetic.block_word_times(b['text'], w, d)]
    return out


def montage_times(proj: str, blocks: list[dict], gap: float = 0.30, tempo: float = 1.05) -> dict | None:
    """أزمنة الكتل كما يحسبها mont_hybrid (FILM_BT) حين يكتمل الصوت، وإلا None.
    خيبر 2026-12-22: الفحص بلا تسريع 1.05 ولا وقفات hold أخطأ في الاتجاهين، فأجاز ما أسقطه المونتاج ورفض ما يجيزه."""
    path = lambda i: os.path.join(proj, 'audio', i + '.wav')
    sj = os.path.join(proj, 'shots.json')
    blocks = [b for b in blocks if not b.get('reel_only')]
    if not os.path.exists(sj) or not blocks or not all(os.path.exists(path(b['id'])) for b in blocks):
        return None
    out, t0 = {}, 0.0

    def add(i):
        nonlocal t0
        d = wav_dur(path(i))
        out[i] = (t0 / tempo, (t0 + d) / tempo)
        t0 += d + gap
    ids = {b['id'] for b in blocks}
    for s in json.load(open(sj, encoding='utf-8')):
        if s.get('hold') and not s.get('blocks'):
            t0 += float(s['hold']) * tempo
        for i in s.get('blocks') or []:
            if i in ids and i not in out:
                add(i)
    for b in blocks:
        if b['id'] not in out:
            add(b['id'])
    return out


def block_times(proj: str, blocks: list[dict], gap: float = 0.25) -> dict:
    """{id: (بداية، نهاية)} من times.json إن وُجد، وإلا من ملفّات الصوت، وإلا تقديراً بعدد الكلمات."""
    tj = os.path.join(proj, 'times.json')
    if os.path.exists(tj):
        t = json.load(open(tj, encoding='utf-8'))
        if isinstance(t, dict) and all(isinstance(v, (list, tuple)) and len(v) >= 2 for v in t.values()):
            return {k: (float(v[0]), float(v[1])) for k, v in t.items()}
    real = montage_times(proj, blocks)
    if real:
        return with_words(proj, blocks, real)
    out, t0 = {}, 0.0
    for b in blocks:
        a = os.path.join(proj, 'audio', b['id'] + '.wav')
        d = wav_dur(a) if os.path.exists(a) else max(1.0, len(words(b['text'])) * SEC_PER_WORD)
        out[b['id']] = (t0, t0 + d)
        t0 += d + gap
    return out


def key_blocks(sheet: dict, blocks: list[dict]) -> set:
    ks = set(sheet.get('key_blocks') or [])
    for b in blocks:
        if b.get('key') or KEY_AUTO.search(plain(b['text'])):
            ks.add(b['id'])
    return ks


def anchor_index(text: str, anchor: str) -> int | None:
    """موضع أوّل كلمةٍ من المرساة في النصّ: مطابقةٌ تامّة أوّلاً، ثم كلمةٌ تنتهي بها (سوابق و/ف/ب/ل/ال)."""
    ws, an = words(text), words(anchor)
    if not an:
        return None
    n = len(an)
    hit = next((i for i in range(len(ws)) if ws[i:i + n] == an), None)
    if hit is None:
        ends = lambda i: i + n <= len(ws) and all(ws[i + j].endswith(a) and len(ws[i + j]) - len(a) <= 4 for j, a in enumerate(an))
        hit = next((i for i in range(len(ws)) if ends(i)), None)
    return hit


def word_time(bid: str, text: str, idx: int, bt: dict) -> float:
    """بداية الكلمة: من الصوت الفعليّ إن وُجد، وإلا بنسبة الحروف قبلها."""
    a, b = bt[bid]
    ws, real = words(text), getattr(bt, 'words', {}).get(bid)
    if real:
        ks = [i for i, (w, _a, _z) in enumerate(real) if words(w)]
        flat = [(i, x) for i in ks for x in words(real[i][0])]      # كلمةٌ مطبوعة قد تكون كلمتين بعد التنقية
        if len(flat) == len(ws):
            return real[flat[idx][0]][1]
    total = sum(len(w) + 1 for w in ws) or 1
    return a + (b - a) * sum(len(w) + 1 for w in ws[:idx]) / total


def cue_window(c: dict, bt: dict, by: dict) -> tuple[float, float]:
    """(لحظة وقوع الصوت، نهايته). للنقطة: لحظة الضربة نفسها، والمصيِّر يسبقها بما في الملفّ قبلها."""
    a, b = bt[c['block']]
    st = a
    if c.get('at') is not None:
        st = a + float(c['at'])
    elif c.get('anchor'):
        text = by[c['block']]['text']
        st = word_time(c['block'], text, anchor_index(text, c['anchor']) or 0, bt)
    st += float(c.get('offset', 0.0))
    kind = EVENTS.get(c.get('event'), (None, 'spot', 0))[1]
    d = float(c.get('dur') or (SPOT_DUR.get(c.get('event'), 1.6) if kind == 'spot' else 6.0))
    return st, st + d


def expand(cues: list[dict]) -> list[dict]:
    """الإشارات ومعها طبقاتها (with) إشاراتٍ مستقلّة بعلامة _layer: الموضع نفسه، ومعها lag إن وُجد."""
    out = []
    for c in cues:
        out.append(c)
        for n, w in enumerate(c.get('with') or [], 1):
            x = {k: c[k] for k in ('block', 'anchor', 'at', 'visual', 'why') if k in c}
            x.update({k: v for k, v in w.items() if k != 'lag'})
            x.update(id='%s+%d' % (c.get('id', '?'), n), offset=float(c.get('offset', 0.0)) + float(w.get('lag', 0.0)), _layer=True)
            out.append(x)
    return out


def pauses(cues: list[dict], bt: dict, by: dict, cuts: list[float] | None = None) -> list[dict]:
    """إعادة حدث الجملة في وقفة الراوي بعدها، في الصورة نفسها وحدها: تبدّلٌ (cuts) بين الحدث والوقفة يعني مشهداً آخر فلا يعود."""
    order, out = sorted(bt.items(), key=lambda x: x[1][0]), []
    for (k, (a, b)), (_, (nxt, _z)) in zip(order, order[1:]):
        t = b + 0.12
        if nxt - b < PAUSE_MIN:
            continue
        near = [(cue_window(c, bt, by)[0], c) for c in cues if c.get('block') == k and c.get('event') in PAUSE_EVENTS]
        near = [(st, c) for st, c in near if 0.8 < t - st <= PAUSE_REACH and not any(st < x < nxt - 0.3 for x in cuts or [])]
        for st, c in sorted(near, key=lambda x: -x[0])[:2]:
            x = {q: c[q] for q in ('id', 'block', 'event', 'sound', 'why', 'visual') if q in c}
            x.update(id='%s~' % c.get('id', '?'), at=t - a, dur=round(nxt - t - 0.1, 2), level=-40.0, gap_level=PAUSE_LEVEL, _layer=True, _pause=True)
            out.append(x)
    return out


def rules(sheet: dict) -> dict:
    return RULES_V2 if int(sheet.get('v') or 1) >= 2 else RULES_V1


# ── فحص الورقة ───────────────────────────────────────────────────────────────────────────────────
def ambience_errors(sheet: dict, blocks: list[dict], named: bool, man: dict, pending: set | None = None) -> list[str]:
    """جوّ المشاهد: يبدأ من أوّل كتلة، وكلّ مشهدٍ فرشٌ مسمّى بسببه، ولا جوّ يُشتقّ من الكلمات."""
    amb, errs = sheet.get('ambience') or [], []
    ids = [b['id'] for b in blocks if not b.get('reel_only')]
    if not amb or not ids or amb[0].get('from') != ids[0]:
        return ['جوّ المشاهد (ambience) لا يبدأ من أوّل كتلة: لكلّ مشهدٍ {"from","event","sound","why"}']
    last = -1
    for a in amb:
        w = 'الجوّ من %s' % a.get('from')
        if a.get('from') not in ids:
            errs.append(w + ': كتلة غير موجودة'); continue
        if ids.index(a['from']) <= last:
            errs.append(w + ': المشاهد ليست بترتيب الفيلم')
        last = ids.index(a['from'])
        if EVENTS.get(a.get('event'), (None, None))[1] != 'bed':
            errs.append('%s: «%s» ليس فرش مكان' % (w, a.get('event'))); continue
        if len((a.get('why') or '').strip()) < 6:
            errs.append(w + ': بلا سبب')
        if named:
            import sfx_sounds
            e = sfx_sounds.choice_error(a['event'], a.get('sound'), True, man, pending=pending)
            if e:
                errs.append('%s: %s' % (w, e))
    return errs


def lint(sheet: dict, blocks: list[dict], bt: dict, sfx_dir: str = SFX_DIR, library: bool = True) -> list[str]:
    errs = []
    by = {b['id']: b for b in blocks}
    keys = key_blocks(sheet, blocks)
    cues = expand(sheet.get('cues') or [])
    R, v2 = rules(sheet), int(sheet.get('v') or 1) >= 2
    named = os.path.abspath(sfx_dir) == os.path.abspath(SFX_DIR)     # مكتبة المصنع: المعاني معروفة فتُفحص قبل أيّ توليد
    man = manifest() if named else {}
    if not cues:
        return ['ورقة الإشارات فارغة — طبقة المحيط إلزامية (أمر 2026-11-22) لكن بمواضع مسمّاة']
    spans, sounds_used, layered = [], set(), set()
    pending = None
    if named and not library:
        import sfx_sounds
        pending = sfx_sounds.searched()
    if v2:
        errs += ambience_errors(sheet, blocks, named, man, pending)
    for c in cues:
        cid = c.get('id', '?')
        ev = c.get('event')
        if ev not in EVENTS:
            errs.append('%s: حدث مجهول «%s» (المسموح: %s)' % (cid, ev, ' '.join(sorted(EVENTS)))); continue
        if c.get('block') not in by:
            errs.append('%s: كتلة غير موجودة %s' % (cid, c.get('block'))); continue
        if len((c.get('why') or '').strip()) < 6:
            errs.append('%s: بلا سبب (why) — المؤثّر بلا دافعٍ في القصة حشو' % cid)
        anc, vis = (c.get('anchor') or '').strip(), (c.get('visual') or '').strip()
        if anc:
            if anchor_index(by[c['block']]['text'], anc) is None:
                errs.append('%s: المرساة «%s» ليست في نصّ %s — غير مُسوَّغ' % (cid, anc, c['block']))
        elif len(vis) < 10 and c.get('at') is None:
            errs.append('%s: لا مرساة في النصّ ولا وصف بصريّ (visual) — المؤثّر بلا مكانٍ مسمّى' % cid)
        cat, kind, lvl0 = EVENTS[ev]
        if kind != 'silence':
            if named:
                import sfx_sounds
                se = sfx_sounds.choice_error(ev, c.get('sound'), v2, man, pending=pending)
                if se and (v2 or library):
                    errs.append('%s: %s' % (cid, se))
                # الصوت العالي المعنى يلزمه ما يدلّ عليه في الكلام؛ والصراخ لا يكفيه وصف الصورة (أمر المالك 2026-12-24)
                said = by[c['block']]['text'] + ('' if c.get('sound') == 'صياح_رجال' else ' ' + vis + ' ' + (c.get('seen') or ''))
                sp = sfx_sounds.speech_error(c.get('sound'), said) if v2 and not c.get('_layer') else None
                if sp:
                    errs.append('%s: %s' % (cid, sp))
                sounds_used.add(c.get('sound') or ev)
            elif library and cat and not cat_files(sfx_dir, cat) and cat not in pro_categories():
                errs.append('%s: لا ملفّ للصنف %s في المكتبة' % (cid, cat))
            lvl = float(c.get('level', lvl0))
            cap = BED_UNDER_MAX if kind == 'bed' else UNDER_MAX
            if lvl > cap:
                errs.append('%s: المستوى تحت الكلام %+.0f dB أعلى من الحدّ %+.0f' % (cid, lvl, cap))
            gl = float(c.get('gap_level', min(lvl + 8, GAP_MAX)))
            if gl > GAP_MAX:
                errs.append('%s: المستوى بين الجمل %+.0f dB أعلى من %+.0f' % (cid, gl, GAP_MAX))
        st, en = cue_window(c, bt, by)
        spans.append((st, en, kind, ev, cid))
        if c.get('_layer'):
            layered.add(cid)
        # الإزاحة لا تُخرج المؤثّر من جملته: وقعَ صوتُ باب خيبر فوق اللقطة التالية (خيبر 2026-12-22، c81)
        ba, bb = bt[c['block']]
        if not ba - CUE_OUT <= st <= bb + CUE_OUT:
            errs.append('%s: يبدأ عند %.1f ث خارج جملته %s (%.1f–%.1f) — يُسمع فوق مشهدٍ آخر' % (cid, st, c['block'], ba, bb))
        if kind != 'silence':
            for k in keys:
                if k in bt and st < bt[k][1] - 0.05 and en > bt[k][0] + 0.05:
                    errs.append('%s: %s فوق جملةٍ مفتاحية %s — لا مؤثّر فوقها إلا الصمت' % (cid, ev, k))
    errs += rule_errors(cues, spans, by, R['film_max_x'])
    spots = sorted(s for s in spans if s[2] == 'spot' and s[4] not in layered)
    for i, s in enumerate(spots):
        win = [x for x in spots if s[0] <= x[0] < s[0] + 60]
        if len(win) > R['density_spot']:
            errs.append('كثافة: %d نقطة في الدقيقة من %.0f ث (الحدّ %d)' % (len(win), s[0], R['density_spot'])); break
    for a, b in zip(spots, spots[1:]):
        if b[0] - a[0] < R['spot_gap']:
            errs.append('%s و%s: نقطتان متقاربتان (%.1f ث < %.0f)' % (a[4], b[4], b[0] - a[0], R['spot_gap']))
    for s in spots:
        same = [x for x in spots if x[3] == s[3] and s[0] <= x[0] < s[0] + 60]
        if len(same) > REPEAT_MAX:
            errs.append('تكرار: %s %d مرّات في دقيقة من %.0f ث (الحدّ %d)' % (s[3], len(same), s[0], REPEAT_MAX)); break
    beds = [s for s in spans if s[2] == 'bed']
    for s in beds:
        live = sum(1 for x in beds if x[0] <= s[0] < x[1])
        if live > R['beds_max']:
            errs.append('%s: %d فرشٍ متزامن (الحدّ %d)' % (s[4], live, R['beds_max'])); break
    errs += density_errors(spans, bt, R, sorted(bt[k] for k in keys if k in bt) if R is RULES_V2 else ())
    if v2 and bt and max(v[1] for v in bt.values()) >= 240:
        if len(layered) < R['min_layered']:
            errs.append('الطبقات: %d فقط (الحدّ %d) — الضربات الكبرى تُسمع بأكثر من صوت (with)' % (len(layered), R['min_layered']))
        if named and len(sounds_used) < R['min_sounds']:
            errs.append('التنوّع: %d صوتاً مختلفاً فقط (الحدّ %d)' % (len(sounds_used), R['min_sounds']))
    return errs


def fit(sheet: dict, blocks: list[dict], bt: dict) -> tuple[dict, list[str]]:
    """يلائم الورقة مع أزمنة الصوت الفعلي بدل أن توقف المونتاج (خمسة أشواط من خيبر وعمّورية سقطت لأجل ثانية أو ثانيتين).

    الورقة تُكتب على أزمنة مقدّرة، فيزحف مؤثّرٌ على جملةٍ مفتاحية أو يتزاحم فرشان أو نقطتان. هذه فروق توقيت لا فروق معنى:
    يُقصّر ما يزحف، ويُؤخّر المتزاحم داخل جملته أو يُحذف، ويُمدّ الفرش ليسدّ الفراغ. يعيد (ورقةً جديدة، ما غُيّر)."""
    import copy
    s, log = copy.deepcopy(sheet), []
    by, R = {b['id']: b for b in blocks}, rules(sheet)
    keys = sorted(bt[k] for k in key_blocks(s, blocks) if k in bt)
    cues = [c for c in s.get('cues') or [] if c.get('event') in EVENTS and c.get('block') in by and c['block'] in bt]
    kind = lambda c: EVENTS[c['event']][1]
    win = lambda c: cue_window(c, bt, by)
    say = lambda c, w: log.append('%s (%s): %s' % (c.get('id', '?'), c['event'], w))
    out = []
    for c in cues:
        a, b = bt[c['block']]
        st, en = win(c)
        if not a <= st <= b:                                            # خارج جملته
            c['offset'] = float(c.get('offset', 0.0)) + (min(max(st, a), b - 0.2) - st)
            st, en = win(c); say(c, 'أُعيد إلى جملته')
        if kind(c) != 'silence':
            hit = next(((x, y) for x, y in keys if st < y - 0.05 and en > x + 0.05), None)
            if hit and hit[0] - 0.1 - st >= 0.6:
                c['dur'] = round(hit[0] - 0.1 - st, 2); say(c, 'قُصّر قبل جملة مفتاحية')
            elif hit:
                say(c, 'حُذف لأنه فوق جملة مفتاحية'); continue
            keep = []
            for w in c.get('with') or []:
                x = expand([dict(c, **{'with': [w]})])[1]
                x0, x1 = win(x)
                if any(x0 < y - 0.05 and x1 > z + 0.05 for z, y in keys):
                    room = min((z - 0.1 - x0 for z, y in keys if x1 > z and x0 < y), default=0)
                    if room < 0.4:
                        continue
                    w['dur'] = round(room, 2)
                keep.append(w)
            if c.get('with'):
                c['with'] = keep
        out.append(c)
    # النقاط: فاصلٌ أدنى، وتكرارٌ وكثافةٌ في الدقيقة، وفاصل الحدث نفسه. الدويّ أهمّها فلا يُحذف لأجل غيره
    done, dropped = [], set()
    for c in sorted((c for c in out if kind(c) == 'spot'), key=lambda c: win(c)[0]):
        st = win(c)[0]
        if done and st - win(done[-1])[0] < R['spot_gap']:
            need = R['spot_gap'] - (st - win(done[-1])[0]) + 0.02
            clear = not any(st + need < y and win(c)[1] + need > x for x, y in keys)
            if st + need <= bt[c['block']][1] - 0.2 and need <= 0.8 and clear:
                c['offset'] = float(c.get('offset', 0.0)) + need; st += need; say(c, 'أُخّر %.1f ث عن الذي قبله' % need)
            else:
                lose = done.pop() if c['event'] == 'boom' and done[-1]['event'] != 'boom' else c
                dropped.add(id(lose)); say(lose, 'حُذف لتزاحمه')
                if lose is c:
                    continue
        r = EVENT_RULES.get(c['event']) or {}
        same = [x for x in done if x['event'] == c['event']]
        cap = int((r.get('film_max') or 0) * R['film_max_x'])
        if (same and r.get('min_gap') and st - win(same[-1])[0] < r['min_gap']) or (cap and len(same) >= cap) or \
                sum(1 for x in same if st - win(x)[0] < 60) >= REPEAT_MAX or \
                sum(1 for x in done if st - win(x)[0] < 60) >= R['density_spot']:
            dropped.add(id(c)); say(c, 'حُذف لكثرته في موضعه'); continue
        done.append(c)
    out = [c for c in out if id(c) not in dropped]
    # الفرش: لا يزيد المتزامن على الحدّ، ثم يُمدّ آخرها ليسدّ الفراغ
    beds = sorted((c for c in out if kind(c) == 'bed'), key=lambda c: win(c)[0])
    for n, c in enumerate(beds):
        st = win(c)[0]
        live = [x for x in beds[:n] if win(x)[1] > st]
        while len(live) >= R['beds_max']:
            x = min(live, key=lambda q: win(q)[1])
            x['dur'] = round(max(0.5, st - win(x)[0] - 0.01), 2); say(x, 'انتهى قبل الفرش التالي')
            live = [q for q in live if win(q)[1] > st and q is not x]
    end = max((v[1] for v in bt.values()), default=0)
    if end >= 240:
        for _ in range(200):
            sp = sorted(((*win(c), c) for c in expand(out) if kind(c) != 'silence'), key=lambda x: x[0])
            t, fixed = 0.0, False
            for a, b, c in sp + [(end, end, None)]:
                if a - t > R['max_bare']:
                    prev = [x for x in beds if x in out and win(x)[1] <= t + 0.05 and win(x)[1] > t - 20]
                    if prev:
                        x = max(prev, key=lambda q: win(q)[1]); x0, x1 = win(x)
                        stop = min([a - R['max_bare'] / 2] + [z - 0.1 for z, y in keys if z >= x1 - 0.1])
                        if stop > x1 + 1:
                            x['dur'] = round(stop - x0, 2); say(x, 'مُدّ ليسدّ فراغاً'); fixed = True
                            break
                t = max(t, a + 1.5, b)
            if not fixed:
                break
    s['cues'] = out
    return s, log


def density_errors(spans: list, bt: dict, R: dict = RULES_V1, silent: list = ()) -> list[str]:
    """الكثافة الدنيا: عدد الإشارات في الدقيقة، وأطول فراغٍ بلا مؤثّر حيّ، والضربات المهيبة (أمر المالك 2026-12-21).
    silent: أزمنة الجمل المفتاحية؛ صمتها مفروض (كلام النبي ﷺ والدعاء) فلا يُحسب من الفراغ."""
    if not bt:
        return []
    end = max(v[1] for v in bt.values())
    if end < 240:                                    # القصير (ريلز) خارج هذه القاعدة
        return []
    errs = []
    live = [s for s in spans if s[2] != 'silence']
    per_min = len(live) / (end / 60.0)
    if per_min < R['min_per_min']:
        errs.append('كثافة دنيا: %.1f إشارة في الدقيقة (الحدّ %.0f) — %d إشارة لفيلم %.1f د تحتاج %d على الأقل'
                    % (per_min, R['min_per_min'], len(live), end / 60, int(R['min_per_min'] * end / 60 + 0.999)))
    cover = sorted((max(0.0, a), max(a + 1.5, b)) for a, b, *_r in live)
    bare = lambda x, y: (y - x) - sum(max(0.0, min(y, z) - max(x, k)) for k, z in silent)
    t, worst, at = 0.0, 0.0, 0.0
    for a, b in cover:
        if a > t and bare(t, a) > worst:
            worst, at = bare(t, a), t
        t = max(t, b)
    if end > t and bare(t, end) > worst:
        worst, at = bare(t, end), t
    if worst > R['max_bare']:
        errs.append('فراغ: %.0f ث بلا أيّ مؤثّر حيّ من %.0f ث (الحدّ %.0f) — أضف فرشاً أو حدثاً في موضعه' % (worst, at, R['max_bare']))
    if sum(1 for s in live if s[3] == 'boom') < R['min_boom']:
        errs.append('المهيب: أقلّ من %d ضربة عميقة (boom) في الفيلم — للكشف الكبير والقرار والمصرع' % R['min_boom'])
    return errs


def seen_errors(sheet: dict) -> list[str]:
    """قبل المونتاج والمقاطع حاضرة: كلّ ضربةٍ يسوّغها وصفٌ بصريّ وحده تُثبَّت بما رُئي في المقطع نفسه (seen)، لا بما طُلب من المولّد.
    الهرمزان 2026-12-23: أحد عشر مؤثراً كُتبت من أمر الصورة وخالفت ما خرج في المقطع."""
    return ['%s: «%s» مكتوبٌ من وصف الصورة لا من المقطع: شاهد المقطع واكتب في seen الثانية وما رُئي، أو اربطه بكلمة (anchor) أو احذفه'
            % (c.get('id', '?'), c.get('event')) for c in sheet.get('cues') or []
            if not (c.get('anchor') or '').strip() and EVENTS.get(c.get('event'), (0, ''))[1] == 'spot' and len((c.get('seen') or '').strip()) < 10]


def rule_errors(cues: list[dict], spans: list, by: dict, x: float = 1.0) -> list[str]:
    """قواعد الأحداث الموسّعة (EVENT_RULES): التسويغ بالنصّ، والسقف في الفيلم، والفاصل بين المرّتين."""
    errs, seen = [], {}
    for c in cues:
        ev, r = c.get('event'), EVENT_RULES.get(c.get('event'))
        if not r or c.get('block') not in by:
            continue
        stems = r.get('stems')
        if stems:
            ctx = plain(by[c['block']].get('text', '') + ' ' + (c.get('visual') or '') + ' ' + (c.get('anchor') or ''))
            if not any(st in ctx for st in stems):
                errs.append('%s: %s بلا ما يسوّغه في نصّ الكتلة أو الوصف البصريّ (يلزم أحد: %s)'
                            % (c.get('id', '?'), ev, '، '.join(stems[:6])))
    for st, en, kind, ev, cid in sorted(spans):
        r = EVENT_RULES.get(ev)
        if not r:
            continue
        seen.setdefault(ev, []).append((st, cid))
    for ev, hits in seen.items():
        r = EVENT_RULES[ev]
        cap = int((r.get('film_max') or 0) * x)
        if cap and len(hits) > cap:
            errs.append('%s: %d مرّة في الفيلم (الحدّ %d) — الكثرة تجعله توقيعاً مكرّراً' % (ev, len(hits), cap))
        for (a, ca), (b, cb) in zip(hits, hits[1:]):
            if r.get('min_gap') and b - a < r['min_gap']:
                errs.append('%s و%s: %s مرّتين بينهما %.0f ث (الحدّ %d)' % (ca, cb, ev, b - a, r['min_gap']))
    return errs


# ── الاختيار والتصيير ────────────────────────────────────────────────────────────────────────────
# فئات الأرشيف الاحترافي التي لا مقابل لها في مكتبة CC0: بديلها الأقرب حين لا يُفكّ الأرشيف (جلسة بلا مفتاح)
FALLBACK_CAT = {'armor': 'leather', 'spear': 'swords', 'desert': 'wind', 'boom': 'impact', 'sigh': 'breath',
                'groan': 'breath'}


def cat_files(sfx_dir: str, cat: str) -> list[str]:
    """ملفّات الفئة (مكتبة CC0 + الأرشيف الاحترافي إن فُكّ)، وإلا ملفّات بديلها الأقرب."""
    for c in (cat, FALLBACK_CAT.get(cat)):
        got = sorted(glob.glob(os.path.join(sfx_dir, '%s_*.ogg' % c))) if c else []
        if got:
            return got
    return []


def pro_categories() -> set[str]:
    p = os.path.join(SFX_DIR, 'pro_index.json')
    return set((json.load(open(p, encoding='utf-8')).get('counts') or {}).keys()) if os.path.exists(p) else set()


def manifest() -> dict:
    """قياسات مكتبة CC0 (manifest.json) والأرشيف الاحترافي المختوم (pro_index.json — أمر المالك 2026-12-21)."""
    out = {}
    for name in ('pro_index.json', 'manifest.json'):
        p = os.path.join(SFX_DIR, name)
        if os.path.exists(p):
            out.update(json.load(open(p, encoding='utf-8')).get('files') or {})
    return out


def candidates(c: dict, sfx_dir: str, man: dict) -> list[str]:
    """ملفّات الإشارة: في مكتبة المصنع بالصوت المسمّى وحده، وفي غيرها (اختبار) بصنف الحدث."""
    import sfx_sounds
    ev = c['event']
    if sfx_sounds.table(sfx_dir):
        fs = [os.path.join(sfx_dir, f) for f in sfx_sounds.files_for(ev, c.get('sound'), sfx_dir, man)]
        fs = [f for f in fs if os.path.exists(f)]            # الأرشيف الاحترافي قد لا يُفكّ في هذه الجلسة
    else:
        fs = [f for f in cat_files(sfx_dir, EVENTS[ev][0]) if (man.get(os.path.basename(f)) or {}).get('status') != 'reject']
    if c.get('file'):
        fs = [f for f in fs if f.endswith(os.sep + c['file'])] or fs
    return fs


def file_dur(f: str, man: dict) -> float:
    d = (man.get(os.path.basename(f)) or {}).get('dur')
    if d:
        return float(d)
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def lead_of(f: str) -> float:
    import sfx_sounds
    return sfx_sounds.LEAD.get((sfx_sounds.table(os.path.dirname(f)).get(os.path.basename(f)) or {}).get('sound'), 0.06)


def pick_files(cues: list[dict], spans: list, sfx_dir: str = SFX_DIR, man: dict | None = None) -> list:
    """لكلّ إشارةٍ (ملفّ، بداية داخل الملفّ): تناوبٌ يتجنّب الملفّ نفسه قبل REUSE_S، والنقطة تبدأ من ضربةٍ مقيسة في الملفّ
    (onsets) لا من أوّله، وفي كلّ مرّةٍ من ضربةٍ أخرى."""
    man = manifest() if man is None else man
    last, used, out = {}, {}, []
    for c, (st, en, kind, ev, cid) in zip(cues, spans):
        fs = [] if kind == 'silence' else candidates(c, sfx_dir, man)
        # الأقدم استعمالاً أوّلاً، ثم ترتيبٌ ثابت من سبب الإشارة نفسها: أرشيفٌ كبير لا يُعيد أوّل ملفّ في كلّ فيلم
        salt = (c.get('why') or '') + (c.get('block') or '')
        fs.sort(key=lambda f: (last.get(f, -1e9), hashlib.md5((salt + os.path.basename(f)).encode()).hexdigest()))
        if not fs:
            out.append((None, 0.0)); continue
        f = fs[0]; last[f] = st
        n = used.get(f, 0); used[f] = n + 1
        if kind == 'spot':
            on = (man.get(os.path.basename(f)) or {}).get('onsets') or [0.0]
            off = max(0.0, on[n % len(on)] - lead_of(f)) + 0.01 * (n // len(on))
        else:
            room = max(0.0, file_dur(f, man) - (en - st))
            off = room * ((n * 0.37) % 1.0)
        out.append((f, round(off, 2)))
    return out


def reuse_errors(spans: list, files: list) -> list[str]:
    errs, seen = [], {}
    for (st, en, kind, ev, cid), (f, off) in zip(spans, files):
        if not f:
            continue
        k = (f, off)
        if f in seen and st - seen[f][0] < REUSE_S and seen[f][1] == off:
            errs.append('%s: الملفّ %s نفسه وبالبداية نفسها بعد %.0f ث فقط' % (cid, os.path.basename(f), st - seen[f][0]))
        seen[f] = (st, off)
    return errs


def _load(f: str, off: float, dur: float, eq: str | None) -> np.ndarray:
    af = ['aresample=%d' % SR] + ([eq] if eq else [])
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(off), '-t', '%.3f' % dur, '-i', f, '-ac', '1',
                          '-af', ','.join(af), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def loop_to(y: np.ndarray, n: int, fade_s: float = 0.6) -> np.ndarray:
    """يمدّ الفرش القصير إلى n عيّنةً بتداخلٍ عند كلّ وصلة. كان الفرش ينقطع في وسط مشهده حين يقصر ملفّه (خيبر c10)."""
    k = min(int(fade_s * SR), len(y) // 3)
    if len(y) >= n or k < 1:
        return y[:n]
    r = np.sin(np.linspace(0, np.pi / 2, k)).astype(np.float32)
    out = y.copy()
    while len(out) < n:
        out = np.concatenate([out[:-k], out[-k:] * r[::-1] + y[:k] * r, y[k:]])
    return out[:n]


def _env(x: np.ndarray, att: float, rel: float, hop: int = 480) -> np.ndarray:
    """غلاف RMS بهجومٍ وتحرّرٍ (لكلّ 10 مللي ث) ثم يُمدّ إلى طول الإشارة."""
    n = len(x) // hop + 1
    r = np.sqrt(np.array([np.mean(x[i * hop:(i + 1) * hop] ** 2) if i * hop < len(x) else 0.0 for i in range(n)]) + 1e-12)
    a, b = np.exp(-hop / (att * SR)), np.exp(-hop / (rel * SR))
    e = np.empty_like(r); s = 0.0
    for i, v in enumerate(r):
        k = a if v > s else b
        s = k * s + (1 - k) * v
        e[i] = s
    return np.repeat(e, hop)[:len(x)]


def max_harsh(y: np.ndarray, win_s: float = 0.4) -> float:
    """أعلى حصّة 2–6 كيلوهرتز في نوافذ المقطع المسموعة (في حدود 20 dB من ذروته)."""
    import sfx_library
    W = int(win_s * SR)
    if len(y) < W:
        return sfx_library.harsh_share(y)
    top = max(rms_db(y[i:i + W]) for i in range(0, len(y) - W + 1, W))
    hs = [sfx_library.harsh_share(y[i:i + W]) for i in range(0, len(y) - W + 1, W) if rms_db(y[i:i + W]) > top - 20]
    return max(hs) if hs else 0.0


def active_db(x: np.ndarray, floor: float, win_s: float = 0.4) -> float:
    """RMS بالديسيبل على النوافذ المسموعة فقط (فوق floor) — لا يخفضه الصمت بين الجمل."""
    W = max(1, int(win_s * SR))
    ws = [x[i:i + W] for i in range(0, max(1, len(x) - W + 1), W)] or [x]
    act = [w for w in ws if rms_db(w) > floor]
    return rms_db(np.concatenate(act)) if act else rms_db(x)


def write_wav(path: str, y: np.ndarray) -> None:
    with wave.open(path, 'wb') as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR)
        wv.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())


def rms_db(x: np.ndarray) -> float:
    return float(20 * np.log10(np.sqrt(np.mean(x * x)) + 1e-9))


def render(sheet: dict, blocks: list[dict], bt: dict, voice: np.ndarray, out: str | None = None,
           sfx_dir: str = SFX_DIR, man: dict | None = None, cuts: list[float] | None = None) -> np.ndarray:
    """مسار المؤثّرات وحده: كلّ إشارة بكسبها المقيس إلى REF ثم مستواها النسبيّ للصوت، وتلاشٍ دخولاً وخروجاً،
    ودكٌّ يقوده الكلام نفسه: تحت الكلام = level، وبين الجمل = gap_level، وصمتٌ تامّ فوق الجمل المفتاحية والصمت."""
    man = manifest() if man is None else man
    by = {b['id']: b for b in blocks}
    cues, v2 = expand(sheet.get('cues') or []), sheet.get('v') == 2
    if v2:
        cues = cues + pauses(cues, bt, by, cuts)
    spans = [cue_window(c, bt, by) + (EVENTS[c['event']][1], c['event'], c.get('id', '?')) for c in cues]
    files = pick_files(cues, spans, sfx_dir, man)
    n = len(voice)
    under = np.zeros(n, np.float32); gaps = np.zeros(n, np.float32)
    v_ref = active_db(voice, -35.0)                      # جهارة الكلام في نوافذه المسموعة وحدها
    mute = np.ones(n, np.float32)
    keys = key_blocks(sheet, blocks)
    for k in keys:
        if k in bt:
            i, j = int(max(0, bt[k][0] - 0.2) * SR), int(min(n / SR, bt[k][1] + 0.2) * SR)
            mute[i:j] = 0.0
    for c, (st, en, kind, ev, cid), (f, off) in zip(cues, spans, files):
        if kind == 'silence':
            mute[int(max(0, st) * SR):int(min(n / SR, en) * SR)] = 0.0; continue
        if kind == 'spot' and f:                              # الملفّ يبدأ قبل ضربته، فيُقدَّم حتى تقع الضربة على st
            on = [o for o in (man.get(os.path.basename(f)) or {}).get('onsets') or [0.0] if o >= off - 0.02]
            st -= (on[0] - off) if on else 0.0
        i, j = int(max(0, st) * SR), int(min(n / SR, en) * SR)
        if not f or j <= i:
            continue
        m = man.get(os.path.basename(f)) or {}
        y = _load(f, off, (j - i) / SR, m.get('eq'))
        if not len(y):
            continue
        import sfx_library
        if not m.get('eq') and max_harsh(y) > 0.40:                     # مقطعٌ حادّ ولو في لحظة ⇒ يُروَّض قبل الدخول
            y = _load(f, off, (j - i) / SR, sfx_library.TAME)
        if kind == 'bed':
            y = loop_to(y, j - i)
        y = y / (10 ** (active_db(y, -60.0) / 20))          # المؤثّر بجهارته الفعلية = 0 dB، ثم مستواه النسبيّ للكلام
        y = y * 10 ** (v_ref / 20)
        fi = int((0.02 if kind == 'spot' else 0.8) * SR); fo = int((0.3 if kind == 'spot' else 1.2) * SR)
        fi, fo = min(fi, len(y) // 3), min(fo, len(y) // 2)
        if fi: y[:fi] *= np.linspace(0, 1, fi)
        if fo: y[-fo:] *= np.linspace(1, 0, fo)
        lv = float(c.get('level', EVENTS[ev][2])); gl = float(c.get('gap_level', min(lv + 8, GAP_MAX)))
        if v2 and kind == 'spot' and not c.get('_pause'):
            lv = max(lv, min(lv + SPOT_BOOST_V2, UNDER_MAX))
        seg = slice(i, i + len(y))
        under[seg] += y * 10 ** (lv / 20)
        gaps[seg] += y * 10 ** (gl / 20)
    env = _env(voice, 0.06, 0.45)
    thr = 10 ** ((v_ref - 14) / 20)
    w = np.clip(env / thr, 0, 1).astype(np.float32)         # 1 = كلام، 0 = بين الجمل
    mute_s = np.convolve(mute, np.ones(int(0.15 * SR)) / int(0.15 * SR), mode='same').astype(np.float32)
    y = (w * under + (1 - w) * gaps) * mute_s
    # سقفٌ يقوده الكلام: لا يعلو المسار فوق الكلام الحاضر بأكثر من CEIL_UNDER (يمنع ضربةً تطغى على كلمةٍ خافتة)
    venv = _env(voice, 0.005, 0.25)
    senv = _env(y, 0.002, 0.15)
    ceil_ = np.where(w > 0.5, venv * 10 ** (CEIL_UNDER / 20), 10 ** (GAP_CEIL_DBFS / 20)).astype(np.float32)
    g = np.minimum(1.0, ceil_ / (senv + 1e-9))
    k = int(0.01 * SR)
    g = np.convolve(g, np.ones(k) / k, mode='same').astype(np.float32)
    y = y * g
    y = deharsh(voice, limit(y, 10 ** (PEAK_FAIL / 20) * 0.85))
    y, healed = heal(voice, y, [bt[k] for k in keys if k in bt])
    for h in healed:
        print('↻ المزيج أصلح نفسه:', h, flush=True)
    pk = float(np.abs(y).max()) if len(y) else 0.0
    lim = 10 ** (PEAK_FAIL / 20) * 0.9
    if pk > lim:
        y *= lim / pk
    if out:
        write_wav(out, y)
    return y


def limit(y: np.ndarray, top: float) -> np.ndarray:
    """يخفض الذروة في موضعها وحدها. كانت ضربةٌ واحدة عالية تُخفض مؤثّرات الفيلم كلّها بفارقها (heal يضرب المسار كلّه)."""
    H = int(0.01 * SR); n = len(y) // H + 1
    pk = np.zeros(n + 6, np.float32)
    pad = np.zeros(n * H, np.float32); pad[:len(y)] = np.abs(y)
    pk[3:3 + n] = pad.reshape(n, H).max(1)
    near = np.max([pk[i:i + n] for i in range(7)], axis=0)                 # أعلى ذروةٍ في ±30 مث
    g = np.minimum(1.0, top / (near + 1e-9))
    at = (np.arange(n) + 0.5) * H
    return y * np.interp(np.arange(len(y)), at, g).astype(np.float32)


def heal(voice: np.ndarray, stem: np.ndarray, key_spans: list | None = None, win_s: float = 0.4, rounds: int = 6) -> tuple:
    """المزيج يصلح ما ترفضه mix_gate بدل أن يوقف المونتاج (أمر المالك 2026-12-23: لا شيء يوقف الإنتاج ولو باحتمال 0.1).
    كلّ نافذةٍ مخالفة تُخفَّض إلى ما دون حدّها بتلاشٍ ناعم، وما بقي بعد الجولات يُكتم في موضعه وحده. يعيد (المسار، ما أُصلح)."""
    n = min(len(voice), len(stem)); W = int(win_s * SR)
    y, notes = stem.astype(np.float32).copy(), []
    if n < W:
        return y, notes
    speech = active_db(voice[:n], -35.0) - 8.0
    for r in range(rounds + 1):
        errs = mix_gate(voice, y, key_spans, win_s)
        if not errs:
            return y, notes
        if r == 0:
            notes = errs[:6]
        last = r == rounds
        g = np.ones(len(y), np.float32)
        harsh = set(_harsh_windows(voice, y, win_s)); rel = []
        for i in range(0, n - W, W):
            vd, sd = rms_db(voice[i:i + W]), rms_db(y[i:i + W])
            k = 1.0
            if vd > speech:
                over = sd - vd - (WIN_FAIL - 1.5)
                rel.append(sd - vd)
                if over > 0:
                    k = 0.0 if last else 10 ** (-over / 20)
            if i in harsh:
                k = 0.0 if last else min(k, 0.35)
            if k < 1:
                g[i:i + W] = np.minimum(g[i:i + W], k)
        for a, b in key_spans or []:
            g[int(max(0, a - 0.05) * SR):int((b + 0.05) * SR)] = 0.0
        m = int(0.04 * SR)                                       # يبدأ الخفض قبل النافذة بلحظة فلا نقرة
        low = np.flatnonzero(np.diff(g) != 0)
        if len(low):
            s = g.copy()
            for q in low:
                s[max(0, q - m):q + m] = np.minimum(s[max(0, q - m):q + m], min(g[q], g[q + 1]))
            c = np.concatenate([[0.0], np.cumsum(s, dtype=np.float64)])
            h = m // 2
            idx = np.arange(len(s))
            lo, hi = np.maximum(0, idx - h), np.minimum(len(s), idx + h)
            g = np.minimum(s, ((c[hi] - c[lo]) / np.maximum(1, hi - lo))).astype(np.float32)
        y = y * g
        if rel and float(np.median(rel)) > MEDIAN_FAIL:
            y *= 10 ** ((MEDIAN_FAIL - 1.0 - float(np.median(rel))) / 20)
        pk = float(np.abs(y).max())
        if pk > 10 ** (PEAK_FAIL / 20):
            y *= 10 ** (PEAK_FAIL / 20) * 0.9 / pk
    return y, notes


def ambience(sheet: dict, blocks: list[dict], bt: dict, voice: np.ndarray, out: str | None = None,
             sfx_dir: str = SFX_DIR, man: dict | None = None) -> np.ndarray:
    """جوّ المكان من أوّل الفيلم إلى آخره مساراً واحداً متّصلاً: لكلّ مشهدٍ فرشُه المسمّى في الورقة، يذوب في الذي بعده.

    كان mont_hybrid يأخذ لكلّ لقطةٍ ملفّاً عشوائياً من صنفٍ تدلّ عليه كلمة في نصّها، فتُسمع سيوفٌ وجموعٌ لم تطلبها الورقة ولم
    تمرّ على مراجعة. الورقة القديمة بلا ambience يكون جوّها ريحاً خفيفة محايدة وحدها."""
    man = manifest() if man is None else man
    n = len(voice); film = n / SR
    scenes = [a for a in sheet.get('ambience') or [] if a.get('from') in bt] or \
        [{'from': None, 'event': 'wind', 'sound': 'ريح_خفيفة', 'why': 'جوّ محايد'}]
    starts = [0.0] + [bt[a['from']][0] for a in scenes[1:]] + [film]
    v_ref = active_db(voice, -35.0)
    y = np.zeros(n, np.float32); used = {}
    for q, a in enumerate(scenes):
        fs = candidates(a, sfx_dir, man)
        if not fs:
            continue
        f = min(fs, key=lambda p: (used.get(p, 0), hashlib.md5((str(a.get('why')) + os.path.basename(p)).encode()).hexdigest()))
        used[f] = used.get(f, 0) + 1
        i = int(max(0.0, starts[q] - AMB_FADE / 2) * SR); j = min(n, int((starts[q + 1] + AMB_FADE / 2) * SR))
        x = _load(f, 0.0, (j - i) / SR, (man.get(os.path.basename(f)) or {}).get('eq'))
        if j - i < SR // 10 or len(x) < SR // 2:
            continue
        x = loop_to(x, j - i)
        x = x / (10 ** (active_db(x, -60.0) / 20)) * 10 ** ((v_ref + float(a.get('level', AMB_LEVEL))) / 20)
        k = min(int(AMB_FADE * SR), len(x) // 2)
        r = np.sin(np.linspace(0, np.pi / 2, k)).astype(np.float32)
        x[:k] *= r; x[-k:] *= r[::-1]
        y[i:i + len(x)] += x
    w = np.clip(_env(voice, 0.08, 0.6) / 10 ** ((v_ref - 14) / 20), 0, 1).astype(np.float32)
    y = np.clip(y * (w + (1 - w) * 10 ** ((AMB_LIFT_V2 if sheet.get('v') == 2 else AMB_LIFT) / 20)), -0.5, 0.5)
    if out:
        write_wav(out, y)
    return y


def _harsh_windows(voice: np.ndarray, stem: np.ndarray, win_s: float = 0.4) -> list[int]:
    """بدايات النوافذ التي تحكم عليها mix_gate بالحدّة — المعيار نفسه حرفياً."""
    n = min(len(voice), len(stem)); W = int(win_s * SR); out = []
    speech = active_db(voice[:n], -35.0) - 8.0
    f = np.fft.rfftfreq(W, 1 / SR); band = (f >= 2000) & (f < 6000); win = np.hanning(W)
    for i in range(0, n - W, W):
        sd = rms_db(stem[i:i + W])
        if sd > speech - 16:
            S = np.abs(np.fft.rfft(stem[i:i + W] * win)) ** 2
            share = S[band].sum() / (S.sum() + 1e-12)
            if share > HARSH_FAIL and sd + 10 * np.log10(share + 1e-12) > speech + 8 - 20:
                out.append(i)
    return out


def deharsh(voice: np.ndarray, stem: np.ndarray, win_s: float = 0.4, rounds: int = 4) -> np.ndarray:
    """درس عمّورية 2026-12-20: سقط مونتاجٌ كامل بعد ساعة لأنّ نافذةً واحدة من المؤثّرات حادّة (2–6 كيلوهرتز).
    المصيِّر يضمن الآن بوّابته: كلّ نافذةٍ تحكم عليها mix_gate بالحدّة تُخفَّض حزمتها 2–6 كيلوهرتز وحدها
    (بهامشٍ وتلاشٍ متقاطع فلا نقرة)، ويُعاد الفحص حتى تمرّ. لا يمسّ النوافذ السليمة."""
    y = stem.astype(np.float32).copy(); W = int(win_s * SR); M = int(0.05 * SR)
    for _ in range(rounds):
        bad = _harsh_windows(voice, y, win_s)
        if not bad:
            break
        for i in bad:
            a, b = max(0, i - M), min(len(y), i + W + M)
            seg = y[a:b].astype(np.float64)
            F = np.fft.rfft(seg); f = np.fft.rfftfreq(len(seg), 1 / SR)
            F[(f >= 1800) & (f < 6500)] *= 0.3                 # −10 dB في الحزمة الحادّة وحدها
            t = np.fft.irfft(F, len(seg)).astype(np.float32)
            x = np.ones(len(seg), np.float32)
            ra, rb = i - a, b - (i + W)
            if ra: x[:ra] = np.linspace(0, 1, ra)
            if rb: x[-rb:] = np.linspace(1, 0, rb)
            y[a:b] = x * t + (1 - x) * y[a:b]
    return y


# ── فحص المسار المصيَّر ──────────────────────────────────────────────────────────────────────────
def mix_gate(voice: np.ndarray, stem: np.ndarray, key_spans: list | None = None, win_s: float = 0.4) -> list[str]:
    errs = []
    n = min(len(voice), len(stem)); voice, stem = voice[:n], stem[:n]
    pk = 20 * np.log10(float(np.abs(stem).max()) + 1e-9) if n else -120
    if pk > PEAK_FAIL:
        errs.append('ذروة مسار المؤثّرات %.1f dBFS فوق %.0f' % (pk, PEAK_FAIL))
    W = int(win_s * SR); rel, harsh_bad = [], 0
    speech = active_db(voice, -35.0) - 8.0          # نافذة كلامٍ = كلامٌ حاضرٌ بجهارته لا طرفُ كلمةٍ عند الصمت
    for i in range(0, n - W, W):
        v, s = voice[i:i + W], stem[i:i + W]
        vd, sd = rms_db(v), rms_db(s)
        if vd > speech:
            rel.append(sd - vd)
            if sd - vd > WIN_FAIL:
                errs.append('عند %.1f ث: المؤثّر %+.1f dB نسبةً للكلام (الحدّ %+.0f)' % (i / SR, sd - vd, WIN_FAIL))
        if sd > speech - 16:                        # الحدّة تُحكم حيث يُسمع المؤثّر فعلاً
            S = np.abs(np.fft.rfft(s * np.hanning(W))) ** 2; f = np.fft.rfftfreq(W, 1 / SR)
            share = S[(f >= 2000) & (f < 6000)].sum() / (S.sum() + 1e-12)
            # حادٌّ = حصّةٌ عالية **و**طاقة الحزمة نفسها في حدود 20 dB من الكلام (الخطوة الخافتة على الرمل ليست حدّة)
            if share > HARSH_FAIL and sd + 10 * np.log10(share + 1e-12) > speech + 8 - 20:
                harsh_bad += 1
                if harsh_bad <= 3:
                    errs.append('عند %.1f ث: حدّة 2–6 كيلوهرتز (%.2f) مسموعة' % (i / SR, share))
    if rel and float(np.median(rel)) > MEDIAN_FAIL:
        errs.append('وسيط المؤثّرات تحت الكلام %+.1f dB أعلى من %+.0f' % (float(np.median(rel)), MEDIAN_FAIL))
    for a, b in key_spans or []:
        i, j = int(a * SR), int(b * SR)
        if j > i and rms_db(voice[i:j]) > -40 and rms_db(stem[i:j]) - rms_db(voice[i:j]) > KEY_FAIL:
            errs.append('مؤثّرٌ مسموع فوق جملةٍ مفتاحية (%.1f–%.1f ث)' % (a, b))
    return errs


# ── مسودّة من الكلمات (اقتراح يُراجَع) ────────────────────────────────────────────────────────────
DRAFT_MAP = {'hooves': 'hooves', 'horses': 'gallop', 'swords': 'sword_clash', 'battle': 'battle', 'armor': 'leather',
             'bowstring': 'arrows', 'arrows': 'arrows', 'crowd': 'crowd', 'footsteps': 'footsteps', 'marching': 'marching',
             'night': 'night', 'fire': 'fire', 'wind': 'wind', 'shout': 'crowd', 'breath': 'breath', 'elephants': None}


def draft(blocks: list[dict]) -> dict:
    import sfx_auto
    cues = []
    for b in blocks:
        t = sfx_auto.plain(b['text'])
        for cat, rx, _ in sfx_auto.RULES:
            m = rx.search(t)
            if m and DRAFT_MAP.get(cat):
                cues.append({'id': 'c%02d' % (len(cues) + 1), 'block': b['id'], 'event': DRAFT_MAP[cat],
                             'anchor': m.group(0).strip(), 'why': 'TODO: سبب سرديّ — احذف الإشارة إن لم يكن لها سبب'})
                break
    first = next((b['id'] for b in blocks if not b.get('reel_only')), None)
    return {'v': 2, 'key_blocks': [], 'cues': cues,
            'ambience': [{'from': first, 'event': 'wind', 'sound': 'ريح_خفيفة', 'why': 'TODO: جوّ المشهد الأول، ثم سطرٌ لكلّ مشهد'}]}


def _pcm(p: str) -> np.ndarray:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


V1_FILMS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ops', 'state', 'sfx_v1_films.json')   # أوراق خُتمت قبل الإصدار الثاني


def slug_of(proj: str) -> str:
    for n in ('film_plan.json', 'publish.json'):
        p = os.path.join(proj, n)
        if os.path.exists(p):
            with open(p, encoding='utf-8') as fh:
                s = json.load(fh).get('slug')
            if s:
                return s
    return os.path.basename(os.path.abspath(proj))


def timing_only(e: str) -> bool:
    """خطأ كمّ أو توقيت لا خطأ معنى: يُطبع في المونتاج ولا يوقفه، وقد أُوقف عليه قبل الصور في مرحلة الصوت."""
    return e.startswith(('كثافة', 'فراغ', 'المهيب', 'الطبقات', 'التنوّع', 'تكرار')) or 'متقاربتان' in e or 'متزامن' in e or \
        'مرّتين بينهما' in e or 'مرّة في الفيلم' in e


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    if len(a) < 2:
        print(__doc__); return 2
    # أمر المالك 2026-12-19: توفّر ملفات المكتبة شرطُ المونتاج لا الصوت ولا الصور؛ فبوابة ما قبل الإنتاج
    # تفحص قواعد الورقة بـ--no-library، والمونتاج (mont_hybrid) يفحص المكتبة كاملة قبل المزج.
    library = '--no-library' not in a
    # --fit: ما يُصلحه fit من فروق التوقيت وحدها لا يُعدّ مانعاً (المونتاج يلائم الورقة بنفسه)
    fitted = '--fit' in a

    a = [x for x in a if x not in ('--no-library', '--fit')]
    cmd, proj = a[0], a[1]
    if cmd in ('render', 'gate') and len(a) < 4:
        print('الاستعمال: sfx_cues.py %s <proj> <voice.wav> <sfx_stem.wav>' % cmd); return 2
    blocks = json.load(open(os.path.join(proj, 'blocks.json'), encoding='utf-8'))
    if cmd == 'draft':
        print(json.dumps(draft(blocks), ensure_ascii=False, indent=1)); return 0
    if not os.path.exists(os.path.join(proj, 'sfx_cues.json')):
        print('⛔ لا ورقة إشارات مؤثّرات (sfx_cues.json) — تُكتب مع السيناريو قبل أيّ توليد؛ المسودّة: sfx_cues.py draft <proj>')
        return 1
    sheet = json.load(open(os.path.join(proj, 'sfx_cues.json'), encoding='utf-8'))
    bt = block_times(proj, blocks)
    if fitted:
        sheet, log = fit(sheet, blocks, bt)
        for x in log:
            print('↻', x)
    errs = lint(sheet, blocks, bt, library=library)
    if fitted:
        errs = [e for e in errs if not timing_only(e)]
    if cmd == 'lint' and int(sheet.get('v') or 1) < 2 and slug_of(proj) not in json.load(open(V1_FILMS, encoding='utf-8'))['films']:
        errs.append('الورقة بالإصدار الأول: اجعلها "v": 2 باسم الصوت (sound) وجوّ المشاهد (ambience) والطبقات (with)')
    if cmd == 'lint' and library and slug_of(proj) not in json.load(open(V1_FILMS, encoding='utf-8'))['films']:
        errs += seen_errors(sheet)
    if cmd in ('render', 'gate') and not errs:
        by = {b['id']: b for b in blocks}
        cues = expand(sheet.get('cues') or [])
        spans = [cue_window(c, bt, by) + (EVENTS[c['event']][1], c['event'], c.get('id', '?')) for c in cues]
        errs += reuse_errors(spans, pick_files(cues, spans))
    if cmd == 'render' and not errs:
        render(sheet, blocks, bt, _pcm(a[2]), a[3])
    if cmd == 'gate':
        keys = key_blocks(sheet, blocks)
        errs += mix_gate(_pcm(a[2]), _pcm(a[3]), [bt[k] for k in keys if k in bt])
    for e in errs:
        print('⛔', e)
    if not errs:
        print('✓ ورقة الإشارات%s سليمة: %d إشارة' % (' والمسار' if cmd == 'gate' else '', len(sheet.get('cues') or [])))
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main())
