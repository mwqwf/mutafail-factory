# -*- coding: utf-8 -*-
"""ريلا «يا سارية الجبل» و«الفارس الذي غاصت فرسه» من سلسلة «عجائب من التاريخ» (طلب المالك 2026-12-24: أقوى وأصلح للانتشار وأفضل من كل ما سبق، ثم «اصنع 2 لا واحدة»).

يستعمل إعداد الدفعة الأولى ops/research/ajaib/build.py. الجديد: النداء بصوت مستقل يتردد صداه، ويفتتح الريل الأول ويتكرر ثلاث مرات.
    python3 ops/research/ajaib4/build.py
"""
import importlib.util
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("ajaib_build", HERE.parent / "ajaib" / "build.py")
a = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(a)
q, NABI = a.q, a.NABI

MEN = "warriors in plain sand-coloured wide robes over mail shirts, round leather shields and wound turbans that leave ears and neck visible, all seen from directly behind"
SARIYA = "a tall horseman in a dark green wide cloak and a white tightly wound turban that leaves his ears and neck visible, on a black horse, seen from directly behind with his head straight"
SEATED = "rows of men in plain wide robes and wound turbans sitting on the ground, all seen from directly behind"
FOE = "an enormous Sasanian Persian army: armoured horsemen with tall iron helmets and full mail veils hiding their faces, long lances, plain unmarked shields"
ERA = ("Period details: year 644, either the dry rocky mountains of southern Persia or an oasis of palm trees and low mudbrick houses; no domes, no minarets, "
       "no banners, no emblems, no modern objects. ")

SURAQA = "a tall Bedouin rider in a rust-red wide cloak and a dark brown tightly wound turban that leaves his ears and neck visible, seen from directly behind with his head straight"
HIJRA = "Period details: year 622, Arabian desert and Red Sea coast, black goat-hair tents or low mudbrick houses only where asked, no domes, no minarets, no banners, no modern objects. "

