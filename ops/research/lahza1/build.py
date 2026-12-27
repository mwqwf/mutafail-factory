# -*- coding: utf-8 -*-
"""سلسلة «لحظات لا تُصدَّق»، الدفعة الأولى: سبعة ريلز لصفحة فيسبوك وقناة الحكايات (طلب المالك 2026-12-26).

سبب الاختيار والبناء في README.md: خطر لا مخرج منه، ثم نجاة أو برهان يأتي من حيث لا يُنتظر. القالب ops/research/qisar/build.py.
    python3 ops/research/lahza1/build.py
"""
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("qisar_build", HERE.parent / "qisar" / "build.py")
q = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(q)
NABI = q.NABI

BACK = "seen from directly behind"
MEN = "men in wide loose robes and tightly wound turbans that leave ears and neck visible, all seen from directly behind"
OLDMAN = f"a tall man in a wide dark brown wool robe and a white wound turban, {BACK}"
WORKER = f"a broad man in a wide sand-coloured robe and a grey wound turban, {BACK}"
ARCHER = f"a strong man in a wide off-white robe with a dark blue cloak and a white wound turban, {BACK}"
READER = f"a dignified man in a wide pale grey robe and a white wound turban, {BACK}"
YOUTH = f"a tall adult man in a wide clean light green robe and a white wound turban, {BACK}"
PRISONER = f"a lean man in a wide plain white robe and a white wound turban, {BACK}"
TYRANT = f"a huge man in a wide black and gold cloak and a black wound turban, {BACK}"
TALL = f"a very tall powerful man in a wide patched brown wool cloak and a white wound turban, {BACK}"
BEDOUIN = "wide coarse black-and-brown striped wool sleeve"
CAVE = "Period details: a very ancient mountain country, bare rock and dry grass, no buildings unless mentioned, no modern objects. "
HIJAZ = "Period details: bare rocky hills between Mecca and Medina around the year 625, no buildings, no banners, no modern objects. "
MADINA = "Period details: Medina around the year 627, palm groves, low mudbrick houses, clay oil lamps, no domes, no minarets, no banners, no modern objects. "
DESERT = "Period details: an ancient Arabian desert camp of goat-hair tents, camels and leather goods, no banners, no modern objects. "
YEMEN = "Period details: Yemen and Medina around the year 632, stone and mudbrick walls, palm trunks, no domes, no minarets, no banners, no modern objects. "
WADI = "Period details: a wild Arabian valley full of thorny acacia trees around the year 626, no buildings, no banners, no modern objects. "

