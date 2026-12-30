# -*- coding: utf-8 -*-
"""ثلاثة ريلز لفيسبوك من سلسلة «عجائب من تاريخ المسلمين» (طلب المالك 2026-12-30: قوية قدر المستطاع، وتحريك جروك للضرورة وحدها).

سبب الاختيار في README.md. القالب ops/research/qisar/build.py. حقل WHY يسمّي ما يحتاج جروك ولماذا، وما ليس فيه صورة بحركة مجانية.
    python3 ops/research/ajaib5/build.py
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

BACK = "seen from directly behind with his head straight"
CREW = "sailors in short dark wool tunics, hoods down, plain leather caps, all seen from directly behind"
CAPTAIN = f"a broad-shouldered sailor captain in a dark red wool tunic and a plain brown leather cap, {BACK}"
SHIP = "a large round-hulled medieval wooden merchant ship with one tall mast and one huge plain cream sail without any mark"
SCHOLAR = f"a lean dignified man in a wide plain off-white wool robe and a white tightly wound turban that leaves his ears and neck visible, {BACK}"
LEADER = f"a tall commander in a wide dark green cloak and a white tightly wound turban that leaves his ears and neck visible, {BACK}"
MEN = "men in plain wide sand-coloured robes and tightly wound turbans that leave ears and neck visible, all seen from directly behind"
LION = "one huge healthy male lion with a dark full mane"

SEA = ("Period details: eastern Mediterranean, year 1190, medieval wooden ships with plain sails, rope and wood, a walled stone harbour city where asked; "
       "every sail and flag is completely blank, masts and yards never read as a cross because the sail is always set or furled on a slanted yard, no modern objects. ")
EGYPT = "Period details: Egypt around the year 880, plain stone and mudbrick walls, sand, oil lamps and torches, no pharaonic monuments, no minarets, no modern objects. "
VALLEY = "Period details: North Africa around the year 670, a wild green valley of dense trees and tall reeds between dry hills, no buildings unless mentioned, no banners, no modern objects. "

# كل كتلة: النص، صورها، وصاحب الصوت إن كان كلاماً منقولاً.
REELS = [
 dict(id="e01", event="سفينة بيروت إلى عكا", structure=["حمولة غريبة", "تنكر", "مدينة جائعة", "طوق بحري", "مؤونة", "اقتحام", "استجواب", "حبس الأنفاس", "سؤال ماكر", "جواب", "خديعة", "مصادفة", "انطلاق", "دخول", "عبرة"], period=SEA,
  title="سفينة للمسلمين على ظهرها خنازير! ما السر؟",
  blocks=[("سَفِينَةٌ لِلْمُسْلِمِينَ،| وَعَلَى ظَهْرِهَا خَنَازِيرُ!", ["a"]),
          ("حَلَقَ رِجَالُهَا لِحَاهُمْ،| وَلَبِسُوا ثِيَابَ عَدُوِّهِمْ!| فَمَاذَا يُدَبِّرُونَ؟", ["b"]),
          ("كَانَتْ عَكَّا مُحَاصَرَةً،| أَيَّامَ صَلَاحِ الدِّينِ رَحِمَهُ اللهُ،| وَأَهْلُهَا يَنْتَظِرُونَ الطَّعَامَ!", ["c"]),
          ("وَسُفُنُ العَدُوِّ حَوْلَهَا،| لَا تَتْرُكُ مَرْكَبًا يَمُرُّ!", ["d"]),
          ("فَمَلَأُوا سَفِينَةً فِي بَيْرُوتَ| بِالقَمْحِ وَالجُبْنِ وَالغَنَمِ!", ["e"]),
          ("ثُمَّ دَخَلُوا بِهَا| بَيْنَ سُفُنِ العَدُوِّ!", ["f"]),
          ("فَاعْتَرَضُوهُمْ وَقَالُوا:| نَرَاكُمْ| قَاصِدِينَ البَلَدَ!", ["g"], "told"),
          ("كَلِمَةٌ وَاحِدَةٌ خَاطِئَةٌ،| وَيَنْكَشِفُ كُلُّ شَيْءٍ!", ["h"]),
          ("فَقَالَ المُسْلِمُونَ:| أَوَلَمْ تَكُونُوا| قَدْ أَخَذْتُمُ البَلَدَ؟", ["h"], "told"),
          ("قَالُوا:| لَمْ نَأْخُذِ البَلَدَ بَعْدُ!", ["g"], "told"),
          ("قَالَ المُسْلِمُونَ:| إِذَنْ نَرْجِعُ إِلَى العَسْكَرِ!| وَوَرَاءَنَا سَفِينَةٌ أُخْرَى،| فَأَنْذِرُوهُمْ!", ["h"], "told"),
          ("فَالْتَفَتُوا،| فَإِذَا سَفِينَةٌ حَقًّا!| لَكِنَّهَا سَفِينَةُ العَدُوِّ نَفْسِهِ!", ["i"]),
          ("فَأَسْرَعُوا يُنْذِرُونَهَا،| وَتَرَكُوا الطَّرِيقَ مَفْتُوحًا!", ["j"]),
          ("وَاسْتَقَامَتِ الرِّيحُ،| فَدَخَلَتِ السَّفِينَةُ| مِينَاءَ عَكَّا!", ["k"]),
          ("مَدِينَةٌ جَائِعَةٌ| أَطْعَمَتْهَا حِيلَةٌ وَاحِدَةٌ!", ["l"])],
  images=dict(
   a=(f"Striking and strange: the deck of {SHIP} at sea in hard morning light, five large pink and dark pigs standing in the foreground on wet planks among coiled ropes and barrels, big waves beyond the rail, the animals healthy and calm, no person.", "free"),
   b=("Close view inside a dim ship's cabin: two weathered hands holding a small plain razor over a wooden bowl of water, dark hair clippings floating in the water, a folded dark foreign tunic and a leather cap lying beside it, one oil lamp swaying, faces out of frame.", "free"),
   c=("High wide view at dawn: a walled stone harbour city on a point of land, smoke of cooking fires almost none, a single empty upturned grain basket and an empty wooden bowl on the rampart in the foreground, the city hungry and silent, no person.", "free"),
   d=("Epic aerial view of a half circle of dozens of dark medieval warships with blank furled sails closing the sea around a walled stone harbour city, no gap between them, stormy light, no person readable.", "free"),
   e=("Inside a ship's hold: mountains of bulging grain sacks, one torn open and spilling golden wheat into a shaft of light, round white cheeses in baskets, three sheep looking up, warm light, no person.", "free"),
   f=(f"Tense low view across dark water: {SHIP} sailing alone straight into a narrow lane between two rows of huge dark enemy warships, towering hulls on both sides, tiny figures on the decks, dramatic sky.", "free"),
   g=(f"A fast dark patrol galley cutting across the bow with raised oars, a line of {CREW}, standing at its rail with one arm raised in a command to stop toward the merchant ship ahead, white spray, no weapon pointed at anyone.", "free"),
   h=(f"{CAPTAIN}, standing at the rail of the merchant ship with one open hand raised in a calm friendly greeting, while his other hand behind his back grips a rope so hard the knuckles are white, the dark patrol galley very close below him.", "free"),
   i=(f"Looking back over the wooden stern rail of the merchant ship: far away on the bright horizon another separate ship with one plain grey sail coming out of the haze, foam wake leading the eye to it, no person.", "free"),
   j=("Several dark patrol galleys seen from behind rowing away fast toward the distant grey sail on the horizon, oars in perfect rhythm, long white wakes, leaving a wide open stretch of empty calm water in the foreground, no readable person.", "free"),
   k=(f"Triumphant: {SHIP} under a huge wind-filled sail racing through white water into the open stone gate of a walled harbour, spray flying high, golden sun behind the sail, tiny crowds of men on the walls raising their arms, seen from behind.", "grok"),
   l=("Close view at warm sunset: two open hands in wide wool sleeves full of golden wheat grains, grains falling between the fingers, the safe harbour with the resting ship softly blurred beyond, faces out of frame.", "free")),
  desc="عكا محاصرة وأهلها ينتظرون الطعام، وسفن العدو تسد البحر. فدخل رجال من بيروت بين سفن العدو نفسها متنكرين! فماذا قالوا لهم؟\nمن سلسلة «عجائب من تاريخ المسلمين»: قصص نادرة بمصادرها.",
  sources=["النوادر السلطانية والمحاسن اليوسفية للقاضي ابن شداد رحمه الله (ص 206)، وهو معاصر للحصار: «ذكر الحيلة وإدخال عكا بطسة». فيه التنكر والخنازير والحوار ودخول الميناء، في العشر الأواخر من رجب سنة 586 هـ. الدرجة: خبر تاريخي من معاصر للحدث.",
           "الحوار من لفظ الكتاب، واختُصر آخره وبُسّطت ألفاظه: «نرد القلوع إلى العسكر» صارت «نرجع إلى العسكر». والبطسة: سفينة كبيرة.",
           "الصور تخيّل للأجواء، والحوار منقول بصوت الراوي."],
  tags=["عكا", "حصار عكا", "عجائب من تاريخ المسلمين", "قصص تاريخية"]),

 dict(id="e02", event="بنان الحمال والسبع", structure=["مواجهة", "لغز أعجب", "العالم", "كلمة حق", "الحكم", "الاقتراب", "الشم", "السلامة", "السؤال", "تخمين", "الجواب", "شرحه", "المفارقة", "سؤال القلب"], period=EGYPT,
  title="ألقوه أمام أسد فشمه وتركه! فبماذا كان يفكر؟",
  blocks=[("أَلْقَوْهُ أَمَامَ أَسَدٍ،| فَشَمَّهُ الأَسَدُ| وَلَمْ يُؤْذِهِ!", ["a"]),
          ("وَأَعْجَبُ مِنْ هَذَا:| مَا كَانَ يُفَكِّرُ فِيهِ| تِلْكَ اللَّحْظَةَ!", ["b"]),
          ("إِنَّهُ بُنَانٌ رَحِمَهُ اللهُ،| عَالِمٌ زَاهِدٌ| عَاشَ فِي مِصْرَ!", ["c"]),
          ("وَقَفَ أَمَامَ حَاكِمِهَا،| وَأَمَرَهُ بِالمَعْرُوفِ!", ["d"]),
          ("فَغَضِبَ الحَاكِمُ،| وَأَمَرَ أَنْ يُلْقَى| بَيْنَ يَدَيِ السَّبُعِ!", ["e"]),
          ("رَجُلٌ وَحْدَهُ بِلَا سِلَاحٍ!| وَأَسَدٌ يَقْتَرِبُ!", ["f"]),
          ("اقْتَرَبَ مِنْهُ،| وَجَعَلَ يَشُمُّهُ!", ["g"]),
          ("يَشُمُّهُ،| وَلَا يَضُرُّهُ!", ["a"]),
          ("فَلَمَّا أَخْرَجُوهُ| سَأَلُوهُ:", ["h"]),
          ("مَا الَّذِي كَانَ فِي قَلْبِكَ| حِينَ شَمَّكَ السَّبُعُ؟", ["h"], "told"),
          ("أَكَانَ خَائِفًا؟| أَمْ كَانَ يُوَدِّعُ الدُّنْيَا؟", ["b"]),
          ("قَالَ: كُنْتُ أَتَفَكَّرُ| فِي اخْتِلَافِ النَّاسِ| فِي سُؤْرِ السِّبَاعِ وَلُعَابِهَا!", ["i"], "told"),
          ("يَعْنِي:| لُعَابُ الأَسَدِ،| أَطَاهِرٌ أَمْ نَجِسٌ؟", ["j"]),
          ("الأَسَدُ يَشُمُّهُ،| وَهُوَ يُفَكِّرُ| فِي الفِقْهِ!", ["g"]),
          ("إِذَا امْتَلَأَ القَلْبُ بِاللهِ،| فَأَيْنَ يَدْخُلُ الخَوْفُ؟", ["k"])],
  images=dict(
   a=(f"Breathtaking stillness: {SCHOLAR}, sitting on the sand of a round high-walled stone pit, and {LION} standing directly in front of him with its great head lowered to his shoulder, sniffing his sleeve, mouth closed, golden dust in one hard shaft of sun, the man completely calm and unhurt.", "grok"),
   b=(f"Extreme close view of {LION.replace('one huge healthy', 'a')}'s face filling the frame, closed mouth, wet nose, amber eyes looking down at a fold of off-white wool cloth at the lower edge, warm light, calm and mighty, no person visible.", "free"),
   c=(f"{SCHOLAR}, sitting alone on a reed mat in a bare stone room at night with one small oil lamp and a plain water jug, a high window full of stars, simplicity and dignity.", "free"),
   d=(f"{SCHOLAR}, standing alone and upright in the middle of a huge lamplit stone hall before a raised empty-looking dark throne platform whose occupant is hidden in complete shadow, rows of guards in dark cloaks seen from behind on both sides, one small man against great power.", "free"),
   e=("Heavy iron-barred wooden gate of a stone pit being raised by thick chains, darkness beyond it, and in the darkness only two glowing amber lion eyes, dust falling, no person.", "free"),
   f=(f"Low wide view from behind {SCHOLAR}, sitting motionless and small on the sand of a round stone pit, while {LION} walks slowly toward him from the far gate through dust and light, mouth closed, tension.", "grok"),
   g=(f"Side view close: {LION} with its nose almost touching a wide off-white wool sleeve and a relaxed open hand resting on a knee, breath stirring the wool, mouth closed, the man's head out of frame, no injury, gentle golden light.", "free"),
   h=(f"Outside the open pit gate in bright sun: {SCHOLAR}, walking out unharmed, and a crowd of {MEN}, closing around him with raised open hands of amazement, all backs to the camera.", "free"),
   i=(f"{SCHOLAR}, sitting quietly on a stone step in warm evening light, one finger raised thoughtfully, a half circle of {MEN}, sitting in front of the camera listening to him.", "free"),
   j=("Still life in lamplight: a plain wooden bowl of clear water on sand with fresh huge lion paw prints leading up to it and away from it, ripples still moving on the water, no animal, no person.", "free"),
   k=(f"{SCHOLAR}, walking alone into an immense quiet sunrise over desert sand, his long shadow behind him, and beside his footprints a line of lion paw prints turning peacefully away, vast sky.", "free")),
  desc="أمر الحاكمَ بالمعروف فألقاه أمام أسد. اقترب الأسد وشمّه ولم يؤذه! ثم سألوه: ما الذي كان في قلبك؟ فكان جوابه أعجب من الأسد.\nمن سلسلة «عجائب من تاريخ المسلمين»: قصص نادرة بمصادرها.",
  sources=["حلية الأولياء للحافظ أبي نعيم رحمه الله (10/324)، بإسناده إلى الإمام الروذباري رحمه الله: السؤال والجواب. الدرجة: خبر تاريخي مسند.",
           "تاريخ بغداد للخطيب البغدادي رحمه الله (7/591)، وسير أعلام النبلاء للإمام الذهبي رحمه الله (14/489) ومنه لفظ الجواب، في ترجمة أبي الحسن بنان بن محمد الحمّال رحمه الله. الدرجة: الخبر نفسه.",
           "«السبع» في الخبر صُوّر هنا أسداً. والسؤر: ما يبقى في الإناء بعد الشرب. والحوار منقول بصوت الراوي."],
  tags=["بنان الحمال", "قصص العلماء", "عجائب من تاريخ المسلمين", "الأسد"]),

 dict(id="e03", event="نداء عقبة في وادي القيروان", structure=["خروج الوحوش", "سؤالان", "الحلم بمدينة", "الوادي المخيف", "الاعتراض", "الدعاء", "رأس الوادي", "النداء", "تعجب", "الترقب", "الحيات", "الذئب", "السباع", "الرحمة", "خلو الوادي", "المدينة", "البداية"], period=VALLEY,
  title="نادى الوحوش فخرجت تحمل صغارها! من هو؟",
  blocks=[("نَادَى الوُحُوشَ،| فَخَرَجَتْ مِنَ الوَادِي| تَحْمِلُ صِغَارَهَا!", ["a"]),
          ("مَنْ هُوَ؟| وَلِمَاذَا نَادَاهَا؟", ["b"]),
          ("إِنَّهُ عُقْبَةُ بْنُ نَافِعٍ رَضِيَ اللهُ عَنْهُ!| أَرَادَ أَنْ يَبْنِيَ مَدِينَةً| فِي إِفْرِيقِيَّةَ!", ["c"]),
          ("فَاخْتَارَ وَادِيًا مُخِيفًا،| كُلُّهُ شَجَرٌ| وَسِبَاعٌ وَحَيَّاتٌ!", ["d"]),
          ("فَقَالَ جُنُودُهُ:| نَحْنُ نَخَافُ| مِنَ السِّبَاعِ وَالحَيَّاتِ!", ["e"], "told"),
          ("فَدَعَا اللهَ،| وَأَصْحَابُهُ يُؤَمِّنُونَ!", ["f"]),
          ("ثُمَّ وَقَفَ| عَلَى رَأْسِ الوَادِي،| وَنَادَى:", ["g"]),
          ("يَا أَهْلَ الوَادِي!| ارْتَحِلُوا رَحِمَكُمُ اللهُ،| فَإِنَّا نَازِلُونَ!", ["g"], "told"),
          ("وَلَيْسَ فِي الوَادِي| إِنْسَانٌ وَاحِدٌ!", ["d"]),
          ("نَادَى ثَلَاثَ مَرَّاتٍ!| ثُمَّ حَدَثَ| مَا لَمْ يَتَوَقَّعُوهُ!", ["h"]),
          ("خَرَجَتِ الحَيَّاتُ تَنْسَابُ!", ["i"]),
          ("وَخَرَجَ الذِّئْبُ| يَحْمِلُ جِرْوَهُ!", ["j"]),
          ("وَخَرَجَتِ السِّبَاعُ| تَحْمِلُ أَشْبَالَهَا!", ["a"]),
          ("فَقَالَ لِجُنُودِهِ:| كُفُّوا عَنْهُمْ| حَتَّى يَرْحَلُوا عَنْهَا!", ["k"], "told"),
          ("وَقَفُوا يَنْظُرُونَ| حَتَّى خَلَا الوَادِي!", ["l"]),
          ("وَهُنَاكَ| بُنِيَتْ مَدِينَةُ القَيْرَوَانِ!", ["m"]),
          ("وَهِيَ قَائِمَةٌ إِلَى اليَوْمِ!| مَدِينَةٌ بَدَأَتْ بِدُعَاءٍ!", ["n"])],
  images=dict(
   a=("Majestic and unbelievable: a lioness walking out of a dark dense forest edge straight toward the camera carrying one small cub gently by the scruff in her mouth, a huge maned lion walking beside her, two more lions behind them among the trees, golden dawn dust, animals calm and healthy, correct anatomy, no person.", "grok"),
   b=(f"{LEADER}, standing alone on a high rock at dawn above an endless misty dark-green forested valley, cloak lifted by the wind, small against the immense landscape.", "free"),
   c=(f"{LEADER}, standing on a dry hill and pointing with a straight wooden staff toward a wide empty land, behind him ranks of thousands of horsemen in plain robes seen from directly behind, long morning shadows.", "free"),
   d=("A dark frightening valley of tangled ancient trees and tall reeds in blue mist, several pairs of amber animal eyes shining between the trunks, a large snake coiled on a low branch in the foreground, deep shadow, no person.", "free"),
   e=(f"A line of {MEN}, standing at the edge of the dark forest and stepping back, one of them with an open palm held up in warning, horses pulling at their reins, eyes glowing far inside the trees.", "free"),
   f=(f"{LEADER}, with both open palms raised to a bright breaking sky, behind him rows of {MEN}, also with raised open palms, first sun rays over the hills.", "free"),
   g=(f"Heroic low angle: {LEADER}, standing at the very edge of a cliff above the misty forest valley, one arm stretched wide over it as he calls out, cloak streaming, his voice almost visible as birds burst up from the trees far below.", "free"),
   h=(f"Total silence: hundreds of {MEN}, standing frozen in a long line on the ridge staring down at the forest edge, mist drifting, nothing moving yet, enormous tension.", "free"),
   i=("Ground-level view: many different snakes gliding together out of the reeds over pale sand in one direction away from the trees, long curved tracks behind them, early sun, not aggressive, no person.", "free"),
   j=("Close full-body view: a grey wolf trotting out of the misty reeds carrying one tiny pup gently by the scruff in its mouth, ears back, wet grass, golden backlight, healthy animal, correct anatomy, no person.", "grok"),
   k=(f"{LEADER}, holding one arm straight out sideways like a barrier in front of a row of {MEN}, whose hands rest at their sides, while far below a family of lions walks peacefully away across the plain.", "free"),
   l=("The same wide valley under a high white sun, now completely empty and quiet, countless animal tracks fanning out from the trees across the sand toward the far hills, no animal and no person.", "free"),
   m=("The first low mudbrick walls of a new city rising in a cleared green valley, wooden scaffolding, stacks of bricks, tiny workers in plain robes seen from behind, warm hopeful morning light.", "free"),
   n=("Wide aerial view at golden hour of an old pale-stone North African walled city with thousands of flat white roofs and long ancient ramparts, birds over it, peaceful and eternal, no minaret in close view, no readable person.", "free")),
  desc="أراد أن يبني مدينة في وادٍ تسكنه السباع والحيات، فوقف على رأسه ونادى أهله: ارتحلوا رحمكم الله! فماذا رأى الناس؟ قصة عقبة بن نافع رضي الله عنه.\nمن سلسلة «عجائب من تاريخ المسلمين»: قصص نادرة بمصادرها.",
  sources=["فتوح مصر والمغرب للمؤرخ ابن عبد الحكم رحمه الله (ص 223-224)، ومن طريق الإمام الليث بن سعد رحمه الله: نص النداء وخروج الحيات والدواب والناس ينظرون. الدرجة: خبر تاريخي، وإسناد الليث منقطع.",
           "تاريخ الرسل والملوك للإمام الطبري رحمه الله (5/240)، والكامل في التاريخ لابن الأثير رحمه الله (3/62-63): «حتى إن السباع كانت تحمل أولادها». الدرجة: خبر تاريخي مشهور.",
           "البيان المغرب لابن عذاري رحمه الله (1/20): خوف الجند، والدعاء، والذئب يحمل جروه، و«كفوا عنهم حتى يرحلوا عنها». الدرجة: خبر تاريخي.",
           "الصور تخيّل للأجواء، والحوار منقول بصوت الراوي."],
  tags=["عقبة بن نافع رضي الله عنه", "القيروان", "عجائب من تاريخ المسلمين", "قصص تاريخية"]),
]

# جروك للضرورة وحدها (أمر المالك 2026-12-30): فعل ينطقه الراوي ولا يؤديه إلا جسد يتحرك. وما سواه صورة بحركة مجانية.
WHY = {
 "e01k": "«فدخلت السفينة الميناء»: ذروة القصة، والسفينة تشق الماء والشراع يمتلئ",
 "e02a": "«فشمّه الأسد»: أول ثانية في الريل وذروته، والفعل حركة رأس الأسد نفسه",
 "e02f": "«وأسد يقترب»: مشي الأسد هو الخطر كله",
 "e03a": "«تحمل صغارها»: أول ثانية في الريل وذروته، ومشي اللبؤة بشبلها",
 "e03j": "«الذئب يحمل جروه»: الفعل المنطوق مشي حيوان",
}

_ROLE = {f"{r['id']}_{n}": b[2] for r in REELS for n, b in enumerate(r["blocks"], 1) if len(b) > 2}
STORY = {
 "e01": dict(hero="بحّارة سفينة بيروت", wants="إيصال الطعام إلى مدينة محاصرة", question="ماذا يدبّرون؟ وهل تنطلي الحيلة؟", answer="e01_14", share="e01_15"),
 "e02": dict(hero="بنان الحمال رحمه الله", wants="أن يقول الحق ولا يخاف", question="بماذا كان يفكر والأسد يشمه؟", answer="e02_12", share="e02_15"),
 "e03": dict(hero="عقبة بن نافع رضي الله عنه", wants="أن يبني مدينة في وادٍ تسكنه السباع", question="لماذا نادى الوحوش؟ وماذا صار في الوادي؟", answer="e03_16", share="e03_17"),
}

ACCENT = set("""
خنازير لحاهم عدوهم عكا الطعام العدو يمر بيروت بالقمح البلد خاطئة شيء أخذتم بعد فأنذروهم سفينة نفسه مفتوحا الريح ميناء حيلة
أسد الأسد يؤذه يفكر بنان مصر بالمعروف السبع سلاح يقترب يشمه يضره سألوه قلبك خائفا الدنيا ولعابها لعاب نجس الفقه بالله الخوف
الوحوش صغارها هو ناداها عقبة مدينة سباع وحيات السباع الله ونادى الوادي نازلون واحد ثلاث يتوقعوه الحيات الذئب جروه أشبالها كفوا خلا القيروان اليوم بدعاء
""".split())

# وقفة بالثواني بعد كتل الذروة: تبقى الصورة والمؤثر بلا كلام.
BREATH = dict(e01_1=.8, e01_2=.6, e01_4=.6, e01_6=.8, e01_8=.8, e01_9=.8, e01_12=.8, e01_13=.5, e01_14=1.0,
              e02_1=1.0, e02_2=.6, e02_4=.6, e02_5=.7, e02_6=1.2, e02_7=1.2, e02_8=1.0, e02_10=.6, e02_11=.8, e02_12=.9, e02_13=.7, e02_14=.8,
              e03_1=.9, e03_4=.6, e03_6=.5, e03_8=1.0, e03_9=.5, e03_10=.9, e03_11=.6, e03_12=.6, e03_13=.9, e03_14=.5, e03_15=.6)

q.HERE, q.SLUG, q.REELS = HERE, "ajaib5", REELS
q.TOPIC = "عجائب من تاريخ المسلمين"
q.PLAYLIST = dict(title="عجائب من تاريخ المسلمين", privacy="private",
                  description="قصص نادرة وحوادث عجيبة من تاريخ المسلمين، كل واحدة كاملة في نحو دقيقة. المصادر ودرجاتها في وصف كل مقطع.")
q.FB_TITLE = "ريلز عجائب من تاريخ المسلمين: الدفعة الخامسة (3)"
q.FB_NAMES = ["safinat-bayrut", "bunan-walasad", "nida-alwuhush"]
q.PERIOD = {r["id"]: r["period"] for r in REELS}
q.MODERN = {"e03n"}
q.CREATED = "2026-12-30T06:30Z"
_N = sum(len(r["images"]) for r in REELS)
q.CODEX_RULES = "\n".join([
    f"أمر واحد كامل لثلاثة ريلز عمودية: {_N} صورة، ولا بطاقات ولا مصغّرات فيه، فالكتابة تُركَّب في المصنع.",
    "أكثر الصور ستبقى صوراً بحركة كاميرا، فلا فيديو يستر ضعفها: كل صورة لقطة من فيلم ملحمي ضخم الميزانية، فيها مقدمة ووسط وخلفية متباعدة بوضوح، وضوء واحد قوي الاتجاه، وتباين يُقرأ على هاتف صغير في النهار.",
    "كل صورة عمودية 9:16 تملأ الإطار بلا حواف. ولّدها بالمقاس الأصلي للأداة 941×1672 (أو أقرب مقاس 9:16 تتيحه) واحفظها بلا تكبير في مسار deliver، ولا تكتب في images/: المصنع يكبّرها ×2.",
    "الصور e01a وe02a وe03a هي الثواني الأولى من الريلز، وهي الأهم. ولّد لكل منها أربع نسخ على الأقل واحفظ الأقوى والأوضح.",
    "لا وجه ظاهر لأي إنسان: من الظهر تماماً والرأس مستقيم فلا يظهر خد ولا لحية، أو اليدان وحدهما. ولا امرأة ولا طفل ولا ما يوهمهما. والرجل المسلم يُعرف من ظهره بعمامة ملفوفة تظهر الأذنين والعنق، لا بقماش منسدل. والثياب واسعة لا تصف الجسد.",
    "ثبّت لباس كل شخصية في كل صورها: قبطان e01 سترة صوف حمراء داكنة وقلنسوة جلد بنية، والعالم في e02 ثوب صوف أبيض عاجي وعمامة بيضاء، والقائد في e03 عباءة خضراء داكنة وعمامة بيضاء.",
    "⛔ لا صليب ولا ما يشبهه في e01: الأشرعة والرايات بيضاء خالية، والعارضة مائلة دائماً أو يغطيها الشراع، فلا يتقاطع الصاري معها على هيئة صليب. راجع كل سفينة في الصورة، حتى البعيدة.",
    "السفينة نفسها في كل صور e01: هيكل خشبي مستدير وصارٍ واحد وشراع كبير واحد بلون الكريم. وسفن العدو داكنة. والأسد نفسه في كل صور e02: ذكر ضخم بلبدة داكنة.",
    "الحيوانات سليمة هادئة بتشريح طبيعي: أربع قوائم، وذيل واحد، وفم مغلق على الشبل أو الجرو برفق من جلد رقبته. لا هجوم ولا زئير على أحد ولا ألم ولا دم ولا جرح.",
    "المشاهد الليلية مضاءة بما يكفي لتُقرأ على هاتف في النهار. ولا كتابة ولا أرقام ولا شعارات ولا نقوش ولا آلات موسيقية ولا أدوات حديثة ولا أهرامات.",
    "الثلث الأسفل هادئ قليل التفاصيل لأن الكتابة تُركَّب فوقه، والعنصر الرئيس في الثلث الأوسط.",
    "افحص كل صورة بعينك على accept قبل تسليمها، وأعد المخالف حتى ثلاث محاولات، ثم غيّر الزاوية.",
])


DIRECTION = """Warm, deep, clear male Arabic storyteller telling one friend a true story that still amazes him.
{mood}
Hook: the first line lands with energy and surprise. Reported speech is acted lightly with a small change of tone, same voice.
Pace: medium and alive, never rushed, never sleepy. Leave about one full second of silence at every blank line.
Close dry studio sound: no echo, no reverb, no music. Clear classical Arabic exactly as voweled. Never chant, never sing, never whisper."""
MOOD = {"e01": "Mood: a daring trick at sea. Tension rises with every question from the enemy, then release and joy when the ship enters.",
        "e02": "Mood: hushed awe before a lion. Slow the tension while the lion approaches, then calm wonder and a light smile at the scholar's answer.",
        "e03": "Mood: mystery, then majesty. The call to the valley is loud, noble and merciful. Growing wonder as each animal comes out."}


# لقطة قريبة مقصوصة من صورة ظاهرة قبلها أو بعدها (motion.py يقصّها): تشديد في موضع الحبس والنداء بدل إطالة الصورة نفسها.
CLOSE = {"e01_8": "e01m", "e03_8": "e03o"}
MORE = {"e01_14": "e01n"}     # لقطة ثانية في الجملة نفسها: المستبشرون على البرج (مقطع جروك ظهر فيه قارب حديث بعد ثانيته الثالثة)


def voice_sheet(blocks):
    """ورقة لوكيل المتصفح: ملف واحد لكل ريل، بالنموذج والصوت المقفولين في ops/locks.json."""
    lk = json.loads((q.ROOT / "ops" / "locks.json").read_text(encoding="utf-8"))
    out = [f"# ورقة الصوت: ثلاثة ريلز\n\nالنموذج `{lk['tts_model']}` والصوت `{lk['narrator_voice']}`. ثلاثة ملفات، ملف لكل ريل.\n"]
    for r in REELS:
        lines = [b["text"] for b in blocks if b["id"].startswith(r["id"] + "_")]
        out.append(f"## {r['id']}\n\nاسم الملف: `{r['id']}.wav` · عدد الجمل: {len(lines)}\n\nتوجيه الأداء (خانة التعليمات):\n\n```text\n"
                   + DIRECTION.format(mood=MOOD[r["id"]]) + "\n```\n\nالنص (خانة الكلام):\n\n```text\n" + "\n\n".join(lines) + "\n```\n")
    return "\n".join(out)


def finish():
    """الكلمات الملوّنة، وبطاقة القصة، والصور التي فيها إنسان، وورقة الصوت، ثم حراس النص."""
    strip = lambda t: re.sub(r"[^\u0621-\u063a\u0641-\u064a ]", "", t)  # noqa: E731
    load = lambda p: json.loads(p.read_text(encoding="utf-8"))  # noqa: E731
    save = lambda p, d: p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")  # noqa: E731
    assert {f"{r['id']}{k}" for r in REELS for k, (_, m) in r["images"].items() if m == "grok"} == set(WHY), "كل صورة لجروك لها سبب في WHY"
    blocks = load(HERE / "blocks.json")
    for b in blocks:
        b["accent"] = [w for c in b["caption"] for w in c.split() if strip(w) in ACCENT]
        if b["id"] in BREATH:
            b["breath"] = BREATH[b["id"]]
        if b["id"] in _ROLE:
            b.update(role="N", quoted=True)     # كلام منقول يقوله الراوي
        if b["id"] in CLOSE:
            b["imgs"] = [CLOSE[b["id"]]]
        if b["id"] in MORE and MORE[b["id"]] not in b["imgs"]:
            b["imgs"] = b["imgs"] + [MORE[b["id"]]]
    save(HERE / "blocks.json", blocks)
    save(HERE / "reels.json", [dict(r, imgs=r["imgs"] + [i for i in [*CLOSE.values(), *MORE.values()] if i[:3] == r["id"]], punch=True, story=STORY[r["id"]]) for r in load(HERE / "reels.json")])
    human = re.compile(r"\b(man|men|hands?|arms?|sailors?|commander|guards|workers|crowds?|figures)\b")
    save(HERE / "figures.json", dict(note="كل صورة يظهر فيها إنسان أو يده: لا تُعرض مع كتابة فيها «ﷺ»",
                                     figures=[f"{r['id']}{k}" for r in REELS for k, (p, _) in r["images"].items() if human.search(p)] + sorted([*CLOSE.values(), *MORE.values()])))
    (q.ROOT / "ops" / "voice" / "ajaib5.json").unlink()     # الصوت من استوديو جوجل بورقة voice_sheet: خوادم جيت هاب مقفلة منذ 2026-12-28
    (HERE / "voice_sheet.md").write_text(voice_sheet(blocks), encoding="utf-8")
    subprocess.run([sys.executable, str(q.ROOT / "tools" / "reel_story_gate.py"), str(HERE)], check=True)


if __name__ == "__main__":
    q.main()
    finish()