SHOUT = "يَا سَارِيَةُ، الجَبَلَ!"
SHOUTS = ("d01_1", "d01_8", "d01_12")      # نداء عمر رضي الله عنه: صوت مستقل وصدى
REELS = [
 dict(id="d01", event="يا سارية الجبل", structure=["نداء غامض", "لغز المسافة", "جيش محاصر", "المدينة", "نداء", "حيرة", "كشف", "نصر", "سر النداء"], period=ERA,
  title="صوت من المدينة سمعه جيش في بلاد فارس! كيف وصل؟",
  blocks=[(SHOUT, ["a"]),
          ("نِدَاءٌ سَمِعَهُ جَيْشٌ كَامِلٌ،| وَصَاحِبُهُ| فِي بَلَدٍ بَعِيدٍ!", ["b", "c"]),
          ("قَبْلَ نَحْوِ أَلْفٍ وَأَرْبَعِمِئَةِ سَنَةٍ!| لَا هَاتِفَ،| وَلَا مُكَبِّرَ صَوْتٍ!", ["d"]),
          ("كَانَ جَيْشُ المُسْلِمِينَ| فِي بِلَادِ فَارِسَ،| وَالعَدُوُّ يُطْبِقُ عَلَيْهِمْ!", ["e", "f"]),
          ("وَكَادُوا يَهْلِكُونَ.", ["g"]),
          ("وَفِي المَدِينَةِ| كَانَ عُمَرُ بْنُ الخَطَّابِ رَضِيَ اللهُ عَنْهُ| يَخْطُبُ عَلَى المِنْبَرِ.", ["h"]),
          ("وَفَجْأَةً| نَادَى فِي وَسَطِ خُطْبَتِهِ:", ["i"]),
          (SHOUT, ["j"]),
          ("لَمْ يَفْهَمِ النَّاسُ!| فَسَارِيَةُ رَحِمَهُ اللهُ قَائِدُ ذَلِكَ الجَيْشِ،| وَبَيْنَهُمَا صَحَارٍ وَجِبَالٌ!", ["k", "d"]),
          ("ثُمَّ وَصَلَ رَسُولُ الجَيْشِ| بِخَبَرٍ عَجِيبٍ!", ["l"]),
          ("قَالَ: كُنَّا نَنْهَزِمُ،| فَسَمِعْنَا مُنَادِيًا يُنَادِي:", ["g", "b"]),
          (SHOUT, ["a"]),
          ("فَأَسْنَدْنَا ظُهُورَنَا إِلَى الجَبَلِ،| فَهَزَمَهُمُ اللهُ!", ["m", "n", "o"]),
          ("سَأَلُوا عُمَرَ رَضِيَ اللهُ عَنْهُ| عَنْ ذَلِكَ النِّدَاءِ،| فَقَالَ:| شَيْءٌ أُلْقِيَ عَلَى لِسَانِي!", ["p"]),
          ("نَادَى فِي المَدِينَةِ،| وَاللهُ بَلَّغَ نِدَاءَهُ| إِلَى الجَبَلِ!", ["j", "q"])],
  images=dict(
   a=(f"Jaw-dropping scale, very low angle from the bottom of a narrow valley: {SARIYA}, small in the foreground, his army of {MEN} frozen around him, and above them one single colossal dark mountain fills the whole upper frame, its summit struck by a blazing shaft of sunlight through torn storm clouds, dust hanging in the air.", "grok"),
   b=(f"Tense close view from directly behind: head and shoulders of {SARIYA}, one gloved hand raised to signal everyone to stop, thousands of warriors blurred around him standing suddenly still in golden dust, the mountain looming ahead.", "grok"),
   c=("Dawn over a green oasis with low mudbrick houses and thousands of palms seen from high above, one narrow beam of sunlight falling on a simple low mosque built of palm trunks and mudbrick, endless empty desert beyond, no person.", "grok"),
   d=("Vertigo-inducing aerial view: endless layers of desert dunes, then dark mountain ranges one behind the other fading to the horizon under a huge sunset sky, a tiny lonely caravan track crossing it, utterly empty, no person.", "grok"),
   e=(f"Epic high aerial view: a small tight circle of {MEN} in the middle of a wide valley, and {FOE}, a dark sea of thousands closing around them like a ring from every side, dust columns, low sun.", "grok"),
   f=(f"Thunderous low angle: a wall of {FOE}, charging straight at the camera out of a dust storm, hooves throwing earth, low red sun behind them, no blood.", "grok"),
   g=(f"Desperate moment from directly behind a line of {MEN}, shoulder to shoulder, bracing behind their shields and pushed backward by a wall of dust and dark shapes, arrows stuck in the shields, no wound and no blood.", "grok"),
   h=(f"Inside a simple mosque of palm trunks and mudbrick: {SEATED}, facing a front wall completely lost in strong white sunlight and floating dust, no pulpit figure visible, nobody visible inside the light.", "grok"),
   i=("Extreme close view of a man's strong hand gripping a plain wooden staff very tightly, patched coarse wool sleeve, dust in a hard ray of light, face out of frame.", "grok"),
   j=("Exhilarating view skimming low over desert dunes at sunrise, a long ripple of sand racing away across the dunes toward far dark mountains as if a great voice had just passed, sand lifted into the light, no person.", "grok"),
   k=(f"Inside the same palm-trunk mosque: {SEATED}, some leaning toward each other in astonishment, only turbans and backs visible, bright light from the open side.", "grok"),
   l=("A lone rider in a dusty wide cloak and wound turban seen from directly behind, galloping a brown horse toward an oasis of palms and low mudbrick houses, long trail of golden dust behind the hooves.", "grok"),
   m=(f"Dynamic view from directly behind: {SARIYA}, galloping up the stony slope toward the foot of the colossal dark mountain, hundreds of {MEN} running with him, dust and sunbeams, nothing but bare stony ground in the foreground and bare rock all around: no village, no houses, no palm trees anywhere.", "grok"),
   n=(f"The camera stands at the very foot of the colossal dark mountain, inside its giant rock wall, and looks OUT over the plain: two towering dark cliff faces rise in the near foreground on the left and right edges to the top of the frame, and between them a solid line of {MEN}, standing shoulder to shoulder with the mountain at their backs, shields held in front. Far away on the open flat plain stands {FOE}, small and stopped, under a wide empty bright sky with a flat horizon: no mountain, no hill behind the enemy, no village, no palm trees. It must read at a glance that the mountain protects the men from behind.", "grok"),
   o=("The great dark army scattering and riding away from the camera into a huge cloud of golden dust at sunset, abandoned plain shields and one iron helmet lying on the ground in front, no body and no blood.", "grok"),
   p=("A very simple mudbrick room at night: a plain wooden staff leaning against the wall beside a folded patched wool cloak, one small clay oil lamp, a dish of bread and oil on a mat, a soft ray of moonlight, no person.", "grok"),
   q=(f"Majestic final view: {SARIYA}, standing his horse on a high rocky ledge of the colossal mountain, looking toward an endless desert horizon at sunrise, his army small in the valley far below.", "grok")),
  desc="كان جيش المسلمين يقاتل في بلاد فارس وقد أحاط به العدو، فسمع نداءً باسم قائده: يا سارية، الجبل! وصاحب النداء عمر بن الخطاب رضي الله عنه، يخطب في المدينة. فكيف وصل صوته؟\nكرامة أكرم الله بها عمر رضي الله عنه، والله هو الذي بلّغ النداء.",
  sources=["البداية والنهاية لابن كثير رحمه الله، ج 10 ص 173–176 (سنة 23هـ)، من طريق نافع عن ابن عمر رضي الله عنهما، وقال: هذا إسناد جيد حسن. وفيها النداء، ورسول الجيش، وإسناد الظهور إلى الجبل.",
           "الإصابة لابن حجر رحمه الله، ج 3 ص 5، ترجمة سارية بن زنيم، وقال: إسناد حسن. والسلسلة الصحيحة للألباني رحمه الله، رقم 1110.",
           "قوله «شيء ألقي على لساني» و«كدنا نهلك» وذكر فارس من روايتي الواقدي وسيف بن عمر في الموضع نفسه، وهما أضعف من الرواية الأولى، وقال ابن كثير رحمه الله: هذه طرق يشد بعضها بعضاً.",
           "الصور تخيّل للأجواء، والصوت أداء لنص النداء المنقول."],
  tags=["يا سارية الجبل", "عمر بن الخطاب رضي الله عنه", "قصص تاريخية", "قصص عجيبة"]),
 dict(id="d02", event="سراقة والفرس التي غاصت", structure=["مشهد مستحيل", "جائزة", "مطاردة", "سقوط", "عناد", "غوص", "دخان", "أمان", "انقلاب", "كشف الاسم"], period=HIJRA,
  title="غاصت فرسه في أرض صلبة وهو يطارد! فماذا فعل بعدها؟",
  blocks=[("غَاصَتْ قَوَائِمُ فَرَسِهِ| فِي أَرْضٍ صُلْبَةٍ!", ["a"]),
          ("كَانَ فَارِسًا يَجْرِي| وَرَاءَ جَائِزَةٍ ضَخْمَةٍ:| مِئَةِ نَاقَةٍ!", ["b", "c"]),
          (f"جَعَلَتْهَا قُرَيْشٌ| لِمَنْ يُدْرِكُ النَّبِيَّ {NABI}| فِي طَرِيقِ الهِجْرَةِ.", ["d", "e"]),
          ("أَخَذَ رُمْحَهُ،| وَخَرَجَ خُفْيَةً| مِنْ خَلْفِ بَيْتِهِ!", ["f"]),
          ("فَلَمَّا اقْتَرَبَ| عَثَرَتْ فَرَسُهُ،| فَسَقَطَ!", ["c", "g"]),
          ("لَكِنَّهُ رَكِبَ| وَعَادَ يُطَارِدُ!", ["h"]),
          (f"وَسَمِعَ قِرَاءَةَ النَّبِيِّ {NABI}،| وَهُوَ مَاضٍ| لَا يَلْتَفِتُ!", ["e"]),
          ("وَفَجْأَةً| غَاصَتْ يَدَا الفَرَسِ| إِلَى الرُّكْبَتَيْنِ!", ["i", "a"]),
          ("وَلَمَّا أَخْرَجَتْهُمَا| ارْتَفَعَ مِنْ مَكَانِهِمَا غُبَارٌ| كَالدُّخَانِ فِي السَّمَاءِ!", ["j"]),
          ("فَأَدْرَكَ الحَقِيقَةَ!| وَجَاءَ يَطْلُبُ| كِتَابَ أَمَانٍ لِنَفْسِهِ!", ["k"]),
          ("ثُمَّ رَجَعَ يَصْرِفُ عَنْهُ| كُلَّ مَنْ يَتْبَعُهُ!", ["l"]),
          ("كَانَ أَوَّلَ النَّهَارِ يُطَارِدُهُ،| وَفِي آخِرِهِ| صَارَ يَحْرُسُهُ!", ["h", "m"]),
          ("إِنَّهُ سُرَاقَةُ بْنُ مَالِكٍ رَضِيَ اللهُ عَنْهُ.| فَاتَتْهُ مِئَةُ نَاقَةٍ،| وَرَبِحَ الإِسْلَامَ!", ["n", "b"])],
  images=dict(
   a=("Empty stage before a miracle, camera twenty centimetres above the ground: a vast perfectly flat desert floor of hard dry cracked earth, large clear plates in the near foreground, running to a low far horizon placed at the middle of the frame, dark mountains far away, huge golden sky with a low burning sun on the right, long light across the cracks. The ground is completely empty: no animal, no person, no hole, no mound, no plant.", "sink"),
   b=("Overwhelming view: one hundred magnificent camels filling a golden valley from side to side, dust and low sun between them, one path open through their middle, no person.", "grok"),
   c=(f"Breathtaking speed shot from directly behind and very low: {SURAQA}, galloping his bay mare across an open desert plain, sand exploding from the hooves toward the camera, long spear held low, mountains ahead.", "grok"),
   d=("Night outside a town of plain mudbrick and stone houses in a rocky valley: many horsemen with burning torches and wide cloaks, all seen from directly behind, spreading out in every direction into the dark mountains.", "grok"),
   e=("An endless empty desert road along the sea coast between dark mountains and glittering water, two fresh lines of camel footprints leading into a brilliant white-gold haze of light on the horizon, absolutely no person and no animal, no shape inside the light.", "grok"),
   f=(f"Suspense at dusk: {SURAQA}, on foot, slipping out behind a black goat-hair tent, holding a long spear low so that its tip almost touches the sand, a saddled bay mare waiting behind a small hill.", "grok"),
   g=("Just after a fall, extreme low close view at sand level: one strong man's hand and the wide rust-red sleeve of his cloak pressed flat into the sand in the near foreground, fingers spread, dust still drifting around it, the rest of the man is outside the frame, no head and no face; a few steps behind, softly out of focus, his bay mare stands unhurt with loose reins against a golden sky.", "grok"),
   h=(f"Close dynamic view from directly behind the shoulder of {SURAQA}, bent forward over the flying mane of his bay mare at full gallop, wind tearing at his cloak, empty shining horizon ahead.", "grok"),
   i=(f"Seen from directly behind and a little above: {SURAQA}, riding his bay mare at the instant the hard ground gives way under her front half. Near the camera her rump, tail and two straight hind legs stand high and complete; beyond them her front half has dropped low, so her neck and mane are far below the level of her rump, and her front legs are completely hidden from view by her own body and by a ring of broken tilted plates of dry earth. Around her front a great burst of dust and flying crust shoots up, deep cracks race across the flat ground toward the camera. The rider leans far back in the saddle with his head straight ahead. The mare is calm and unhurt.", "grok"),
   j=(f"Awe: a gigantic straight column of pale dust like smoke rising from two holes in the hard desert floor high into a clear blue sky, {SURAQA}, standing tiny in front of it beside his bay mare, looking up.", "grok"),
   k=("Close view of a dusty man's open palm receiving a small blank rolled piece of brown leather tied with a thin cord, no writing on it, strong sunlight, empty desert behind, faces out of frame.", "grok"),
   l=(f"Heroic: {SURAQA}, on his bay mare in the middle of a narrow mountain pass, one arm stretched out to the side to block the way, a group of distant riders in wide cloaks turning their horses around and leaving, their faces hidden by dust and distance.", "grok"),
   m=(f"Sunset silhouette: {SURAQA}, sitting still on his bay mare on a rocky hill like a guard, spear upright, below him only wild untouched rocky hills, a bare sandy shore and the shining sea: no road, no track, no path and no building anywhere.", "grok"),
   n=(f"{SURAQA}, walking on foot toward a green oasis of palms with low mudbrick houses at sunrise, leading his bay mare by the reins, spear left behind stuck in the sand, golden light.", "grok")),
  desc="خرج وراء جائزة قريش، مئة ناقة، يطارد النبي ﷺ في طريق الهجرة. وفي أرض صلبة غاصت قوائم فرسه إلى الركبتين! فكيف صار المطارد حارساً في آخر النهار نفسه؟\nقصة سراقة بن مالك رضي الله عنه قبل إسلامه، وردت بإسناد صحيح.",
  sources=["صحيح الإمام البخاري رحمه الله، رقم 3906، عن سراقة بن مالك رضي الله عنه نفسه. الدرجة: صحيح. وفيه خروجه برمحه من ظهر البيت، وعثور فرسه، وغوص يديها إلى الركبتين، والغبار مثل الدخان، وكتاب الأمان. والجائزة فيه دية كل واحد، والدية مئة من الإبل.",
           "صحيح الإمام البخاري رحمه الله، رقم 3911، عن أنس رضي الله عنه: كان أول النهار جاهداً على نبي الله ﷺ، وكان آخر النهار مسلحة له، أي حارساً. الدرجة: صحيح.",
           "وكان مع النبي ﷺ أبو بكر رضي الله عنه. ولا تصوّر المشاهد النبي ﷺ ولا أبا بكر رضي الله عنه بحال."],
  tags=["سراقة بن مالك رضي الله عنه", "الهجرة النبوية", "قصص عجيبة", "السيرة النبوية"]),
]