# كل كتلة: النص، صورها، وصاحب الصوت. و"nabi" و"told" كلام منقول يقوله الراوي نفسه: لا يُؤدّى صوت النبي ﷺ، ولا صوت امرأة.
REELS = [
 dict(id="u01", event="الصخرة والغار", structure=["انغلاق", "لا مخرج", "شرط النجاة", "الأبوان", "انفراج أول", "ترك المعصية", "انفراج ثان", "الأخير", "الأجر", "الخروج", "سؤال"], period=CAVE,
  title="سقطت الصخرة وأُغلق الغار على ثلاثة رجال! كيف خرجوا؟",
  blocks=[("سَقَطَتِ الصَّخْرَةُ،| وَأُغْلِقَ الغَارُ| عَلَى ثَلَاثَةِ رِجَالٍ!", ["a"]),
          ("لَا بَابَ!| لَا ضَوْءَ!| وَالصَّخْرَةُ لَا تَتَحَرَّكُ!", ["b"]),
          ("إِنَّهُ لَا يُنْجِيكُمْ| مِنْ هَذِهِ الصَّخْرَةِ| إِلَّا أَنْ تَدْعُوا اللهَ| بِصَالِحِ أَعْمَالِكُمْ!", ["b", "c"], "cave_elder"),
          ("فَدَعَا الأَوَّلُ!| كَانَ يَسْقِي أَبَوَيْهِ اللَّبَنَ| قَبْلَ كُلِّ أَحَدٍ!", ["d"]),
          ("فَوَجَدْتُهُمَا نَائِمَيْنِ،| فَلَبِثْتُ وَالقَدَحُ عَلَى يَدَيَّ،| حَتَّى بَرَقَ الفَجْرُ!", ["d", "e"], "cave_son"),
          ("فَتَحَرَّكَتِ الصَّخْرَةُ!| وَلَكِنَّهُمْ لَا يَسْتَطِيعُونَ| الخُرُوجَ!", ["f"]),
          ("وَدَعَا الثَّانِي!| قَدَرَ عَلَى مَعْصِيَةٍ يَشْتَهِيهَا،| ثُمَّ تَرَكَهَا خَوْفًا مِنَ اللهِ!", ["g"]),
          ("اللَّهُمَّ إِنْ كُنْتُ فَعَلْتُ ذَلِكَ| ابْتِغَاءَ وَجْهِكَ،| فَافْرُجْ عَنَّا!", ["c"], "cave_second"),
          ("فَتَحَرَّكَتْ أَكْثَرَ!| وَمَا زَالَتِ الفَتْحَةُ| أَضْيَقَ مِنْهُمْ!", ["h"]),
          ("بَقِيَ رَجُلٌ وَاحِدٌ!| فَمَاذَا عِنْدَهُ؟", ["c"]),
          ("تَرَكَ أَجِيرٌ أَجْرَهُ عِنْدَهُ| وَذَهَبَ!", ["i"]),
          ("فَثَمَّرْتُ أَجْرَهُ،| حَتَّى كَثُرَتْ مِنْهُ الأَمْوَالُ!", ["j"], "cave_boss"),
          ("ثُمَّ رَجَعَ الأَجِيرُ،| فَأَعْطَاهُ كُلَّ شَيْءٍ!", ["j"]),
          ("فَانْفَرَجَتِ الصَّخْرَةُ،| فَخَرَجُوا يَمْشُونَ!", ["k"]),
          ("لَوْ كُنْتَ مَعَهُمْ،| بِأَيِّ عَمَلٍ| كُنْتَ سَتَدْعُو؟", ["l"])],
  images=dict(
   a=(f"The instant of disaster: a gigantic boulder crashing down a rainy mountainside and slamming across the mouth of a dark cave, dust, water and stones exploding outward, the last sliver of daylight closing, tiny silhouettes of three {MEN}, safe deep inside.", "grok"),
   b=(f"Inside a black sealed cave: three {MEN}, pushing with all their strength against an enormous rough boulder that completely fills and seals the whole entrance from wall to wall, no opening and no landscape visible anywhere, only one hair-thin broken line of light along its upper edge, dust in the air, faint light on their backs, tense and readable.", "grok"),
   c=(f"Inside the dark cave: three {MEN}, sitting close together on the ground facing the huge boulder, one of them with both open palms raised, one weak ray of light falling on the raised hands.", "grok"),
   d=("Close view of two weathered hands in dark brown wool sleeves holding a wooden bowl full of fresh white milk very still in a dim stone hut at night, two sleeping mats with thick folded blankets as vague shapes in the dark beyond, one tiny oil lamp, faces out of frame.", "grok"),
   e=(f"{OLDMAN}, standing motionless in the doorway of a small stone hut holding a wooden bowl in front of him, the first line of dawn breaking over the mountains, exhausted but patient, goats asleep in the yard.", "grok"),
   f=("From inside the black sealed cave: a giant boulder still blocks the entire entrance, but beside it a vertical slit only as wide as a human hand has opened, one thin blade of brilliant daylight cutting across the dark cave floor, dust dancing in it. The slit is far too narrow for a man, no sky and no landscape visible, no person.", "grok"),
   g=(f"{ARCHER.replace('a strong man', 'a man')}, walking away fast into a dark blue night from a lit open doorway behind the camera, a scattered handful of plain unmarked gold coins glowing on the stone path at his feet, strong sense of leaving something behind, nobody else.", "grok"),
   h=("Close view inside the dark cave: a giant boulder presses against the rock wall leaving a vertical gap only as wide as one forearm, a man's bare forearm and hand in a wide sand-coloured sleeve pushed through the gap toward burning white daylight, the sleeve jammed against the stone, no body, no head and no face in the frame, no sky and no landscape visible.", "grok"),
   i=("A few plain unmarked silver coins lying forgotten on a rough stone wall beside an empty reaping basket at sunset, a small figure of a labourer in a wide robe walking away on the far road seen from directly behind.", "grok"),
   j=(f"Wide golden valley filled with healthy cattle, camels and sheep as far as the eye can see, {WORKER}, standing on a low rise with his arm stretched out over all of it, offering it to another man in a worn grey robe beside him seen from directly behind.", "grok"),
   k=(f"Glorious release: three {MEN}, walking out of the open cave into blinding sunlight after rain, the giant boulder rolled aside, green valley and a clearing sky before them, arms open.", "grok"),
   l=("The empty cave mouth seen from deep inside the darkness, perfectly open, framing a radiant peaceful valley, one shaft of sun reaching the stone floor where three people had been sitting, no person.", "free")),
  desc="دخلوا الغار ليبيتوا، فسقطت صخرة وسدّته عليهم! ثلاثة رجال، وثلاث دعوات، وصخرة تتحرك مع كل دعوة. فماذا قال كل واحد منهم؟\nمن سلسلة «لحظات لا تُصدَّق»: قصص حقيقية بمصادرها.",
  sources=["صحيح الإمام البخاري رحمه الله، رقم 2272، عن ابن عمر رضي الله عنهما عن النبي ﷺ: انحدار الصخرة، ودعاء كل واحد منهم، وانفراجها ثلاث مرات. الأقوال من لفظ الحديث مختصرة. الدرجة: صحيح.",
           "صحيح الإمام البخاري رحمه الله، رقم 3465: رواية أخرى للقصة نفسها. الدرجة: صحيح.",
           "الصور تخيّل للأجواء، والأصوات أداء لنص الحوار المنقول."],
  tags=["أصحاب الغار", "بر الوالدين", "لحظات لا تصدق", "قصص نبوية"]),

 dict(id="u02", event="الزنابير الحارسة", structure=["حاجز عجيب", "سؤال", "حصار", "عرض أمان", "دعاء", "غدر", "انتقام", "مكان مكشوف", "المدد", "العجز", "الحفظ"], period=HIJAZ,
  title="جاؤوا يطلبونه فوقفت في وجوههم سحابة من الزنابير!",
  blocks=[("جَاءُوا يَطْلُبُونَهُ،| فَوَقَفَتْ فِي وُجُوهِهِمْ| سَحَابَةٌ مِنَ الزَّنَابِيرِ!", ["a", "b"]),
          ("مَنْ هَذَا| الَّذِي تَحْرُسُهُ الزَّنَابِيرُ؟", ["b"]),
          ("عَاصِمُ بْنُ ثَابِتٍ رَضِيَ اللهُ عَنْهُ!| حَاصَرَهُ وَأَصْحَابَهُ| قَرِيبٌ مِنْ مِئَةِ رَامٍ!", ["c"]),
          ("لَكُمُ العَهْدُ وَالمِيثَاقُ| إِنْ نَزَلْتُمْ إِلَيْنَا| أَنْ لَا نَقْتُلَ مِنْكُمْ رَجُلًا!", ["d"], "enemy"),
          ("وَعْدٌ بِالأَمَانِ!| فَهَلْ يَنْزِلُ إِلَيْهِمْ؟", ["d"]),
          ("لَمْ يَنْزِلْ!| وَرَفَعَ دُعَاءَهُ:", ["e"]),
          ("اللَّهُمَّ أَخْبِرْ عَنَّا نَبِيَّكَ!", ["e"], "asim"),
          ("وَثَبَتَ مَكَانَهُ| حَتَّى نَالَ الشَّهَادَةَ!", ["f"]),
          ("وَنَزَلَ إِلَيْهِمْ ثَلَاثَةٌ مِنْ أَصْحَابِهِ،| فَرَبَطُوهُمْ!", ["g"]),
          ("هَذَا أَوَّلُ الغَدْرِ!", ["g"], "companion"),
          ("ثُمَّ أَرْسَلَ أَعْدَاؤُهُ رِجَالًا،| لِيَنْتَقِمُوا مِنْهُ| حَتَّى بَعْدَ مَوْتِهِ!", ["h"]),
          ("لَا حَارِسَ!| وَلَا جَيْشَ!| فَمَنْ يَمْنَعُهُمْ؟", ["a"]),
          ("فَبَعَثَ اللهُ عَلَيْهِ| مِثْلَ الظُّلَّةِ مِنَ الزَّنَابِيرِ!", ["i", "b"]),
          ("فَحَمَتْهُ مِنْهُمْ!| فَلَمْ يَقْدِرُوا مِنْهُ| عَلَى شَيْءٍ!", ["j"]),
          ("مَنْ حَفِظَ اللهَ| حَفِظَهُ اللهُ!", ["k"])],
  images=dict(
   a=(f"Low angle from behind: a small group of hard {MEN}, climbing toward the top of a lonely rocky hill at sunrise, all stopping at once with arms thrown up, a dark living cloud swelling above the crest ahead of them.", "grok"),
   b=("Astonishing: a gigantic dense swirling swarm of golden-brown wasps hanging like a dome over the empty top of a rocky hill, lit from behind by a low sun, thousands of tiny wings sparkling, only bare rock beneath, no person.", "grok"),
   c=(f"High wide view: a tiny group of ten {MEN}, standing back to back on top of a bare rocky hill at dusk, completely surrounded on the plain below by a huge ring of nearly one hundred archers, long shadows, overwhelming odds.", "grok"),
   d=(f"One confident man in a wide dark red cloak and black wound turban {BACK}, at the foot of the hill holding up one open empty palm toward the men on the summit as a promise, while behind his own back his other hand hides a coil of bowstring.", "grok"),
   e=(f"{ARCHER}, standing alone on the highest rock with both palms lifted to a dramatic sky, cloak flying in the wind, the ring of enemy campfires tiny and far below.", "grok"),
   f=("The empty summit rock at last light: a dark blue cloak caught on a stone and moving gently in the wind, a wooden bow resting upright against the rock, one bright ray of sun breaking through heavy clouds, no person.", "grok"),
   g=("Close view: bowstrings being wound tightly around two wrists in wide plain sleeves, the captive hands clenched in anger, dust and low sun, no injury, faces out of frame.", "grok"),
   h=(f"Three {MEN}, riding fast on horses along a rocky night road under a pale moon, cloaks streaming, seen from directly behind, determined and menacing.", "grok"),
   i=("An immense dark swirling cloud of wasps pouring over a mountain ridge and down through golden sunrise light like living smoke, the bare rocky hilltop ahead, no person.", "grok"),
   j=(f"Four {MEN}, running away down a stony slope with their cloaks pulled over their heads, the huge humming cloud of wasps hovering still over the hilltop above them, nobody stung, nobody hurt.", "grok"),
   k=("A silent rocky hilltop under an immense starry sky, one soft warm light resting on the bare stones, a few last wasps glowing like sparks in the air, deep peace, no person.", "grok")),
  desc="حاصره قريب من مئة رامٍ، وعرضوا عليه الأمان فلم يصدّقهم. ثم جاء أعداؤه ينتقمون منه، فوجدوا في وجوههم ما لم يتوقعوه! قصة عاصم بن ثابت رضي الله عنه.\nمن سلسلة «لحظات لا تُصدَّق»: قصص حقيقية بمصادرها.",
  sources=["صحيح الإمام البخاري رحمه الله، رقم 4086، عن أبي هريرة رضي الله عنه: الحصار، والأقوال الثلاثة بلفظها، و«فبعث الله عليه مثل الظلة من الدَّبْر فحمته من رسلهم». الدرجة: صحيح. والدَّبْر: الزنابير، وقيل النحل.",
           "الخاتمة من معنى حديث «احفظ الله يحفظك»، جامع الإمام الترمذي رحمه الله، رقم 2516. الدرجة: حسن صحيح.",
           "الصور تخيّل للأجواء، والأصوات أداء لنص الحوار المنقول."],
  tags=["عاصم بن ثابت رضي الله عنه", "حمي الدبر", "لحظات لا تصدق", "قصص الصحابة رضي الله عنهم"]),

 dict(id="u03", event="الجمل الباكي", structure=["دموع", "شكوى بلا متهم", "البستان", "الحنين", "المسح", "من صاحبه", "الفتى", "العتاب", "الشكوى", "المظلوم"], period=MADINA,
  title="جمل يبكي ويشكو صاحبه! فلمن اشتكى؟",
  blocks=[("جَمَلٌ يَبْكِي!| وَالدُّمُوعُ تَسِيلُ| مِنْ عَيْنَيْهِ!", ["a"]),
          ("لَمْ يَكُنْ يَبْكِي فَقَطْ!| كَانَ يَشْكُو!| فَمَنِ الَّذِي ظَلَمَهُ؟", ["b"]),
          (f"دَخَلَ النَّبِيُّ {NABI}| بُسْتَانًا فِي المَدِينَةِ،| وَفِيهِ جَمَلٌ!", ["c"]),
          (f"فَلَمَّا رَأَى الجَمَلُ| النَّبِيَّ {NABI}| حَنَّ،| وَذَرَفَتْ عَيْنَاهُ!", ["d", "a"]),
          ("وَالحَنِينُ:| صَوْتُ الجَمَلِ| حِينَ يَشْتَاقُ أَوْ يَتَأَلَّمُ!", ["d"]),
          (f"فَأَتَاهُ النَّبِيُّ {NABI}،| فَمَسَحَ عَلَيْهِ،| فَسَكَتَ!", ["e"]),
          ("ثُمَّ سَأَلَ:| مَنْ رَبُّ هَذَا الجَمَلِ؟| لِمَنْ هَذَا الجَمَلُ؟", ["c", "e"], "nabi"),
          ("أَيْ: مَنْ صَاحِبُهُ؟| فَجَاءَ فَتًى مِنَ الأَنْصَارِ| رَضِيَ اللهُ عَنْهُمْ!", ["f"]),
          ("لِي| يَا رَسُولَ اللهِ!", ["f"], "youth"),
          ("أَفَلَا تَتَّقِي اللهَ| فِي هَذِهِ البَهِيمَةِ| الَّتِي مَلَّكَكَ اللهُ إِيَّاهَا؟", ["g"], "nabi"),
          ("وَكَيْفَ عَرَفَ| مَا فِي قَلْبِ الجَمَلِ؟", ["b"]),
          ("فَإِنَّهُ شَكَا إِلَيَّ| أَنَّكَ تُجِيعُهُ| وَتُدْئِبُهُ!", ["a"], "nabi"),
          ("أَيْ: تُجِيعُهُ| وَتُتْعِبُهُ بِالعَمَلِ!", ["h"]),
          ("جَمَلٌ لَا يَتَكَلَّمُ،| وَوَصَلَتْ شَكْوَاهُ!", ["i"]),
          ("فَكَيْفَ بِإِنْسَانٍ| ظُلِمَ،| ثُمَّ رَفَعَ يَدَيْهِ إِلَى اللهِ؟", ["j"])],
  images=dict(
   a=("Extreme close view of a brown camel's huge dark eye with long lashes filling the whole width of the frame, one large clear tear rolling down its soft fur, golden light and palm trees reflected in the eye, the background only soft dark blurred palm trunks, deeply moving, the animal healthy and unhurt, absolutely no person and no figure anywhere, not even far away or in the reflection.", "grok"),
   b=("A tired but healthy brown camel standing alone with its head lowered against a mudbrick garden wall at dusk, a simple rope halter lying loose on the ground, long shadow, lonely, no person.", "grok"),
   c=("An open wooden garden gate in a mudbrick wall leading into a lush date-palm orchard in Medina, warm morning light pouring along the empty path between the palms, a camel standing far inside, absolutely no person and no shadow of a person.", "free"),
   d=("A brown camel lifting its head suddenly and stretching its long neck forward toward warm light coming from outside the frame, wet shining eyes, ears raised, dust sparkling between the palm trunks, absolutely no person.", "grok"),
   e=("The same brown camel perfectly calm, eyes half closed, head lowered and resting peacefully in a pool of soft golden light among the palms, wet trace of a tear under its eye, absolutely no person and no hand.", "grok"),
   f=(f"{YOUTH}, hurrying into the palm orchard between the trunks with one hand raised to answer, dust under his sandals, a brown camel standing ahead of him.", "grok"),
   g=(f"{YOUTH}, standing with his head bowed deeply in shame before the brown camel in the orchard, his hands hanging open at his sides, warm light, nobody else.", "grok"),
   h=("A heavy pile of full leather water bags and thick ropes beside an old stone well at noon, and next to it a small empty wooden feeding trough, harsh sun, no animal, no person.", "free"),
   i=("The brown camel walking free and light along an orchard path beside a trough overflowing with fresh green fodder, morning sun behind it, happy and healthy, no rope, no person.", "grok"),
   j=(f"A poor man in a wide worn wool robe and a wound turban {BACK}, alone on a hill at night with both open palms raised toward an immense starry sky, one small warm light on his hands.", "grok")),
  desc="جمل في بستان بالمدينة، لما رأى النبي ﷺ حنّ وذرفت عيناه! فمن الذي ظلمه؟ وماذا قال النبي ﷺ لصاحبه؟\nمن سلسلة «لحظات لا تُصدَّق»: قصص حقيقية بمصادرها.",
  sources=["سنن الإمام أبي داود رحمه الله، رقم 2549، عن عبد الله بن جعفر رضي الله عنهما: «فلما رأى النبي ﷺ حنّ وذرفت عيناه»، والحوار كله بلفظه. الدرجة: صحيح (صححه الشيخ الألباني رحمه الله).",
           "الصور تخيّل للأجواء ولا تصوّر النبي ﷺ بحال."],
  tags=["الجمل الذي بكى", "معجزات نبوية", "لحظات لا تصدق", "الرفق بالحيوان"]),

 dict(id="u04", event="الفرس التي تضطرب بالقرآن", structure=["لغز متكرر", "سؤال", "الليل", "الخطر على الابن", "تجربة أولى", "تجربتان", "القيام", "رفع الرأس", "الضوء", "الصباح", "الجواب"], period=MADINA,
  title="كلما قرأ القرآن اضطربت فرسه! فماذا كان فوقه؟",
  blocks=[("كُلَّمَا قَرَأَ القُرْآنَ| اضْطَرَبَتْ فَرَسُهُ!| وَإِذَا سَكَتَ سَكَنَتْ!", ["a", "b"]),
          ("تَكَرَّرَ الأَمْرُ| مَرَّةً بَعْدَ مَرَّةٍ!| فَمَا الَّذِي يُحَرِّكُهَا؟", ["b"]),
          ("أُسَيْدُ بْنُ حُضَيْرٍ رَضِيَ اللهُ عَنْهُ| يَقْرَأُ سُورَةَ البَقَرَةِ| فِي جَوْفِ اللَّيْلِ!", ["c"]),
          ("وَفَرَسُهُ مَرْبُوطَةٌ عِنْدَهُ،| وَابْنُهُ يَحْيَى| قَرِيبٌ مِنْهَا!", ["d"]),
          ("قَرَأَ،| فَجَالَتِ الفَرَسُ!| فَسَكَتَ،| فَسَكَنَتْ!", ["a", "b"]),
          ("ثُمَّ قَرَأَ،| فَجَالَتْ!| ثُمَّ قَرَأَ،| فَجَالَتْ أَيْضًا!", ["c", "e"]),
          ("فَخَشِيتُ أَنْ تَطَأَ يَحْيَى،| فَقُمْتُ إِلَيْهَا!", ["f"], "usayd"),
          ("ثُمَّ رَفَعَ رَأْسَهُ| إِلَى السَّمَاءِ!| فَمَاذَا رَأَى؟", ["g"]),
          ("فَإِذَا مِثْلُ الظُّلَّةِ| فَوْقَ رَأْسِي،| فِيهَا أَمْثَالُ السُّرُجِ!", ["h", "g"], "usayd"),
          ("كَالسَّحَابَةِ،| فِيهَا أَنْوَارٌ كَالمَصَابِيحِ!| ثُمَّ ارْتَفَعَتْ| حَتَّى غَابَتْ!", ["h", "i"]),
          (f"فَلَمَّا أَصْبَحَ| أَخْبَرَ النَّبِيَّ {NABI}،| فَقَالَ لَهُ:", ["j"]),
          ("تِلْكَ المَلَائِكَةُ| كَانَتْ تَسْتَمِعُ لَكَ!", ["i"], "nabi"),
          ("وَلَوْ قَرَأْتَ| لَأَصْبَحَتْ يَرَاهَا النَّاسُ| مَا تَسْتَتِرُ مِنْهُمْ!", ["j"], "nabi"),
          ("فَإِذَا قَرَأْتَ اللَّيْلَةَ،| فَهَلْ تَدْرِي| مَنْ يَسْتَمِعُ إِلَيْكَ؟", ["k"])],
  images=dict(
   a=("Night in a mudbrick courtyard: a powerful dark horse tied by a long rope rearing and tossing its mane in sudden excitement, straw and dust flying, eyes bright, moonlight and one warm oil lamp, healthy animal, no person.", "grok"),
   b=("The same dark horse standing perfectly frozen and silent in the moonlit courtyard, ears pointed straight up, head lifted toward the sky as if watching something above the frame, soft light on its face, no person.", "grok"),
   c=(f"{READER}, sitting on a mat in a mudbrick courtyard at night with a small oil lamp beside him, back straight, reciting from memory, no book, deep blue sky above.", "grok"),
   d=("A narrow moonlit courtyard: the dark horse's hooves and rope in the foreground, and close behind it a small rolled woven blanket and a tiny pillow on a mat lying empty near the wall, tense closeness, no person.", "free"),
   e=("Dramatic low close view of a dark horse's front hooves stamping and turning on straw and sand, rope snapping tight, dust in cold moonlight, animal healthy, no person.", "grok"),
   f=(f"{READER}, rushing up from his mat toward the restless dark horse with one hand stretched to its rope, robe flying, the oil lamp flame bending.", "grok"),
   g=(f"{READER}, standing completely still in the middle of the dark courtyard with his turbaned head tilted back toward the sky, soft moving golden light falling on him from high above the frame, the light source not visible.", "grok"),
   h=("Looking down at a dark mudbrick courtyard floor at night: dozens of soft round pools of warm golden light drifting slowly over the sand and walls like the light of many lamps from high above the frame, the calm horse beside the wall, no light source visible, no person, no shape in the light.", "grok"),
   i=("An immense clear night sky over low mudbrick roofs and palms, one faint golden glow fading very high among the stars, silence, absolutely no figure and no shape in the light.", "grok"),
   j=("Sunrise over low mudbrick houses and palms of Medina, an empty lane leading toward a simple low palm-trunk mosque glowing with soft morning light, absolutely no person.", "free"),
   k=(f"A man in a wide plain robe and white wound turban {BACK}, sitting alone at night before a small open window full of stars, one oil lamp, hands resting on his knees, gentle golden light on his shoulders.", "grok")),
  desc="كلما قرأ أُسيد بن حُضير رضي الله عنه القرآن اضطربت فرسه، فإذا سكت سكنت! ثم رفع رأسه إلى السماء، فماذا رأى؟ وماذا قال له النبي ﷺ؟\nمن سلسلة «لحظات لا تُصدَّق»: قصص حقيقية بمصادرها.",
  sources=["صحيح الإمام البخاري رحمه الله، رقم 5018، عن أسيد بن حضير رضي الله عنه: القراءة والفرس وسورة البقرة. الدرجة: صحيح.",
           "صحيح الإمام مسلم رحمه الله، رقم 796: «فخشيت أن تطأ يحيى فقمت إليها فإذا مثل الظلة فوق رأسي فيها أمثال السرج»، وقول النبي ﷺ بلفظه. الدرجة: صحيح.",
           "الصور تخيّل للأجواء، ولا تصوّر النبي ﷺ ولا الملائكة بحال."],
  tags=["أسيد بن حضير رضي الله عنه", "سورة البقرة", "لحظات لا تصدق", "فضل القرآن"]),

 dict(id="u05", event="الوشاح الأحمر", structure=["تهمة", "من هي", "الضياع", "الاتهام", "الكرب", "ظل في السماء", "السقوط", "البراءة", "سر الطائر", "الإسلام", "ذكرى"], period=DESERT,
  title="اتهموها بسرقة الوشاح فجاءت براءتها من السماء!",
  blocks=[("اتَّهَمُوهَا بِالسَّرِقَةِ،| فَجَاءَتْ بَرَاءَتُهَا| مِنَ السَّمَاءِ!", ["a", "b"]),
          ("كَانَتْ أَمَةً عِنْدَ قَوْمٍ،| ثُمَّ أَعْتَقُوهَا،| فَبَقِيَتْ مَعَهُمْ!", ["c"]),
          ("وَفِي يَوْمٍ| ضَاعَ وِشَاحٌ أَحْمَرُ!| بَحَثُوا عَنْهُ| فَلَمْ يَجِدُوهُ!", ["d", "e"]),
          ("فَاتَّهَمُونِي بِهِ!", ["a"], "told"),
          ("فَتَّشُوهَا!| وَاشْتَدُّوا عَلَيْهَا!| وَلَا أَحَدَ يُصَدِّقُهَا!", ["a"]),
          ("هِيَ تَعْلَمُ| أَنَّهَا بَرِيئَةٌ!| فَمَنْ يَشْهَدُ لَهَا؟", ["f"]),
          ("فَبَيْنَا هُمْ حَوْلِي،| وَأَنَا فِي كَرْبِي،| إِذْ أَقْبَلَتِ الحُدَيَّا!", ["g"], "told"),
          ("الحُدَيَّا: طَائِرٌ جَارِحٌ!| اقْتَرَبَ مِنْ رُءُوسِهِمْ!| فَمَاذَا يَحْمِلُ؟", ["k"]),
          ("ثُمَّ أَلْقَاهُ| فَوَقَعَ بَيْنَهُمْ!| إِنَّهُ الوِشَاحُ!", ["b", "i"]),
          ("هَذَا الَّذِي اتَّهَمْتُمُونِي بِهِ،| وَأَنَا مِنْهُ بَرِيئَةٌ!", ["i"], "told"),
          ("كَانَ الطَّائِرُ قَدْ خَطَفَهُ،| يَحْسَبُهُ لَحْمًا!", ["h"]),
          (f"فَجَاءَتْ إِلَى النَّبِيِّ {NABI}| فَأَسْلَمَتْ!| وَكَانَتْ تَقُولُ:", ["j"]),
          ("وَيَوْمَ الوِشَاحِ| مِنْ أَعَاجِيبِ رَبِّنَا!", ["k"], "told"),
          ("إِنِ اتَّهَمُوكَ ظُلْمًا،| فَاللهُ يَعْلَمُ الحَقِيقَةَ!", ["l"])],
  images=dict(
   a=(f"Threatening tight ring of many {MEN}, standing shoulder to shoulder in the foreground in a desert camp at noon, forming a solid wall of backs across the frame, arms raised and fingers pointing forward and down over one another at a spot completely hidden behind their bodies, dust and hard light. The spot they point at is never visible, nobody stands alone and nobody is pointed at.", "grok"),
   b=("Looking straight up into a blazing blue sky: a large brown kite bird with wide wings directly overhead, a long bright red leather sash falling from its claws and twisting through the air toward the camera, sun flare, no person.", "grok"),
   c=("A lonely small patched tent pitched apart from a big desert camp of goat-hair tents, wide empty sand between them, late light, no person.", "free"),
   d=("A bright red leather sash decorated with simple stitched strips lying alone on pale desert sand beside a tent rope, wind lifting one end, vivid red against yellow sand, no person.", "grok"),
   e=(f"Several {MEN}, searching a desert camp, turning over rugs, saddlebags and baskets, one throwing a rug aside, dust flying, urgency.", "grok"),
   f=("A single small set of footprints ending in the middle of a ring of many large footprints on desert sand, long shadows of standing men falling across it from outside the frame, powerful loneliness, no person visible.", "free"),
   g=(f"Low angle from behind a circle of {MEN}, suddenly looking up with raised arms as a big brown kite bird swoops very low over their turbans, wings spread wide, dust swirling.", "grok"),
   h=("Majestic close view of a brown kite bird of prey in flight carrying a bright red leather sash in its talons, every feather sharp, desert camp tiny and blurred far below, no person.", "grok"),
   i=("A bright red leather sash lying on the sand in the exact centre of a ring of men's sandalled feet and robe hems, all frozen in shock, dust still rising around it, only feet and hems visible, no faces.", "grok"),
   j=("A simple small wool tent standing in the sunny sand courtyard of an early mosque with palm-trunk pillars and palm-frond roof in Medina, peaceful golden light, absolutely no person.", "free"),
   k=("The brown kite bird circling high and free in a vast golden evening sky above an oasis of palms, light rays through clouds, no person.", "grok"),
   l=(f"A lone man in a wide worn robe and wound turban {BACK}, standing tall on a dune while a crowd of men walks away from him into the haze, a great shaft of sunlight falling on him from the clouds.", "grok")),
  desc="ضاع وشاح أحمر، فاتهموها به وهي بريئة، ولا أحد يصدقها! ثم أقبل طائر من السماء. فماذا ألقى بينهم؟\nمن سلسلة «لحظات لا تُصدَّق»: قصص حقيقية بمصادرها.",
  sources=["صحيح الإمام البخاري رحمه الله، رقم 439، عن عائشة رضي الله عنها: الوشاح والحدأة والاتهام وإسلامها. الدرجة: صحيح.",
           "صحيح الإمام البخاري رحمه الله، رقم 3835: «فبينا هم حولي وأنا في كربي إذ أقبلت الحديا حتى وازت برؤوسنا ثم ألقته»، والأقوال بلفظها مختصرة ينقلها الراوي. الدرجة: صحيح.",
           "الصور تخيّل للأجواء."],
  tags=["يوم الوشاح", "براءة المظلوم", "لحظات لا تصدق", "قصص مؤثرة"]),

 dict(id="u06", event="النار التي لم تضرّه", structure=["نار بلا أذى", "السبب", "المدعي", "السؤال", "الرفض", "الأمر", "الخروج", "الطرد", "اللقاء", "إخفاء الاسم", "الكشف", "العناق"], period=YEMEN,
  title="ألقوه في نار عظيمة فلم تضره! فلماذا أخفى أنه هو؟",
  blocks=[("أَلْقَوْهُ| فِي نَارٍ عَظِيمَةٍ،| فَلَمْ تَضُرَّهُ!", ["a"]),
          ("كَيْفَ نَجَا؟| وَلِمَاذَا أَخْفَى| أَنَّهُ هُوَ؟", ["a"]),
          ("رَجُلٌ فِي اليَمَنِ| ادَّعَى النُّبُوَّةَ كَذِبًا،| فَجَاءُوهُ بِأَبِي مُسْلِمٍ الخَوْلَانِيِّ رَحِمَهُ اللهُ!", ["b", "c"]),
          ("أَتَشْهَدُ أَنَّ مُحَمَّدًا رَسُولُ اللهِ؟", ["b"], "liar"),
          ("نَعَمْ!", ["d"], "abumuslim"),
          ("ثُمَّ سَأَلَهُ| أَنْ يَشْهَدَ لَهُ هُوَ!", ["c"]),
          ("مَا أَسْمَعُ!", ["d"], "abumuslim"),
          ("فَأَمَرَ بِنَارٍ عَظِيمَةٍ،| وَطُرِحَ فِيهَا!| فَلَمْ تَضُرَّهُ!", ["e", "a"]),
          ("إِنْ تَرَكْتَ هَذَا فِي بَلَدِكَ| أَفْسَدَهَا عَلَيْكَ!", ["f"], "adviser"),
          ("فَطَرَدَهُ!| فَسَارَ إِلَى المَدِينَةِ،| فَرَآهُ عُمَرُ رَضِيَ اللهُ عَنْهُ!", ["g", "h"]),
          ("مَا فَعَلَ| الَّذِي حَرَقَهُ الكَذَّابُ بِالنَّارِ؟", ["h"], "umar"),
          ("ذَاكَ| عَبْدُ اللهِ بْنُ ثُوَبٍ!", ["i"], "abumuslim"),
          ("وَهَذَا اسْمُهُ هُوَ!| وَلَمْ يَقُلْ: أَنَا!", ["i"]),
          ("نَشَدْتُكَ بِاللهِ،| أَنْتَ هُوَ؟", ["h"], "umar"),
          ("اللَّهُمَّ نَعَمْ!", ["i"], "abumuslim"),
          ("فَاعْتَنَقَهُ عُمَرُ رَضِيَ اللهُ عَنْهُ| وَبَكَى!", ["j"]),
          ("الحَمْدُ لِلَّهِ| الَّذِي لَمْ يُمِتْنِي| حَتَّى أَرَانِي| مَنْ صُنِعَ بِهِ| كَمَا صُنِعَ بِإِبْرَاهِيمَ الخَلِيلِ!", ["j", "k"], "umar"),
          ("نَجَا مِنَ النَّارِ،| وَلَمْ يَمْدَحْ نَفْسَهُ!", ["k"])],
  images=dict(
   a=(f"Unbelievable: {PRISONER}, standing upright and calm in the very heart of a gigantic roaring bonfire, towering orange flames rising behind him, on both sides and low in front of him across the full width of the frame, burning logs all around, a clear untouched circle of space around his body, his white robe perfectly clean, completely unharmed, sparks filling the black night, heroic scale, large in the frame.", "grok"),
   b=(f"A torchlit stone hall at night: {TYRANT}, sitting high on a stone platform in deep shadow, rows of guards in wide dark robes seen from directly behind, menace and smoke.", "grok"),
   c=(f"{PRISONER}, standing alone and straight, hands tied with rope behind his back, in the middle of a dark stone hall. Far ahead of him on a high stone seat sits a huge broad-shouldered man in a wide black and gold cloak and a big black wound turban, clearly a man, his face lost in total black shadow, two guards beside him seen from directly behind, torches on both sides. No hood, no veil, no standing robed figure.", "grok"),
   d=("Close view from behind the shoulder of a man in a plain white robe and white wound turban, his back straight as stone, torchlight on the cloth, one tied hand slowly closing into a firm fist, face out of frame.", "grok"),
   e=(f"Night outside a stone fortress: {MEN}, throwing bundles of wood onto a gigantic roaring bonfire three times taller than they are, sparks filling the black sky, nobody in the fire.", "grok"),
   f=(f"In a torchlit corridor a frightened adviser in a wide grey robe and dark wound turban {BACK}, leaning toward the huge man in the black and gold cloak seen from directly behind, one hand pointing back toward the glow of a fire outside.", "grok"),
   g=(f"{PRISONER}, riding a camel alone across a vast desert at sunrise toward a distant green oasis, long shadow, freedom, no luggage but a small bag.", "grok"),
   h=(f"Inside a simple early mosque with palm-trunk pillars and sand floor, {TALL}, walking with long steps toward a stranger in a plain white robe standing beside a pillar with his back to the camera, sun rays between the trunks.", "grok"),
   i=("Medium close view from directly behind: a traveller in a wide plain white robe and white wound turban standing beside a palm-trunk pillar with his head humbly lowered, his whole back solid down to the bottom of the frame, one hand gripping his robe, and at the left edge the shoulder and patched brown wool sleeve of a second man facing him, faces out of sight. Natural complete bodies, nothing fading or dissolving into the ground.", "grok"),
   j=("Deeply moving embrace: a very tall man in a patched brown wool cloak and white turban, his back to the camera, holding a man in a plain white robe tightly in his arms, only the back of the tall man and the other man's white sleeves visible, golden dust light, palm-trunk pillars.", "grok"),
   k=("A dead fire at dawn: a wide circle of cold grey ash with one small green plant standing fresh and untouched in the very centre, soft golden sunlight, no person.", "grok")),
  desc="طلب منه مدّعي النبوة أن يشهد له فأبى، فألقاه في نار عظيمة فلم تضرّه! ثم لقيه عمر رضي الله عنه في المدينة، فلماذا أخفى أبو مسلم الخولاني رحمه الله أنه هو؟\nمن سلسلة «لحظات لا تُصدَّق»: قصص حقيقية بمصادرها.",
  sources=["حلية الأولياء للإمام أبي نعيم رحمه الله، 2/129، والحوار من لفظه مختصراً، ومثله في سير أعلام النبلاء للإمام الذهبي رحمه الله. أرسلها راويها كما نبّه الإمام الذهبي رحمه الله، وهي خبر تاريخي مشهور عن أحد كبار التابعين رحمهم الله، وليست حديثاً نبوياً.",
           "الصور تخيّل للأجواء، والأصوات أداء لنص الحوار المنقول."],
  tags=["أبو مسلم الخولاني رحمه الله", "عمر بن الخطاب رضي الله عنه", "لحظات لا تصدق", "الثبات"]),

 dict(id="u07", event="من يمنعك مني", structure=["سيف فوق نائم", "سؤال العدو", "المكان الخالي", "التسلل", "الخوف", "الجواب", "سقوط السيف", "انقلاب", "الرجاء", "العفو", "الشهادة"], period=WADI,
  title="السيف في يد عدوه وهو وحده! فماذا قال له؟",
  blocks=[("السَّيْفُ فِي يَدِ العَدُوِّ!| وَالنَّائِمُ اسْتَيْقَظَ| وَهُوَ وَحْدَهُ!", ["a"]),
          ("مَنْ يَمْنَعُكَ مِنِّي؟", ["b"], "ghawrath"),
          (f"كَانَ النَّبِيُّ {NABI}| عَائِدًا مِنْ غَزْوَةٍ،| فَنَزَلَ تَحْتَ شَجَرَةٍ،| وَعَلَّقَ بِهَا سَيْفَهُ!", ["c", "d"]),
          ("وَتَفَرَّقَ أَصْحَابُهُ رَضِيَ اللهُ عَنْهُمْ| تَحْتَ الشَّجَرِ،| وَنَامُوا!", ["e"]),
          ("فَتَسَلَّلَ رَجُلٌ مِنَ الأَعْدَاءِ،| وَأَخَذَ السَّيْفَ!", ["f", "a"]),
          ("تَخَافُنِي؟", ["b"], "ghawrath"),
          (f"فَقَالَ النَّبِيُّ {NABI}:| لَا!", ["g"], "nabi"),
          ("فَمَنْ يَمْنَعُكَ مِنِّي؟", ["b"], "ghawrath"),
          ("كَلِمَةٌ وَاحِدَةٌ| كَانَتِ الجَوَابَ:| اللهُ!", ["g"], "nabi"),
          ("فَسَقَطَ السَّيْفُ| مِنْ يَدِهِ!", ["h"]),
          (f"فَأَخَذَهُ النَّبِيُّ {NABI}| وَقَالَ:| مَنْ يَمْنَعُكَ مِنِّي؟", ["i"], "nabi"),
          ("كُنْ كَخَيْرِ آخِذٍ!", ["j"], "ghawrath"),
          ("يَرْجُو العَفْوَ!| وَهُوَ الَّذِي| جَاءَ لِيَقْتُلَ!", ["j"]),
          ("أُعَاهِدُكَ| أَنْ لَا أُقَاتِلَكَ!", ["j"], "ghawrath"),
          ("فَخَلَّى سَبِيلَهُ!| وَلَمْ يُعَاقِبْهُ!", ["k"]),
          ("فَرَجَعَ إِلَى أَصْحَابِهِ| وَقَالَ:", ["k", "l"]),
          ("قَدْ جِئْتُكُمْ| مِنْ عِنْدِ خَيْرِ النَّاسِ!", ["l"], "ghawrath")],
  images=dict(
   a=(f"Extreme suspense close view: a rough hand in a {BEDOUIN} silently pulling a gleaming plain steel sword out of a leather scabbard hanging from the branch of a thorny acacia tree, hard sun flashing on the blade, nobody else, face out of frame.", "grok"),
   b=(f"Low angle: a rough hand in a {BEDOUIN} holding a plain steel sword raised high against the blazing sun and acacia branches, the blade pointing up to the sky, only the arm and sword in frame, face out of frame, nobody else.", "grok"),
   c=("One single large shady acacia tree standing in a hot empty valley at noon, a deep pool of shade beneath it, heat haze, absolutely no person.", "free"),
   d=("Close view of a plain straight sword in a simple straight black leather scabbard hanging by a black cord from an acacia branch, short plain curved guard, swinging gently, dappled sunlight, absolutely no person.", "grok"),
   e=(f"A wide valley of scattered thorny acacia trees at noon, small far-apart groups of resting {MEN}, lying and sitting in distant patches of shade, sleepy heat, a great empty distance between them.", "grok"),
   f=(f"A crouching man in a wide coarse black-and-brown striped wool robe and a brown wound turban {BACK}, creeping silently between thorn bushes toward a single big tree in the distance, tense, dust and hard light.", "grok"),
   g=("Radiant empty view beneath a large acacia tree: powerful calm golden sunlight streaming down through the leaves onto the sand, leaves floating in the still air, absolutely no person, no shadow and no shape in the light.", "grok"),
   h=(f"The exact instant a plain steel sword drops from an open trembling hand in a {BEDOUIN}, the blade falling through sunlit dust toward the sand, fingers spread wide, face out of frame.", "grok"),
   i=("A plain steel sword lying flat on the sand in a pool of golden light under the acacia tree, dust settling around it, absolutely no person, no hand, no shadow.", "grok"),
   j=("The man in the wide black-and-brown striped wool robe and brown wound turban on his knees on the sand seen from directly behind, both empty palms open in front of him, warm empty light under the tree ahead, nobody visible in the light.", "grok"),
   k=("The man in the wide coarse black-and-brown horizontally striped wool robe and brown wound turban, the very same dark robe as in the other pictures and never cream or white, walking away free along the sunny valley, empty hands, looking straight ahead, seen from directly behind, long golden light.", "grok"),
   l=(f"The man in the striped wool robe and brown wound turban seen from directly behind, standing before a half circle of amazed {MEN}, in a desert camp at dusk, his arm stretched back toward the far valley he came from.", "grok")),
  desc="استلّ رجل من الأعداء السيف والنبي ﷺ نائم تحت شجرة، وقال: من يمنعك مني؟ فماذا كان الجواب؟ وماذا حدث للسيف؟\nمن سلسلة «لحظات لا تُصدَّق»: قصص حقيقية بمصادرها.",
  sources=["صحيح الإمام البخاري رحمه الله، رقم 4135 و4136، عن جابر رضي الله عنه: الشجرة والسيف و«تخافني؟ قال: لا. قال: فمن يمنعك مني؟ قال: الله»، وأنه لم يعاقبه. الدرجة: صحيح.",
           "مسند الإمام أحمد رحمه الله، رقم 14929، عن جابر رضي الله عنه: سقوط السيف، و«كن كخير آخذ»، و«قد جئتكم من عند خير الناس». الدرجة: حديث صحيح.",
           "الصور تخيّل للأجواء ولا تصوّر النبي ﷺ بحال، والأصوات أداء لنص الحوار المنقول."],
  tags=["السيرة النبوية", "غزوة ذات الرقاع", "لحظات لا تصدق", "عفو النبي ﷺ"]),
]
NARRATED = {"nabi", "told"}     # كلام منقول يقوله الراوي: يُحسب حواراً ولا يُعطى صوتاً مستقلاً
_ROLE = {f"{r['id']}_{n}": b[2] for r in REELS for n, b in enumerate(r["blocks"], 1) if len(b) > 2}
SPEAKERS = {k: v for k, v in _ROLE.items() if v not in NARRATED}

