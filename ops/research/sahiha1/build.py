# -*- coding: utf-8 -*-
"""سلسلة «عجائب صحيحة»، الدفعة الأولى: ستة ريلز قصيرة لقناة الحكايات وصفحة فيسبوك (طلب المالك 2026-12-25).

كل قصة مشهد لا يُصدَّق ثبت في الحديث الصحيح. الاختيار من قياس ما انتشر عند غيرنا (README.md). القالب ops/research/qisar/build.py.
    python3 ops/research/sahiha1/build.py
"""
import importlib.util
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("qisar_build", HERE.parent / "qisar" / "build.py")
q = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(q)
NABI = q.NABI

BEHIND = "seen from directly behind with his head straight, in a wide loose robe and a tightly wound turban that leaves his ears and neck visible"
MEN = "men in wide loose robes and tightly wound turbans that leave ears and neck visible, all seen from directly behind"
SEATED = "rows of men in wide plain robes and wound turbans sitting on the ground, all seen from directly behind"
FOE = ("a proud heavy-set pagan Meccan chief of about fifty with a thick black beard, a hard cruel face, a rich dark crimson wide cloak and a black wound turban, "
       "his face clearly visible")
BEDOUIN = f"a tall desert traveller in a wide camel-brown cloak and an off-white tightly wound turban, {BEHIND.split(',')[0]}"
READER = f"a broad-shouldered man in a wide dark blue wool robe and a white tightly wound turban, {BEHIND.split(',')[0]}"
MASJID = "a simple early mosque with a low roof of palm fronds resting on rough palm-trunk pillars, sand floor, open side courtyard"
MECCA = "Period details: Mecca around the year 615, a narrow rocky valley of low plain stone and mudbrick houses under bare dark mountains, no domes, no minarets, no Kaaba in view, no banners, no modern objects. "
MADINA = "Period details: Medina around the year 625, palm groves, low mudbrick houses, clay oil lamps, no domes, no minarets, no banners, no modern objects. "
WADI = "Period details: wild Arabian valley around the year 625, sand, gravel and acacia trees, no buildings, no modern objects. "
ANCIENT = "Period details: a very ancient green hill country, rough stone walls and goat-hair tents, no domes, no minarets, no modern objects. "