q.HERE, q.SLUG, q.REELS = HERE, "ajaib4", REELS
q.FB_TITLE = "ريلز عجائب من تاريخ المسلمين: الدفعة الرابعة (2)"
q.FB_NAMES = ["ya-sariya-aljabal", "suraqa-wal-faras"]
q.PERIOD = {r["id"]: r["period"] for r in REELS}
q.CREATED = "2026-12-24T19:00Z"
_N = sum(len(r["images"]) for r in REELS)
q.CODEX_RULES = "\n".join([
    f"أمر واحد كامل لريلين عموديين: {_N} صورة، ولا بطاقات ولا مصغّرات فيه، فالكتابة تُركَّب في المصنع.",
    "المستوى المطلوب أعلى من كل ما سبق: لقطة من فيلم ملحمي ضخم الميزانية. مقياس هائل يظهر بمقارنة الإنسان الصغير بالجبل العملاق أو الجيش، وضوء واحد قوي الاتجاه، وعمق بطبقات (قريب ومتوسط وبعيد)، وغبار في الضوء، وتباين واضح على شاشة هاتف صغيرة.",
    "كل صورة عمودية 9:16 تملأ الإطار بلا حواف. ولّدها بالمقاس الأصلي للأداة 941×1672 (أو أقرب مقاس 9:16 تتيحه) واحفظها بلا تكبير في مسار deliver، ولا تكتب في images/: المصنع يكبّرها ×2.",
    "الصورتان d01a وd02a هما أول ما يراه المشاهد في الثانية الأولى، وهما أهم صورتين. ولّد لكل منهما أربع نسخ على الأقل واحفظ الأقوى. d01a: جبل واحد هائل يملأ أعلى الإطار والقائد صغير أمامه. d02a: أرض يابسة متشققة خالية.",
    "⛔ لا يظهر في أي صورة من d02 النبي ﷺ ولا أبو بكر رضي الله عنه ولا من يُظن أنه أحدهما: لا شخص ولا ظل ولا راكب بعيد في d02e، بل طريق خالٍ وآثار إبل وضوء.",
    "الفارس في d02 واحد في كل صوره: عباءة حمراء صدئة وعمامة بنية داكنة، وفرس كميت (بنية وعرفها أسود) سليمة هادئة بلا ألم ولا جرح، بأربع قوائم صحيحة التشريح.",
    "d02a أرض خالية تماماً، وd02a_horse فرس من الأمام من الصدر إلى الحوافر على خلفية خضراء صافية (0,255,0): المصنع يركّب الثانية على الأولى ويغوص بالقائمتين برمجياً، فلا تحاول رسم الغوص فيهما. القائمتان كاملتان بركبتيهما وحوافرهما، ولا أرض ولا ظل تحتهما. وd02i من خلف الفارس تماماً: القائمتان الأماميتان محجوبتان بجسم الفرس والغبار فلا يلزم إظهارهما.",
    "الجبل واحد في d01a وd01b وd01m وd01n وd01q: كتلة صخرية داكنة منفردة بقمة حادة مائلة إلى اليمين. والقائد واحد: عباءة خضراء داكنة وعمامة بيضاء وحصان أسود.",
    "لا وجه لأي مسلم: من الظهر تماماً والرأس مستقيم إلى الأمام فلا يظهر خد ولا لحية من الجانب، أو اليد وحدها والوجه خارج الإطار. وجنود الفرس وجوههم مغطاة بزرد الخوذة. ولا امرأة ولا ما يوهمها. الرجل يُعرف من ظهره بعمامة ملفوفة تظهر الأذنين والعنق، لا بقماش منسدل.",
    "في d01h وd01k لا يظهر أي شخص في صدر المسجد ولا على منبر ولا ظله: ضوء قوي يملأ الصدر. وصورة اليد d01i يد وعصا وكمّ مرقوع فقط.",
    "لا كتابة ولا أرقام ولا شعارات ولا رايات ولا نقوش على التروس. ولا صلبان ولا ما يشبهها: لا مقبض سيف متصالب ظاهراً على ظهر أحد، ولا رماح متقاطعة.",
    "لا دم ولا جرح ولا جثة ولا جواد ساقط، ولا موجات ضوئية مرسومة ولا هالة ولا هيئة في السماء. أثر الصوت في d01j تموّج رمل طبيعي بالريح.",
    "الثلث الأسفل هادئ قليل التفاصيل لأن الكتابة تُركَّب فوقه، والثياب واسعة لا تصف الجسد، ولا أدوات حديثة.",
    "افحص كل صورة بعينك على accept قبل تسليمها، وأعد المخالف حتى ثلاث محاولات، ثم غيّر الزاوية.",
])