CAST = {
    "cave_elder": ("Alnilam", "the oldest of three men trapped in a dark cave: grave, controlled fear, giving them their only hope"),
    "cave_son": ("Orus", "a devoted son praying in the dark, humble, tender, tired"),
    "cave_second": ("Enceladus", "a repentant man praying with a trembling sincere voice"),
    "cave_boss": ("Algenib", "an honest employer praying, steady and hopeful"),
    "enemy": ("Fenrir", "a cunning desert chief calling up to a hilltop, falsely friendly"),
    "asim": ("Orus", "a fearless man surrounded by enemies, praying loudly to the sky with total certainty"),
    "companion": ("Algenib", "a betrayed man, furious and shocked"),
    "youth": ("Enceladus", "a young adult man, hurried and a little afraid, answering respectfully"),
    "usayd": ("Sadaltager", "a man remembering the strangest night of his life, hushed awe, breath held"),
    "liar": ("Fenrir", "a sinister false claimant, slow and threatening"),
    "abumuslim": ("Orus", "a calm unbreakable believer; short firm answers; later humble and shy"),
    "adviser": ("Enceladus", "a frightened adviser whispering urgently"),
    "umar": ("Algenib", "a mighty deep-voiced man, searching and intense; at the end overwhelmed with tears of joy"),
    "ghawrath": ("Fenrir", "a rough desert warrior: threatening and arrogant with the sword; pleading when he loses it; amazed and honest at the very end"),
}
CAST_DIRECTOR = ("# AUDIO PROFILE: {who}.\n## THE SCENE: one line of dialogue inside a gripping true story.\n"
                 "### DIRECTOR'S NOTES\nStyle: real human acting, natural and restrained, spoken by an adult man, never chanted, never sung, no exaggeration.\n"
                 "Language: clear classical Arabic (fusha), exactly as voweled.\nSay the line ONCE only. Read ONLY the transcript below. Do not read these notes aloud.")