REELS = [
 dict(id="s01", event="انشقاق القمر", structure=["مشهد مستحيل", "شهود", "تحدٍّ", "الآية", "إنكار", "اختبار", "جواب القوافل", "خطاب للمشاهد"], period=MECCA,
  title="انشقّ القمر نصفين والجبل بينهما! فماذا قال من رآه؟",
  blocks=[("اِنْشَقَّ القَمَرُ نِصْفَيْنِ!| وَبَيْنَهُمَا جَبَلٌ!", ["a"]),
          ("لَمْ يَكُنْ حُلْمًا!| رَآهُ أَهْلُ مَكَّةَ| بِأَعْيُنِهِمْ!", ["b"]),
          (f"طَلَبَتْ قُرَيْشٌ| مِنَ النَّبِيِّ {NABI}| آيَةً يَرَوْنَهَا.", ["c"]),
          ("فَإِذَا القَمَرُ شِقَّتَانِ!| وَاحِدَةٌ عَلَى هَذَا الجَبَلِ،| وَالأُخْرَى عَلَى ذَاكَ!", ["d"]),
          (f"فَقَالَ النَّبِيُّ {NABI}:| اِشْهَدُوا!", ["e"]),
          ("فَهَلْ آمَنُوا؟| قَالُوا: سِحْرٌ!", ["f"]),
          ("ثُمَّ قَالُوا:| اِسْأَلُوا المُسَافِرِينَ!| فَلَنْ يَسْحَرَ النَّاسَ كُلَّهُمْ!", ["g"]),
          ("وَجَاءَتِ القَوَافِلُ| مِنْ كُلِّ جِهَةٍ!", ["h"]),
          ("فَمَا سَأَلُوا أَحَدًا| إِلَّا قَالَ:| نَعَمْ، رَأَيْنَاهُ!", ["i"]),
          ("هُمْ رَأَوْهُ بِأَعْيُنِهِمْ| وَكَذَّبُوا!", ["a"]),
          ("وَأَنْتَ آمَنْتَ بِهِ| وَلَمْ تَرَهُ!", ["j"])],
  images=dict(
   a=("The impossible instant, colossal scale: the full moon torn into two enormous glowing halves hanging far apart in a deep blue night sky, rough broken inner edges, silver dust drifting between them, and one single dark steep mountain peak rising exactly between the two halves, its ridges rim-lit in silver; at the very bottom a few tiny men on a rock seen from directly behind give the scale.", "grok"),
   b=(f"A whole crowd of {MEN}, standing frozen on flat rooftops and in a narrow stone street at night, every head tilted back toward an overwhelming silver light pouring from the top of the frame, two sets of long moon shadows on the walls.", "grok"),
   c=(f"Night confrontation: a tight half circle of {MEN}, holding burning torches in a rocky open place, one of them pointing his arm high toward the round whole full moon above dark mountains.", "grok"),
   d=("Breathtaking wide view over a sleeping valley town of low stone houses: one glowing half of the split moon hangs above the mountain on the left, the other glowing half hangs above the mountain on the right, a river of empty starry sky between them, the town lit silver from both sides, no person.", "grok"),
   e=("Close view at ground level: a wide stone basin of still dark water in a courtyard at night, its surface reflecting the moon split into two separate bright halves, one drop has just fallen and rings spread, silver light on wet stone, no person.", "grok"),
   f=(f"A group of {MEN}, turning their backs on the silver light and walking away down a dark stone alley, one arm thrown up in a dismissive gesture, their long doubled shadows stretching ahead of them.", "grok"),
   g=(f"Pale dawn on a high rock above the desert road: three {MEN}, standing and waiting, looking out over an endless empty plain where a thin line of dust has just appeared on the horizon.", "grok"),
   h=("Grand view at sunrise from above: long camel caravans coming out of the desert from several different directions and meeting toward one rocky valley, golden dust behind each of them, tiny riders wrapped in cloaks.", "grok"),
   i=(f"Close dramatic view at sunrise from directly behind a dusty traveller standing beside his kneeling loaded camel, his arm stretched up pointing to the sky, while {MEN}, crowd around him.", "grok"),
   j=("Modern present-day night: a man in a plain loose long-sleeved shirt seen from directly behind, standing alone on a quiet flat rooftop, looking up at one huge perfect whole full moon, city lights soft and far below, no signs.", "grok")),
  desc=f"طلب أهل مكة من النبي ﷺ آية، فأراهم القمر شقتين والجبل بينهما. قالوا: سحر! ثم سألوا القوافل القادمة من كل جهة، فماذا كان الجواب؟\nمن سلسلة «عجائب صحيحة»: قصص لا تكاد تُصدَّق، ثبتت في الحديث الصحيح.",
  sources=["صحيح الإمام البخاري رحمه الله، رقم 3868، عن أنس رضي الله عنه: أراهم القمر شقتين حتى رأوا حراء بينهما. ورقم 3636، عن ابن مسعود رضي الله عنه، وفيه: «اشهدوا». الدرجة: صحيح.",
           "جامع الترمذي رحمه الله، رقم 3289، عن جبير بن مطعم رضي الله عنه: على هذا الجبل وعلى هذا الجبل، وقول بعضهم إنه لا يستطيع أن يسحر الناس كلهم. الدرجة: صحيح.",
           "سؤال المسافرين: مسند الطيالسي رحمه الله، رقم 293، والبيهقي رحمه الله في الدلائل 2/266، عن ابن مسعود رضي الله عنه. الدرجة: صحيح.",
           "الصور تخيّل للأجواء، ولا تصوّر النبي ﷺ بحال."],
  tags=["انشقاق القمر", "معجزات نبوية", "عجائب صحيحة", "السيرة النبوية"]),

 dict(id="s02", event="خندق النار أمام أبي جهل", structure=["رعب بلا سبب ظاهر", "لغز", "قسم", "اقتراب", "انقلاب", "سؤال", "كشف", "حفظ"], period=MECCA,
  title="تقدّم ليؤذي النبي ﷺ فرجع مذعوراً! ماذا رأى أمامه؟",
  blocks=[("رَجَعَ إِلَى الخَلْفِ مَذْعُورًا،| يَدْفَعُ بِيَدَيْهِ| شَيْئًا أَمَامَهُ!", ["a"]),
          ("وَقَبْلَهَا بِلَحَظَاتٍ| كَانَ يُهَدِّدُ| وَيَتَوَعَّدُ!", ["b"]),
          (f"إِنَّهُ أَبُو جَهْلٍ!| أَقْسَمَ أَنْ يُؤْذِيَ النَّبِيَّ {NABI}| إِذَا رَآهُ سَاجِدًا!", ["c"]),
          ("فَرَآهُ يُصَلِّي،| فَتَقَدَّمَ إِلَيْهِ!", ["d"]),
          ("خُطْوَةٌ!| ثُمَّ خُطْوَةٌ!", ["e"]),
          ("وَفَجْأَةً| اِنْقَلَبَ| يَرْجِعُ إِلَى الوَرَاءِ!", ["a"]),
          ("فَقَالُوا لَهُ:| مَا لَكَ؟", ["f"]),
          ("قَالَ:| بَيْنِي وَبَيْنَهُ| خَنْدَقٌ مِنْ نَارٍ!", ["g"]),
          ("وَهَوْلٌ!| وَأَجْنِحَةٌ!", ["h"]),
          (f"فَقَالَ النَّبِيُّ {NABI}:| لَوْ دَنَا مِنِّي| لَاخْتَطَفَتْهُ المَلَائِكَةُ!", ["i"]),
          ("مَنْ حَفِظَهُ اللهُ،| فَمَنْ يَقْدِرُ عَلَيْهِ؟", ["j"])],
  images=dict(
   a=(f"Shock in the first instant: {FOE}, stumbling backward toward the camera's left, eyes wide open in terror, mouth open, both open palms thrust out in front of him as if to push something away, violent orange firelight from outside the frame on the right burning on his face and hands, sparks flying past, dark stone houses behind.", "grok"),
   b=(f"{FOE}, standing over a half circle of seated {MEN}, in a rocky courtyard in hard daylight, one finger raised in a threat, arrogant and furious.", "grok"),
   c=(f"Extreme close view of {FOE}, jaw clenched, eyes narrowed with hatred, hard side light, dark background.", "grok"),
   d=(f"Seen from directly behind: the same chief in the dark crimson cloak and black turban striding away from the camera across an open stony place toward a wide white-gold haze of light, {MEN}, watching from both sides, absolutely nobody and no shape inside the light.", "grok"),
   e=("Extreme low view at ground level: one heavy leather sandal and the hem of a dark crimson cloak stamping down on stony ground, dust jumping, tension, the rest of the man outside the frame.", "grok"),
   f=(f"Seen from directly behind, {MEN}, crowd around and lean toward the same chief in the crimson cloak, who sits collapsed on the ground facing the camera with a pale sweating frightened face, one hand on his chest.", "grok"),
   g=("Overwhelming scale: the stony ground split open into a gigantic trench of roaring fire that crosses the whole frame from edge to edge, walls of flame taller than houses, glowing broken rock at its rim, and on the near side one tiny man in a crimson cloak seen from behind staggering back; beyond the flames only white-gold light, nobody there.", "grok"),
   h=("Terrifying sky above the burning trench: a giant whirlwind of black smoke, burning embers and golden light spinning upward and bending everything toward it, cloaks and dust torn into the air, no creature, no figure, no wings, no face in the smoke.", "grok"),
   i=("The fire is gone: the same open stony place perfectly calm and unharmed, one broad still column of pure white-gold sunlight resting on clean ground, a little dust floating, high dark mountains around, absolutely no person and no shape in the light.", "grok"),
   j=("Majestic calm: dawn light breaking over the bare mountains around a small valley town of low stone houses, long rays through thin mist, one white pigeon crossing the light, no person.", "grok")),
  desc="أقسم أبو جهل أن يؤذي النبي ﷺ إذا رآه ساجداً، وتقدّم إليه أمام الناس. ثم رجع فجأة يتقي بيديه شيئاً أمامه! فماذا رأى؟\nمن سلسلة «عجائب صحيحة»: قصص لا تكاد تُصدَّق، ثبتت في الحديث الصحيح.",
  sources=["صحيح الإمام مسلم رحمه الله، رقم 2797، عن أبي هريرة رضي الله عنه، وفيه قسمه ورجوعه على عقبيه وهو يتقي بيديه، وقوله: «إن بيني وبينه لخندقاً من نار وهولاً وأجنحة»، وقول النبي ﷺ: «لو دنا مني لاختطفته الملائكة». الدرجة: صحيح.",
           "الصور تخيّل للأجواء، ولا تصوّر النبي ﷺ ولا الملائكة بحال."],
  tags=["أبو جهل", "معجزات نبوية", "عجائب صحيحة", "السيرة النبوية"]),

 dict(id="s03", event="حنين الجذع", structure=["صوت مستحيل", "ارتجاج", "السبب الأول", "المنبر", "الصياح", "ضمّة", "جواب", "بكاء الحسن"], period=MADINA,
  title="جذع نخلة صاح فارتجّ المسجد! لماذا بكى؟",
  blocks=[("جِذْعُ نَخْلَةٍ صَاحَ،| فَارْتَجَّ المَسْجِدُ| مِنْ صَوْتِهِ!", ["a"]),
          ("خَشَبَةٌ يَابِسَةٌ| تَبْكِي!| وَالنَّاسُ يَسْمَعُونَ!", ["b"]),
          (f"كَانَ النَّبِيُّ {NABI}| يَخْطُبُ عِنْدَ هَذَا الجِذْعِ| كُلَّ جُمُعَةٍ.", ["c"]),
          ("ثُمَّ صَنَعُوا لَهُ مِنْبَرًا.", ["d"]),
          ("فَلَمَّا صَعِدَ المِنْبَرَ،| وَبَقِيَ الجِذْعُ وَحْدَهُ!", ["e"]),
          ("صَاحَ| حَتَّى كَادَ يَنْشَقُّ!", ["f"]),
          (f"فَنَزَلَ النَّبِيُّ {NABI}| وَضَمَّهُ إِلَيْهِ!", ["g"]),
          ("فَصَارَ يَئِنُّ| كَالصَّبِيِّ الَّذِي يُسَكَّتُ،| حَتَّى سَكَنَ!", ["g"]),
          (f"وَقَالَ النَّبِيُّ {NABI}:| بَكَتْ عَلَى مَا كَانَتْ تَسْمَعُ| مِنَ الذِّكْرِ!", ["h"]),
          ("وَكَانَ الحَسَنُ البَصْرِيُّ رَحِمَهُ اللهُ| إِذَا حَدَّثَ بِهَذَا| بَكَى!", ["i"]),
          (f"وَقَالَ: خَشَبَةٌ تَحِنُّ| إِلَى رَسُولِ اللهِ {NABI}!| فَأَنْتُمْ أَحَقُّ| أَنْ تَشْتَاقُوا إِلَيْهِ!", ["j"])],
  images=dict(
   a=(f"The instant of the cry: inside {MASJID}, one thick lonely dry palm-trunk stump standing upright in a hard beam of sunlight shakes violently, dust and dry fibres bursting off it, sand jumping on the floor, dust raining from the palm-frond roof, {SEATED}, leaning back in shock at the bottom.", "grok"),
   b=("Extreme close view of the rough dry bark of an old palm trunk, deep cracks opening down its middle, golden light glowing on the split fibres, one bead of clear moisture running down like a tear, dust trembling off it.", "grok"),
   c=(f"Peaceful view inside {MASJID}: the lone palm trunk stands at the front beside a pool of brilliant white sunlight, {SEATED}, facing the light, nobody visible inside the light.", "grok"),
   d=("Close view of a carpenter's strong hands planing a thick tamarisk plank, a small plain wooden stair of three steps taking shape behind them, curls of wood flying, warm workshop light, face out of frame.", "grok"),
   e=(f"Powerful loneliness inside {MASJID}: in the near foreground on the left the old palm trunk stands alone in shadow, while far on the right a new plain wooden three-step pulpit stands empty in brilliant white sunlight, nobody in the light.", "grok"),
   f=("Outside at noon: the same low mosque of palm trunks seen from the palm grove, its walls and frond roof shuddering, dust bursting from under the roof, hundreds of birds exploding out of the surrounding palms into the sky.", "grok"),
   g=("Tender close view: the old palm trunk wrapped in soft warm golden light that rests around it, its shaking stopped, the last dust settling slowly in the glow, absolutely no person, no hand and no shape in the light.", "grok"),
   h=(f"Inside {MASJID}: {SEATED}, heads lowered in complete silence before the quiet palm trunk standing in the light, one of them wiping his eyes with his sleeve, only backs visible.", "grok"),
   i=("An old scholar in a wide white robe and a large wound turban seen from directly behind, sitting among a circle of students seen from behind in a plain brick hall by lamplight, his shoulders bent, one hand holding his sleeve to his hidden face.", "grok"),
   j=("Dawn over an oasis of thousands of palms with the small low palm-trunk mosque in the middle, one great beam of golden sunlight falling on it, light mist between the trees, a narrow path leading toward it, no person.", "grok")),
  desc="كان النبي ﷺ يخطب عند جذع نخلة، فلما صُنع له المنبر وصعده صاح الجذع وبكى، وسمعه من في المسجد! فلماذا بكى؟\nمن سلسلة «عجائب صحيحة»: قصص لا تكاد تُصدَّق، ثبتت في الحديث الصحيح.",
  sources=["صحيح الإمام البخاري رحمه الله، رقم 2095 و3584، عن جابر رضي الله عنه: صاحت حتى كادت أن تنشق، فضمها إليه فجعلت تئن أنين الصبي الذي يُسكَّت، وقال: «بكت على ما كانت تسمع من الذكر». ورقم 918، وفيه سماع الناس له. الدرجة: صحيح.",
           "ارتجاج المسجد من صوته: من حديث أنس رضي الله عنه، أخرجه ابن خزيمة رحمه الله في صحيحه، واللالكائي رحمه الله في شرح أصول الاعتقاد 4/879 وقال: إسناد صحيح على شرط مسلم.",
           "كلام الحسن البصري رحمه الله: شرح أصول الاعتقاد للالكائي رحمه الله 4/880، بعد حديث أنس رضي الله عنه.",
           "الصور تخيّل للأجواء، ولا تصوّر النبي ﷺ بحال."],
  tags=["حنين الجذع", "معجزات نبوية", "عجائب صحيحة", "الحسن البصري رحمه الله"]),

 dict(id="s04", event="الشجرة التي جاءت تشهد", structure=["مشهد مستحيل", "غاية", "مسافر", "دعوة", "طلب شاهد", "نداء", "مسير", "شهادة", "رجوع", "انقلاب"], period=WADI,
  title="شجرة تمشي وتشقّ الأرض! من الذي ناداها؟",
  blocks=[("شَجَرَةٌ تَمْشِي،| وَتَشُقُّ الأَرْضَ| شَقًّا!", ["a"]),
          ("جَاءَتْ تَشْهَدُ| أَمَامَ رَجُلٍ| يَطْلُبُ الدَّلِيلَ!", ["b"]),
          ("أَعْرَابِيٌّ مُسَافِرٌ| فِي الصَّحْرَاءِ.", ["c"]),
          (f"لَقِيَهُ النَّبِيُّ {NABI}| فَدَعَاهُ إِلَى الإِسْلَامِ.", ["d"]),
          ("فَقَالَ:| وَمَنْ يَشْهَدُ| عَلَى مَا تَقُولُ؟", ["d"]),
          (f"قَالَ النَّبِيُّ {NABI}:| هَذِهِ الشَّجَرَةُ!| وَكَانَتْ عَلَى طَرَفِ الوَادِي!", ["e"]),
          ("فَدَعَاهَا،| فَأَقْبَلَتْ!| تَشُقُّ الأَرْضَ!", ["f", "a"]),
          ("حَتَّى قَامَتْ| بَيْنَ يَدَيْهِ!", ["b"]),
          ("فَاسْتَشْهَدَهَا ثَلَاثًا،| فَشَهِدَتْ ثَلَاثًا!", ["g"]),
          ("ثُمَّ رَجَعَتْ| إِلَى مَكَانِهَا!", ["h"]),
          ("فَقَالَ الأَعْرَابِيُّ:| أَدْعُو قَوْمِي،| فَإِنْ لَمْ يَتْبَعُونِي| رَجَعْتُ فَكُنْتُ مَعَكَ!", ["i"])],
  images=dict(
   a=("The impossible instant, very low angle: one gigantic wild acacia tree standing fully upright is moving by itself across a flat gravel valley toward the camera, its huge bare roots walking and ploughing through the ground, a deep fresh furrow torn open behind it, stones and earth exploding on both sides, golden dust, crown shaking against a burning sky, no person.", "grok"),
   b=(f"Awe and scale: {BEDOUIN}, standing small with one hand half raised, and right in front of him the gigantic acacia tree towering on its spread bare roots at the end of its long furrow, dust still falling, sunlight bursting through its branches.", "grok"),
   c=(f"Wide lonely view: {BEDOUIN}, riding one camel through an immense empty valley between red cliffs, long shadow, heat shimmer.", "grok"),
   d=(f"{BEDOUIN}, standing beside his kneeling camel, one open hand turned up in a doubtful question, facing a wide white-gold haze of sunlight, absolutely nobody and no shape inside the light.", "grok"),
   e=("One single great acacia tree standing alone on the far edge of an immense empty valley under red cliffs, completely still, a shaft of sunlight falling exactly on it, no person.", "grok"),
   f=("Extreme close view at ground level: enormous twisted acacia roots tearing themselves out of hard earth, soil cracking and lifting in plates, pebbles jumping, dust shooting into sunlight.", "grok"),
   g=("Looking straight up from the ground into the wide crown of the acacia: thousands of small leaves trembling all at once in brilliant sunbeams, golden dust and leaves floating down, sky beyond.", "grok"),
   h=(f"High aerial view of the valley: the great acacia tree already far away, moving back along its own long dark furrow toward the distant cliffs, dust trailing behind it, {BEDOUIN}, tiny in the foreground watching.", "grok"),
   i=(f"{BEDOUIN}, riding his camel fast toward a distant camp of black goat-hair tents at sunset, golden dust streaming behind, cloak flying.", "grok")),
  desc="طلب أعرابي من النبي ﷺ شاهداً على ما يقول، فدعا شجرة على طرف الوادي، فأقبلت تشق الأرض حتى قامت بين يديه! فماذا فعل الأعرابي بعدها؟\nمن سلسلة «عجائب صحيحة»: قصص لا تكاد تُصدَّق، ثبتت في الحديث الصحيح.",
  sources=["سنن الدارمي رحمه الله، وصحيح ابن حبان رحمه الله، عن ابن عمر رضي الله عنهما: «فأقبلت تخد الأرض خداً حتى قامت بين يديه، فاستشهدها ثلاثاً، فشهدت ثلاثاً أنه كما قال، ثم رجعت إلى منبتها». وفيه قول الأعرابي عن قومه. والشجرة فيه سلمة، وهي من شجر البادية. وصححه الألباني رحمه الله. الدرجة: صحيح.",
           "الصور تخيّل للأجواء، ولا تصوّر النبي ﷺ بحال."],
  tags=["معجزات نبوية", "الشجرة التي شهدت", "عجائب صحيحة", "السيرة النبوية"]),

 dict(id="s05", event="سحابة المصابيح", structure=["مشهد في السماء", "ليل وقراءة", "اضطراب", "سكون", "تكرار", "صعود النور", "سؤال", "كشف", "سؤال للمشاهد"], period=MADINA,
  title="رفع رأسه فرأى سحابة فيها مصابيح! ما الذي نزل إليه؟",
  blocks=[("رَفَعَ رَأْسَهُ| فَرَأَى سَحَابَةً| فِيهَا مَصَابِيحُ!", ["a"]),
          ("كَانَ يَقْرَأُ القُرْآنَ لَيْلًا،| وَفَرَسُهُ| مَرْبُوطَةٌ عِنْدَهُ.", ["b"]),
          ("وَفَجْأَةً| اِضْطَرَبَتِ الفَرَسُ!", ["c"]),
          ("سَكَتَ| فَسَكَنَتْ!", ["d"]),
          ("قَرَأَ| فَاضْطَرَبَتْ!", ["c"]),
          ("خَافَ عَلَى ابْنِهِ،| فَقَامَ إِلَيْهِ،| ثُمَّ نَظَرَ إِلَى السَّمَاءِ!", ["e"]),
          ("نُورٌ كَالمَصَابِيحِ| يَرْتَفِعُ| حَتَّى غَابَ!", ["f", "g"]),
          (f"فَلَمَّا أَصْبَحَ| أَخْبَرَ النَّبِيَّ {NABI}.", ["h"]),
          ("فَقَالَ:| تِلْكَ المَلَائِكَةُ| دَنَتْ لِصَوْتِكَ!", ["f"]),
          ("وَلَوْ مَضَيْتَ فِي قِرَاءَتِكَ| لَأَصْبَحَتْ| يَنْظُرُ النَّاسُ إِلَيْهَا!", ["i"]),
          ("إِنَّهُ أُسَيْدُ بْنُ حُضَيْرٍ رَضِيَ اللهُ عَنْهُ!| فَمَتَى آخِرُ مَرَّةٍ| قَرَأْتَ القُرْآنَ فِي بَيْتِكَ؟", ["j"])],
  images=dict(
   a=(f"The impossible instant: {READER}, standing small in an open mudbrick courtyard at night with his head tilted far back, and directly above him, filling the whole upper frame, a vast low glowing cloud like a canopy holding hundreds of bright golden lamp-like lights, their glow pouring down on palms and rooftops.", "grok"),
   b=(f"Quiet night: {READER}, sitting on a mat in an open mudbrick courtyard beside one small clay oil lamp, a fine chestnut horse tied loosely to a palm trunk near him, stars above.", "grok"),
   c=("Sudden energy: a powerful chestnut horse tied to a palm trunk at night tossing its head and prancing, mane flying, hooves kicking up dust in golden light coming from above, healthy and unhurt, no person.", "grok"),
   d=("The same chestnut horse standing perfectly still beside the palm trunk in the quiet night, ears forward, looking up toward a faint golden glow, dust settling, no person.", "grok"),
   e=("Close view at night: a small empty sleeping mat with a rumpled wool blanket on the courtyard floor near the big hooves of the tied horse, a man's hand in a wide dark blue sleeve quickly pulling the blanket away, face out of frame, no child visible.", "grok"),
   f=("Looking straight up into the night: an immense soft glowing cloud like a canopy, hundreds of warm golden lights shining inside it like lamps at many depths, slow silver mist between them, stars around the edges, no figure, no wings, no shape of any being.", "grok"),
   g=("Wide night view over a palm oasis with low mudbrick houses: the glowing cloud of golden lights rising far up into the starry sky and growing small, its last light fading from the palm tops, no person.", "grok"),
   h=(f"First light of dawn: {READER}, walking fast along a palm-lined path toward a simple low mosque of palm trunks glowing in the sunrise.", "grok"),
   i=(f"Bright early morning over the oasis: a crowd of {MEN}, standing in the street and on the roofs, all looking up at a vast low canopy of cloud filled with hundreds of golden lights still shining above the palm trees.", "grok"),
   j=("Modern quiet home at night: a closed plain dark green book without any writing resting on a simple wooden stand beside a small lamp, an empty prayer mat in front of it, window with stars, no person.", "grok")),
  desc="كان يقرأ القرآن ليلاً، وكلما قرأ اضطربت فرسه، وكلما سكت سكنت! ثم رفع رأسه فرأى ما يشبه سحابة فيها مصابيح. فما الذي نزل إليه؟\nمن سلسلة «عجائب صحيحة»: قصص لا تكاد تُصدَّق، ثبتت في الحديث الصحيح.",
  sources=["صحيح الإمام البخاري رحمه الله، رقم 5018، عن أسيد بن حضير رضي الله عنه نفسه: «فإذا مثل الظلة فيها أمثال المصابيح»، وقول النبي ﷺ: «تلك الملائكة دنت لصوتك، ولو قرأت لأصبحت ينظر الناس إليها لا تتوارى منهم». وكان يقرأ سورة البقرة. الدرجة: صحيح.",
           "الصور تخيّل للأجواء، ولا تصوّر النبي ﷺ ولا الملائكة بحال."],
  tags=["أسيد بن حضير رضي الله عنه", "فضل قراءة القرآن", "عجائب صحيحة", "سورة البقرة"]),

 dict(id="s06", event="الأبرص والأقرع والأعمى", structure=["رجوع البصر", "ثلاثة", "سؤال واحد", "غنى", "عودة السائل", "إنكار", "إقرار", "حكم", "سؤال للمشاهد"], period=ANCIENT,
  title="ثلاثة شفاهم الله وأغناهم! فلماذا نجح واحد فقط؟",
  blocks=[("كَانَ أَعْمَى،| وَفِي لَحْظَةٍ| رَأَى كُلَّ شَيْءٍ!", ["a"]),
          ("كَانُوا ثَلَاثَةً:| أَبْرَصَ،| وَأَقْرَعَ،| وَأَعْمَى.", ["b"]),
          ("فَبَعَثَ اللهُ إِلَيْهِمْ مَلَكًا| يَسْأَلُ كُلَّ وَاحِدٍ:| أَيُّ شَيْءٍ أَحَبُّ إِلَيْكَ؟", ["b"]),
          ("فَشَفَاهُمُ اللهُ جَمِيعًا!| وَأُعْطُوا نَاقَةً،| وَبَقَرَةً،| وَشَاةً.", ["c"]),
          ("فَصَارَ لِهَذَا| وَادٍ مِنَ الإِبِلِ!", ["d"]),
          ("وَلِهَذَا وَادٍ مِنَ البَقَرِ!| وَلِهَذَا وَادٍ مِنَ الغَنَمِ!", ["e", "f"]),
          ("ثُمَّ عَادَ إِلَيْهِمُ المَلَكُ| فِي صُورَةِ مِسْكِينٍ| يَسْأَلُهُمْ!", ["g"]),
          ("قَالَ الأَوَّلُ:| مَالِي وَرِثْتُهُ| عَنْ آبَائِي!| وَقَالَ الثَّانِي مِثْلَهُ!", ["h"]),
          ("أَمَّا الأَعْمَى فَقَالَ:| كُنْتُ أَعْمَى| فَرَدَّ اللهُ بَصَرِي،| فَخُذْ مَا شِئْتَ!", ["i"]),
          ("فَقَالَ:| أَمْسِكْ مَالَكَ!| رَضِيَ اللهُ عَنْكَ،| وَسَخِطَ عَلَى صَاحِبَيْكَ!", ["i"]),
          ("ثَلَاثَةٌ نَالُوا النِّعْمَةَ،| وَوَاحِدٌ فَقَطْ شَكَرَ!", ["j"]),
          ("فَمَنْ أَنْتَ مِنْهُمْ؟", ["j"])],
  images=dict(
   a=("Point of view of a man whose sight has just returned: the edges of the frame are still black and blurred, and in the middle the world bursts open in razor-sharp overwhelming colour, a brilliant green valley, a river, flowers and sunlit mountains, his own two open hands reaching into the light at the bottom, wide sleeves, no face.", "grok"),
   b=("Three lonely men in worn wide cloaks and wound turbans seen from directly behind, sitting far apart from each other on the bare ground outside a rough stone village wall at grey dawn, each one alone, one holding a walking staff.", "grok"),
   c=("Three animals standing side by side on a green rise in glorious golden morning light: one magnificent she-camel, one strong brown cow and one white sheep, healthy and calm, mist behind, no person.", "grok"),
   d=("Overwhelming scale: an immense valley completely filled from wall to wall with thousands of camels under a golden sky, dust and light between them, no person.", "grok"),
   e=("Overwhelming scale: an immense green valley completely filled with thousands of brown and white cattle, a shining river through the middle, storm light, no person.", "grok"),
   f=("Overwhelming scale from above: an immense valley completely filled with a white sea of thousands of sheep flowing between the hills at sunrise, no person.", "grok"),
   g=("An empty worn wooden bowl lying on dusty ground in the foreground before the entrance of a magnificent rich striped tent with carpets and brass lamps, a single line of fresh footprints leading up to the bowl, no person.", "grok"),
   h=("Close view of a rich man's hands in wide embroidered silk sleeves slamming shut a heavy wooden chest full of plain unmarked gold coins, cold side light, face out of frame.", "grok"),
   i=("Generous moment: a man in a plain wide cream cloak and white wound turban seen from directly behind on a hilltop, both arms spread wide open toward the immense valley full of his sheep below, warm sunlight pouring over him.", "grok"),
   j=("The same man in the plain cream cloak and white turban seen from directly behind, kneeling alone on green grass at sunset with his open hands raised in thanks, his endless flock of sheep glowing in the valley beyond.", "grok")),
  desc="أبرص وأقرع وأعمى، شفاهم الله جميعاً وأعطى كل واحد وادياً من المال. ثم جاءهم سائل مسكين، فكان الاختبار! فمن الذي نجح؟\nمن سلسلة «عجائب صحيحة»: قصص لا تكاد تُصدَّق، ثبتت في الحديث الصحيح.",
  sources=["صحيح الإمام البخاري رحمه الله، رقم 3464، عن أبي هريرة رضي الله عنه عن النبي ﷺ: خبر ثلاثة من بني إسرائيل، أبرص وأقرع وأعمى، أراد الله أن يبتليهم. وفيه: «لقد ورثت لكابر عن كابر»، و«قد كنت أعمى فرد الله بصري... فخذ ما شئت»، و«أمسك مالك». الدرجة: صحيح.",
           "ذُكر الحوار مختصراً بمعناه. والصور تخيّل للأجواء، ولا تصوّر الملَك بحال."],
  tags=["قصص نبوية", "شكر النعمة", "عجائب صحيحة", "قصص بني إسرائيل"]),
]