ACCENT = {w: 1 for w in """
سارية الجبل نداء بعيد هاتف مكبر فارس يطبق يهلكون عمر المنبر وفجأة صحار وجبال عجيب ننهزم مناديا ظهورنا فهزمهم الله ألقي لساني بلغ
غاصت صلبة ضخمة مئة ناقة قريش الهجرة رمحه خفية فسقط يطارد يلتفت الركبتين كالدخان الحقيقة أمان يصرف يطارده يحرسه سراقة الإسلام
""".split()}

SHOUT_DIRECTOR = (
    "# AUDIO PROFILE: a mature Arab leader with a deep, commanding, powerful chest voice.\n"
    "## THE SCENE: from a high place he suddenly calls out, with all his strength, to a commander far away across a valley, to save his army.\n"
    "### DIRECTOR'S NOTES\nStyle: one single urgent open-air call, loud and majestic, strong and clear, never screaming, never chanted, never sung.\n"
    "Pace: 'ya Saariya' long and carrying, a very short breath, then 'al-jabal' strong and decisive.\n"
    "Language: clear classical Arabic (fusha), exactly as voweled.\nSay the line ONCE only. Read ONLY the transcript below. Do not read these notes aloud.")
SHOUT_VOICES = ["Orus", "Algenib", "Alnilam", "Fenrir"]