q.HERE, q.SLUG, q.REELS = HERE, "lahza1", REELS
q.TOPIC = "لحظات لا تُصدَّق"
q.PLAYLIST = dict(title="لحظات لا تُصدَّق", privacy="private",
                  description="خطر لا مخرج منه، ثم يأتي الفرج من حيث لا يُنتظر. قصص حقيقية بمصادرها، وكل ريل قصة كاملة وحده.")
q.FB_TITLE = "ريلز لحظات لا تُصدَّق: الدفعة الأولى (7)"
q.FB_NAMES = ["alsakhra-walghar", "alzanabir-alharisa", "aljamal-albaki", "alfaras-walquran", "alwishah-alahmar", "alnar-allati-lam-tadurrah", "man-yamnauka-minni"]
q.PERIOD = {r["id"]: r["period"] for r in REELS}
q.MODERN = set()
q.CREATED = "2026-12-26T07:30Z"
_N = sum(len(r["images"]) for r in REELS)
q.CODEX_RULES = "\n".join([
    f"أمر واحد كامل لسبعة ريلز عمودية: {_N} صورة، ولا بطاقات ولا مصغّرات فيه، فالكتابة تُركَّب في المصنع.",
    "المستوى المطلوب أعلى من كل ما سبق: لقطة من فيلم ملحمي ضخم الميزانية. كل صورة لحظة من حدث يجري، لا منظر ساكن. وضوء واحد قوي الاتجاه، وعمق بطبقات، وتباين واضح على شاشة هاتف صغيرة.",
    "كل صورة عمودية 9:16 تملأ الإطار بلا حواف. ولّدها بالمقاس الأصلي للأداة 941×1672 (أو أقرب مقاس 9:16 تتيحه) واحفظها بلا تكبير في مسار deliver، ولا تكتب في images/: المصنع يكبّرها ×2.",
    "الصور u01a وu02a وu02b وu03a وu04a وu05a وu05b وu06a وu07a وu07b هي الثواني الأولى من الريلز، وهي الأهم. ولّد لكل منها أربع نسخ على الأقل واحفظ الأقوى والأوضح.",
    "⛔ لا يظهر النبي ﷺ ولا ملَك في أي صورة بأي هيئة: لا شخص ولا ظل ولا يد ولا هيئة في الضوء أو السحاب. الصور u03c وu03d وu03e وu04h وu04i وu04j وu05j وu07c وu07d وu07g وu07i خالية من أي إنسان تماماً. وفي u04 لا يُرى مصدر الضوء أبداً، بل أثره على الأرض والجدران.",
    "لا وجه ظاهر لأي إنسان: من الظهر تماماً والرأس مستقيم فلا يظهر خد ولا لحية، أو اليدان وحدهما، أو وجه في ظل كامل حيث ذُكر ذلك.",
    "لا امرأة ولا طفل ولا ما يوهمهما في أي صورة. قصة u05 عن امرأة لا تُصوَّر: وسط الحلقة في u05a محجوب بظهور الرجال ولا يُرى فيه أحد. والرجل يُعرف من ظهره بعمامة ملفوفة تظهر الأذنين والعنق، لا بقماش منسدل. والثياب واسعة لا تصف الجسد.",
    "ثبّت لباس كل شخصية في كل صورها: عاصم أبيض وعباءة كحلية، وصاحب الجمل أخضر فاتح، والقارئ رمادي فاتح، وأبو مسلم أبيض بسيط، والمدّعي أسود وذهبي، والطويل عباءة بنية مرقّعة، وصاحب السيف صوف مخطط أسود وبني وعمامة بنية.",
    "الحيوان نفسه في كل صور ريله: الجمل البني في u03، والفرس الداكنة في u04، والحدأة البنية في u05. والوشاح في u05 واحد: جلد أحمر قانٍ بسيور مخيطة. والصخرة في u01 واحدة.",
    "السيف في u07 مستقيم بسيط بلا نقش: لا يصيب أحداً ولا يُصوَّب إلى إنسان ولا إلى المشاهد. والنار في u06 لا يحترق فيها أحد: الرجل في فسحة وسطها سليم لا تمسه، وثوبه نظيف. ولا أحد يُلدغ في u02 ولا جثة ولا جريح.",
    "المشاهد الليلية في u01 وu04 وu06 مضاءة بما يكفي لتُقرأ على هاتف في النهار. والحيوانات سليمة بتشريح طبيعي غير متألمة.",
    "لا كتابة ولا أرقام ولا شعارات ولا نقوش، ولا نقش على العملات. ولا صلبان ولا ما يشبهها: انتبه لأعمدة السقف والأوتاد ومقبض السيف: واقيه قصير منحنٍ لا يشبه صليباً. ولا دم ولا آلات موسيقية ولا أدوات حديثة.",
    "الثلث الأسفل هادئ قليل التفاصيل لأن الكتابة تُركَّب فوقه، والعنصر الرئيس في الثلث الأوسط.",
    "افحص كل صورة بعينك على accept قبل تسليمها، وأعد المخالف حتى ثلاث محاولات، ثم غيّر الزاوية.",
])