q.HERE, q.SLUG, q.REELS = HERE, "sahiha1", REELS
q.TOPIC = "عجائب صحيحة"
q.PLAYLIST = dict(title="عجائب صحيحة", privacy="private",
                  description="قصص لا تكاد تُصدَّق، ثبتت في الحديث الصحيح. كل ريل قصة كاملة وحده، ومصدرها ودرجتها في وصفه.")
q.FB_TITLE = "ريلز عجائب صحيحة: الدفعة الأولى (6)"
q.FB_NAMES = ["inshiqaq-alqamar", "khandaq-alnar", "hanin-aljidh", "alshajara-allati-mashat", "sahabat-almasabih", "alabras-walaqra-walaama"]
q.PERIOD = {r["id"]: r["period"] for r in REELS}
q.MODERN = {"s01j", "s05j"}
q.CREATED = "2026-12-25T08:30Z"
FACE = {"s02a", "s02b", "s02c", "s02f"}      # وجه أبي جهل وحده: خصم كافر يجوز إظهار وجهه (بند 5 من المهارة)
_N = sum(len(r["images"]) for r in REELS)
q.CODEX_RULES = "\n".join([
    f"أمر واحد كامل لستة ريلز عمودية: {_N} صورة، ولا بطاقات ولا مصغّرات فيه، فالكتابة تُركَّب في المصنع.",
    "المستوى المطلوب أعلى من كل ما سبق: لقطة من فيلم ملحمي ضخم الميزانية. مشهد مستحيل يُفهم بنظرة، ومقياس هائل بمقارنة إنسان صغير بشيء عملاق، وضوء واحد قوي الاتجاه، وعمق بطبقات، وتباين واضح على شاشة هاتف صغيرة.",
    "كل صورة عمودية 9:16 تملأ الإطار بلا حواف. ولّدها بالمقاس الأصلي للأداة 941×1672 (أو أقرب مقاس 9:16 تتيحه) واحفظها بلا تكبير في مسار deliver، ولا تكتب في images/: المصنع يكبّرها ×2.",
    "الصور s01a وs02a وs03a وs04a وs05a وs06a هي الثانية الأولى من كل ريل، وهي الأهم. ولّد لكل منها أربع نسخ على الأقل واحفظ الأقوى والأوضح.",
    "⛔ لا يظهر النبي ﷺ ولا ملَك في أي صورة بأي هيئة: لا شخص ولا ظل ولا يد ولا هيئة في الضوء أو الدخان أو السحاب. حيث يُذكر ضوء فهو ضوء خالٍ تماماً، ولا أجنحة.",
    "الوجه الوحيد المسموح هو وجه الزعيم الوثني في s02a وs02b وs02c وs02f، وهو رجل واحد بملامحه نفسها: لحية سوداء كثيفة وعباءة حمراء داكنة وعمامة سوداء. وكل من عداه من الظهر تماماً والرأس مستقيم فلا يظهر خد، أو اليد وحدها.",
    "لا امرأة ولا طفل ولا ما يوهمهما. الرجل يُعرف من ظهره بعمامة ملفوفة تظهر الأذنين والعنق، لا بقماش منسدل. والثياب واسعة لا تصف الجسد.",
    "القمر في s01a وs01d وs01e نصفان منفصلان متباعدان بوضوح، والجبل في s01a بينهما تماماً. وهو بدر كامل غير منشق في s01c وs01j. والهلال ممنوع.",
    "الجذع في s03 واحد: جذع نخلة يابس غليظ قائم بلا سعف. والمسجد بسقف من سعف على جذوع، بلا مئذنة ولا قبة ولا محراب مزخرف. والمنبر ثلاث درجات خشبية بسيطة.",
    "الشجرة في s04 واحدة: طلحة ضخمة بتاج عريض وجذور عارية هائلة، قائمة لا مائلة ولا ساقطة، وبلا وجه ولا عينين. والأعرابي واحد: عباءة بنية فاتحة وعمامة مائلة إلى البياض.",
    "الفرس في s05 واحدة: كستنائية سليمة هادئة الملامح بأربع قوائم صحيحة، بلا ألم. والسحابة مضيئة بأنوار مستديرة دافئة، لا فوانيس معلقة ولا نجوم مدببة. والرجل بعباءة زرقاء داكنة وعمامة بيضاء.",
    "الحيوانات في s06 بتشريح طبيعي ولو كثرت. ولا يظهر مرض ولا تشوّه على أحد.",
    "لا كتابة ولا أرقام ولا شعارات ولا نقوش على العملات، والكتاب في s05j مغلق بلا أي حرف. ولا صلبان ولا ما يشبهها: انتبه لأعمدة السقف والنوافذ المتقاطعة. ولا سلاح ولا دم ولا آلات موسيقية.",
    "الثلث الأسفل هادئ قليل التفاصيل لأن الكتابة تُركَّب فوقه، والعنصر الرئيس في الثلث الأوسط. والمشهد الليلي مضاء بما يكفي ليُقرأ على الهاتف. ولا أدوات حديثة إلا في s01j وs05j.",
    "افحص كل صورة بعينك على accept قبل تسليمها، وأعد المخالف حتى ثلاث محاولات، ثم غيّر الزاوية.",
])