HORSE_LAYER = (
    "Cut-out element for film compositing: the front of a healthy bay mare seen exactly from the front at the height of her knees, from the lower neck and broad chest down: "
    "two complete straight front legs, a little apart, with clear knees, cannon bones, fetlocks and dark hooves standing level side by side, black lower legs, natural correct anatomy, crisp hair detail. "
    "The chest fills the upper half of the frame and touches the top edge; both whole legs are inside the frame and the hooves stand at ninety percent of its height; hind legs, belly, tack and head are not visible. "
    "Warm low sunlight from the right side. The whole background is one perfectly flat uniform pure chroma green, RGB 0 255 0: no ground, no shadow, no dust, no gradient, no green light on the horse. "
    "Vertical 9:16, photoreal, sharp from edge to edge. No person, no text, no blood, no wound.")


def horse_layer():
    """يضيف طبقة الفرس الخضراء إلى أمر الصور: ليست صورة في الريل، بل عنصر يركّبه sink.py على أرض d02a."""
    path = HERE / "codex_job.json"
    job = json.loads(path.read_text(encoding="utf-8"))
    item = json.loads(json.dumps(next(i for i in job["items"] if "d02a" in i["file"]), ensure_ascii=False).replace("d02a", "d02a_horse"))
    item["prompt"] = HORSE_LAYER
    item["accept"]["must_show"] = "two complete front legs with knees and hooves on a flat pure green background"
    job["items"].append(item)
    path.write_text(json.dumps(job, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def finish():
    """الكلمات الملوّنة، وضربة التقريب، وصوت النداء المستقل، ومحاولتان لكل جملة (وأربع للنداء) في ملف الصوت."""
    strip = lambda t: re.sub(r"[^\u0621-\u063a\u0641-\u064a ]", "", t)  # noqa: E731
    path = HERE / "blocks.json"
    blocks = json.loads(path.read_text(encoding="utf-8"))
    for b in blocks:
        b["accent"] = [w for c in b["caption"] for w in c.split() if strip(w) in ACCENT]
        if b["id"] in SHOUTS:
            b["voice"] = SHOUT_VOICES[0]
    path.write_text(json.dumps(blocks, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    path = HERE / "reels.json"
    reels = [dict(r, punch=True) for r in json.loads(path.read_text(encoding="utf-8"))]
    path.write_text(json.dumps(reels, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    path = q.ROOT / "ops" / "voice" / "ajaib4.json"
    base = [v for vs in json.loads(path.read_text(encoding="utf-8"))["variants"].values() for v in vs]
    out = {}
    for n, k in enumerate("abcd"):
        out["t" + k] = [dict(v, id=v["id"] + k, **(dict(voice=SHOUT_VOICES[n], director=SHOUT_DIRECTOR) if v["id"] in SHOUTS else {}))
                        for v in base if v["id"] == SHOUTS[0] or (n < 2 and v["id"] not in SHOUTS)]
    path.write_text(json.dumps(dict(slug="ajaib4", variants=out), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    q.main()
    finish()
    horse_layer()