ACCENT = {w: 1 for w in """
الصخرة الغار باب ضوء تدعوا اللبن الفجر تحركت معصية تركها فافرج أضيق واحد أجره الأموال كله فخرجوا ستدعو
الزنابير تحرسه عاصم رام العهد ينزل نبيك الشهادة فربطوهم الغدر موته حارس الظلة شيء حفظه
يبكي الدموع يشكو ظلمه بستانا حن عيناه يسمعه فسكت الجمل الأنصار لي تتقي عرف شكا تجيعه بالعمل شكواه ظلم
القرآن اضطربت سكنت يحركها أسيد الليل يحيى فجالت فقمت السماء السرج كالمصابيح غابت الملائكة لأصبحت يستمع
بالسرقة براءتها أعتقوها أحمر فاتهموني يصدقها بريئة يشهد كربي جارح الوشاح لحما فأسلمت أعاجيب ظلما الحقيقة
نار تضره أخفى كذبا نعم أسمع طرح أفسدها عمر الكذاب ثوب أنا هو وبكى الخليل نفسه
السيف وحده يمنعك شجرة سيفه وناموا فتسلل تخافني لا الله فسقط آخذ العفو أقاتلك سبيله الناس
""".split()}

# وقفة بالثواني بعد كتل الذروة: تبقى الصورة والمؤثر بلا كلام (سبب إطالة الريل فوق الدقيقة دون حشو).
BREATH = dict(u01_1=.6, u01_6=.8, u01_9=.6, u01_10=.7, u01_14=.9,
              u02_1=.6, u02_2=.5, u02_7=.8, u02_8=.7, u02_12=.8, u02_13=1.0, u02_14=.7,
              u03_1=.9, u03_2=.5, u03_4=1.0, u03_6=1.0, u03_9=.5, u03_10=.7, u03_12=.9, u03_14=.7,
              u04_1=.7, u04_2=.6, u04_5=.6, u04_8=1.1, u04_9=.6, u04_10=.9, u04_12=.8,
              u05_1=.7, u05_6=.9, u05_7=.5, u05_9=1.0, u05_10=.6, u05_13=.6,
              u06_1=.6, u06_7=.8, u06_8=1.0, u06_12=.5, u06_14=.5, u06_16=.7,
              u07_1=.6, u07_2=.8, u07_5=.6, u07_6=.6, u07_7=.5, u07_8=.8, u07_9=1.0, u07_10=1.1, u07_11=.8, u07_15=.7)