ACCENT = {w: 1 for w in """
انشق نصفين جبل بأعينهم آية شقتان اشهدوا سحر المسافرين كلهم القوافل نعم رأيناه وكذبوا آمنت تره
مذعورا يهدد جهل ساجدا فتقدم خطوة وفجأة انقلب خندق نار وهول وأجنحة لاختطفته الملائكة حفظه يقدر
صاح فارتج تبكي يسمعون الجذع منبرا وحده ينشق وضمه يئن سكن الذكر بكى تحن أحق تشتاقوا
شجرة تمشي شقا تشهد الدليل الصحراء يشهد الشجرة فدعاها فأقبلت قامت فشهدت رجعت معك
سحابة مصابيح القرآن اضطربت فسكنت فاضطربت ابنه السماء كالمصابيح غاب دنت لصوتك الناس أسيد بيتك
أعمى لحظة ثلاثة ملكا أحب فشفاهم الإبل البقر الغنم مسكين ورثته بصري شئت أمسك رضي وسخط شكر أنت
""".split()}


def finish():
    """الكلمات الملوّنة، وضربة التقريب، ووجه أبي جهل المسموح، ومحاولتان لكل جملة في ملف الصوت."""
    strip = lambda t: re.sub(r"[^\u0621-\u063a\u0641-\u064a ]", "", t)  # noqa: E731
    load = lambda p: json.loads(p.read_text(encoding="utf-8"))  # noqa: E731
    save = lambda p, d: p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")  # noqa: E731
    blocks = load(HERE / "blocks.json")
    for b in blocks:
        b["accent"] = [w for c in b["caption"] for w in c.split() if strip(w) in ACCENT]
    save(HERE / "blocks.json", blocks)
    save(HERE / "reels.json", [dict(r, punch=True) for r in load(HERE / "reels.json")])
    for name in ("codex_job.json", "queue_items.json"):
        data = load(HERE / name)
        for it in (data["items"] if isinstance(data, dict) else data):
            if Path(it["file"]).stem in FACE:
                it["prompt"] = it["prompt"].replace(
                    "Every person is an adult man in wide loose clothing seen from behind or with the face completely out of frame. No visible face, no women.",
                    "Only the crimson-cloaked pagan chief shows his face; every other person is an adult man in wide loose clothing seen from directly behind. No women.")
                it["accept"]["must_not"] = ["any visible face except the crimson-cloaked pagan chief"] + it["accept"]["must_not"][1:]
        save(HERE / name, data)
    path = q.ROOT / "ops" / "voice" / "sahiha1.json"
    base = [v for vs in load(path)["variants"].values() for v in vs]
    save(path, dict(slug="sahiha1", variants={"t" + k: [dict(v, id=v["id"] + k) for v in base] for k in "ab"}))


if __name__ == "__main__":
    q.main()
    finish()