def finish():
    """الكلمات الملوّنة، وأصوات الشخصيات، والكلام المنقول، وبطاقة القصة، والصور التي فيها إنسان، ومحاولتان لكل جملة."""
    strip = lambda t: re.sub(r"[^\u0621-\u063a\u0641-\u064a ]", "", t)  # noqa: E731
    load = lambda p: json.loads(p.read_text(encoding="utf-8"))  # noqa: E731
    save = lambda p, d: p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")  # noqa: E731
    cast = lambda i: dict(voice=CAST[SPEAKERS[i]][0], director=CAST_DIRECTOR.format(who=CAST[SPEAKERS[i]][1]))  # noqa: E731
    for n in ("codex_job.json", "queue_items.json"):        # القوس والسيف جزء من القصة هنا، فلا يتناقض الوصف
        text = (HERE / n).read_text(encoding="utf-8").split("\n")
        text = [t.replace("no weapons", "nobody aiming at the viewer") if re.search(r"\b(bow|archers|sword)\b", t) else t for t in text]
        (HERE / n).write_text("\n".join(text), encoding="utf-8")
    blocks = load(HERE / "blocks.json")
    for b in blocks:
        b["accent"] = [w for c in b["caption"] for w in c.split() if strip(w) in ACCENT]
        if b["id"] in BREATH:
            b["breath"] = BREATH[b["id"]]
        if b["id"] in SPEAKERS:
            b.update(voice=cast(b["id"])["voice"], speaker=SPEAKERS[b["id"]])
        elif b["id"] in _ROLE:
            b.update(role="N", quoted=True)
    save(HERE / "blocks.json", blocks)
    save(HERE / "reels.json", [dict(r, punch=True, story=STORY[r["id"]]) for r in load(HERE / "reels.json")])
    human = re.compile(r"\b(man|men|hands?|arms?|wrists?|labourer|silhouettes|feet)\b")
    figures = [f"{r['id']}{k}" for r in REELS for k, (p, _) in r["images"].items() if human.search(re.sub(r"\bno (hand|person)\b.*?(?=[,.]|$)", "", p))]
    save(HERE / "figures.json", dict(note="كل صورة يظهر فيها إنسان أو يده: لا تُعرض مع كتابة فيها «ﷺ»", figures=figures))
    path = q.ROOT / "ops" / "voice" / "lahza1.json"
    base = [v for vs in load(path)["variants"].values() for v in vs]
    save(path, dict(slug="lahza1", variants={"t" + k: [dict(v, id=v["id"] + k, **(cast(v["id"]) if v["id"] in SPEAKERS else {})) for v in base] for k in "ab"}))
    subprocess.run([sys.executable, str(q.ROOT / "tools" / "reel_story_gate.py"), str(HERE)], check=True)


# بطاقة القصة لكل ريل (tools/reel_story_gate.py)
STORY = {
 "u01": dict(hero="ثلاثة رجال في غار", wants="الخروج قبل الهلاك", question="كيف تتحرك صخرة لا يحركها أحد؟", answer="u01_14", share="u01_15"),
 "u02": dict(hero="عاصم بن ثابت رضي الله عنه", wants="ألا يقع في يد أعدائه", question="من الذي تحرسه الزنابير؟ ومن أرسلها؟", answer="u02_13", share="u02_15"),
 "u03": dict(hero="جمل مظلوم", wants="من يسمع شكواه", question="من ظلمه؟ وبمَ اشتكى؟", answer="u03_12", share="u03_15"),
 "u04": dict(hero="أسيد بن حضير رضي الله عنه", wants="أن يحمي ابنه ويفهم ما يحدث", question="ما الذي يحرك الفرس كلما قرأ؟", answer="u04_12", share="u04_14"),
 "u05": dict(hero="امرأة متهمة ظلماً", wants="أن تظهر براءتها", question="من يشهد لها؟ وكيف ضاع الوشاح؟", answer="u05_11", share="u05_14"),
 "u06": dict(hero="أبو مسلم الخولاني رحمه الله", wants="أن يثبت ولا يُمدح", question="من هو؟ ولماذا أخفى أنه هو؟", answer="u06_15", share="u06_18"),
 "u07": dict(hero="النبي ﷺ أمام عدو يحمل السيف", wants="من يمنعه من عدوه؟", question="ماذا يحدث للعدو في النهاية؟", answer="u07_15", share="u07_17"),
}

if __name__ == "__main__":
    q.main()
    finish()
