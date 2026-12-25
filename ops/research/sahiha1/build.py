# -*- coding: utf-8 -*-
"""سلسلة «عجائب صحيحة»، الدفعة الأولى: ستة ريلز قصيرة لقناة الحكايات وصفحة فيسبوك (طلب المالك 2026-12-25).

القصص لنا لا منقولة من غيرنا، والمأخوذ من الناجحين أسباب نجاحهم فقط (README.md وtools/reel_story_gate.py). القالب ops/research/qisar/build.py.
    python3 ops/research/sahiha1/build.py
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

BEHIND = "seen from directly behind with his head straight, in a wide loose robe and a tightly wound turban that leaves his ears and neck visible"
MEN = "men in wide loose robes and tightly wound turbans that leave ears and neck visible, all seen from directly behind"
RUNNER = f"a lean powerful man in a wide knee-length undyed cream robe, a brown cloak tied over one shoulder and a white wound turban, {BEHIND.split(',')[0]}"
WADI = "Period details: wild Arabian mountain valleys around the year 628, bare rock, gravel and acacia, low mudbrick houses only where mentioned, no banners, no modern objects. "
BUYER = f"a tall man in a wide dark blue robe and a white wound turban, {BEHIND.split(',')[0]}"
SELLER = f"a broad old man in a wide rust-red robe and a cream wound turban, {BEHIND.split(',')[0]}"
SCOUT = f"a lean man wrapped in a wide dark grey wool cloak and a dark wound turban, {BEHIND.split(',')[0]}"
HOST = f"a man in a wide patched cream robe and a white wound turban, {BEHIND.split(',')[0]}"
CHIEF = f"a powerful tall desert chief in a wide deep green cloak and a black wound turban, {BEHIND.split(',')[0]}"
HUNGRY = f"a thin man in a worn wide brown wool robe and a small white wound turban, {BEHIND.split(',')[0]}"
MASJID = "a simple early mosque with a low roof of palm fronds resting on rough palm-trunk pillars, sand floor, open side courtyard"
MADINA = "Period details: Medina around the year 627, palm groves, low mudbrick houses, clay oil lamps, no domes, no minarets, no banners, no modern objects. "
CAMP = "Period details: a pagan army camp outside Medina in the winter of 627, goat-hair tents, copper pots on stones, camels, bare rocky plain, no banners, no modern objects. "
ANCIENT = "Period details: a very ancient dry country of stone walls, terraces and mudbrick villages, no domes, no minarets, no modern objects. "

# كل كتلة: النص، صورها، وصاحب الصوت إن لم يكن الراوي (SPEAKERS). لا يُؤدّى صوت النبي ﷺ بحال: يقول كلامه الراوي.
REELS = [
 dict(id="s01", event="سلمة يطارد الفرسان", structure=["قمة ورجل", "فرسان خائفون", "السرقة", "النداء", "المطاردة", "المضيق", "الغنائم", "الأربعة", "المواجهة", "الوسام"], period=WADI,
  title="رجل واحد فوق الجبل وفرسان يهربون منه! من أنت؟",
  blocks=[("مَا هَذَا| الَّذِي أَرَى؟", ["a"], "raider_chief"),
          ("رَجُلٌ وَاحِدٌ فَوْقَ الجَبَلِ،| وَفُرْسَانٌ يَهْرُبُونَ مِنْهُ!", ["a", "b"]),
          ("وَاللهِ مَا فَارَقَنَا| حَتَّى انْتَزَعَ كُلَّ شَيْءٍ| فِي أَيْدِينَا!", ["b", "h"], "raider"),
          (f"أَخَذُوا إِبِلَ النَّبِيِّ {NABI}،| فَوَقَفَ عَلَى تَلٍّ| وَنَادَى:", ["g", "c"]),
          ("يَا صَبَاحَاهْ!", ["c"], "salama"),
          ("ثُمَّ جَرَى خَلْفَهُمْ| وَحْدَهُ!| عَلَى قَدَمَيْهِ!", ["d"]),
          ("وَهُمْ عَلَى الخَيْلِ!", ["e"]),
          ("فَلَمَّا دَخَلُوا مَضِيقًا| صَعِدَ فَوْقَهُمْ،| وَأَلْقَى الحِجَارَةَ!", ["f"]),
          ("حَتَّى تَرَكُوا| الإِبِلَ كُلَّهَا!", ["g"]),
          ("ثُمَّ أَلْقَوْا ثَلَاثِينَ رُمْحًا،| لِيَهْرُبُوا أَسْرَعَ!", ["h"]),
          ("فَصَعِدَ إِلَيْهِ أَرْبَعَةٌ!| فَهَلْ يَهْرُبُ الآنَ؟", ["i"]),
          ("هَلْ تَعْرِفُونَنِي؟", ["j"], "salama"),
          ("لَا!| وَمَنْ أَنْتَ؟", ["i"], "raider"),
          ("أَنَا سَلَمَةُ بْنُ الأَكْوَعِ!", ["j"], "salama"),
          ("لَا أَطْلُبُ رَجُلًا مِنْكُمْ| إِلَّا أَدْرَكْتُهُ!", ["d"], "salama"),
          ("وَلَا يَطْلُبُنِي رَجُلٌ مِنْكُمْ| فَيُدْرِكَنِي!", ["i"], "salama"),
          ("فَرَجَعَ الأَرْبَعَةُ!", ["k"]),
          (f"وَعَادَ سَلَمَةُ رَضِيَ اللهُ عَنْهُ| خَلْفَ النَّبِيِّ {NABI}| عَلَى نَاقَتِهِ!", ["l"])],
  images=dict(
   a=(f"Epic low angle: {RUNNER}, sitting completely alone on the very tip of a sharp bare mountain peak against a blazing sky, a bow resting across his knees, seen from directly behind; far below him in the valley a whole band of tiny horsemen is looking up.", "grok"),
   b=(f"A band of exhausted dusty {MEN}, sitting around food on a mat in a rocky mountain pass, all of them turning toward the high lonely peak above, one arm pointing up at a tiny figure on the summit, horses resting behind.", "grok"),
   c=(f"{RUNNER}, standing on a high hill before sunrise, both hands cupped around his mouth calling with all his strength toward a sleeping oasis town in the blue distance, cloak snapping in the wind.", "grok"),
   d=(f"Explosive motion: {RUNNER}, sprinting barefoot at full speed across a gravel plain, dust exploding under his feet, chasing a cloud of dust and horsemen on the horizon at sunrise.", "grok"),
   e=(f"A band of horsemen galloping hard across a desert valley and driving a herd of camels before them, {MEN}, huge golden dust, seen from directly behind, all animals healthy and running freely.", "grok"),
   f=(f"High view from the top of a narrow rocky gorge: {RUNNER}, standing on the cliff edge pushing a big boulder with both hands, small stones and dust bouncing down the empty rock wall, tiny horsemen fleeing far ahead out of the gorge, nobody hit.", "grok"),
   g=("A beautiful herd of white and brown camels standing free and calm in a wide valley in golden morning light, settling dust behind them, far away tiny horsemen riding off, no other person.", "grok"),
   h=("A long trail of abandoned things across an empty valley floor: dozens of long wooden spears and folded striped cloaks lying on the sand, small piles of stones marking them one after another toward the horizon, dust still in the air, no person.", "grok"),
   i=(f"Four big {MEN}, climbing a steep rocky mountainside in a line toward the summit, seen from directly behind and below, the lone man standing at the top against the sun as a small dark silhouette.", "grok"),
   j=(f"Heroic view from directly behind: {RUNNER}, standing tall on the summit rock with one arm stretched out toward the valley, bow in the other hand, four small men stopped on the slope below him, storm light and wind.", "grok"),
   k=("The four men from the slope seen from directly behind hurrying back down the mountain toward their horses, sliding stones and dust, wide loose robes and wound turbans, the empty summit light behind the camera.", "grok"),
   l=("Majestic sunset: one splendid she-camel with a plain saddle, no rider visible, walking toward a palm oasis on a golden road, wide white-gold light resting over the saddle, the recovered herd of camels following behind, absolutely no person.", "grok")),
  desc="أخذ الفرسان إبل النبي ﷺ وهربوا، فجرى خلفهم رجل واحد على قدميه! فماذا فعل سلمة بن الأكوع رضي الله عنه حتى تركوا كل شيء؟\nمن سلسلة «عجائب صحيحة»: قصص لا تكاد تُصدَّق، ثبتت في الحديث الصحيح.",
  sources=["صحيح الإمام مسلم رحمه الله، رقم 1807، عن سلمة بن الأكوع رضي الله عنه نفسه: النداء والمطاردة والحوار مع الأربعة، مختصراً من لفظه. الدرجة: صحيح.",
           "صحيح الإمام البخاري رحمه الله، رقم 4194، عن سلمة رضي الله عنه: ركوبه خلف النبي ﷺ حتى دخلا المدينة. الدرجة: صحيح.",
           "الصور تخيّل للأجواء ولا تصوّر النبي ﷺ بحال، والأصوات أداء لنص الحوار المنقول."],
  tags=["سلمة بن الأكوع رضي الله عنه", "غزوة ذي قرد", "عجائب صحيحة", "بطولات الصحابة رضي الله عنهم"]),

 dict(id="s02", event="جرة الذهب", structure=["رفض الذهب", "شراء", "كنز", "إغراء", "رد الأمانة", "رفض ثان", "القاضي", "الحكم", "سؤال للمشاهد"], period=ANCIENT,
  title="جرة فيها ذهب وكل واحد يرفضها! لمن الذهب؟",
  blocks=[("خُذْ ذَهَبَكَ مِنِّي!", ["a"], "buyer"),
          ("جَرَّةٌ فِيهَا ذَهَبٌ،| وَالرَّجُلَانِ يَخْتَصِمَانِ!| كُلُّ وَاحِدٍ يَرْفُضُهَا!", ["a", "h"]),
          ("اِشْتَرَى رَجُلٌ أَرْضًا،| فَوَجَدَ فِيهَا| جَرَّةً فِيهَا ذَهَبٌ!", ["b", "c"]),
          ("لَمْ يَرَهُ أَحَدٌ!| وَكَانَ يَسْتَطِيعُ| أَنْ يَسْكُتَ!", ["d"]),
          ("لَكِنَّهُ حَمَلَهَا| إِلَى مَنْ بَاعَهُ الأَرْضَ!", ["e"]),
          ("إِنَّمَا اشْتَرَيْتُ مِنْكَ الأَرْضَ،| وَلَمْ أَشْتَرِ مِنْكَ الذَّهَبَ!", ["a", "c"], "buyer"),
          ("ثَرْوَةٌ عِنْدَ بَابِهِ!| فَهَلْ أَخَذَهَا؟", ["f"]),
          ("إِنَّمَا بِعْتُكَ الأَرْضَ| وَمَا فِيهَا!", ["f"], "seller"),
          ("فَذَهَبَا إِلَى رَجُلٍ| يَحْكُمُ بَيْنَهُمَا.| فَلِمَنْ يَحْكُمُ بِهِ؟", ["g"]),
          ("أَلَكُمَا وَلَدٌ؟", ["g"], "judge"),
          ("لِي غُلَامٌ!", ["h"], "buyer"),
          ("وَلِي جَارِيَةٌ!", ["h"], "seller"),
          ("أَيْ: لِهَذَا ابْنٌ،| وَلِذَاكَ بِنْتٌ!", ["h"]),
          ("أَنْكِحُوا الغُلَامَ الجَارِيَةَ،| وَأَنْفِقُوا عَلَيْهِمَا مِنْهُ،| وَتَصَدَّقُوا!", ["i"], "judge"),
          ("تَخَاصَمَا فِي تَرْكِ الذَّهَبِ،| فَصَارَا أَهْلًا!", ["j"]),
          ("لَوْ وَجَدْتَهَا أَنْتَ| وَلَمْ يَرَكَ أَحَدٌ،| فَمَاذَا تَفْعَلُ؟", ["d"])],
  images=dict(
   a=("Tense close view of an old clay jar overflowing with plain unmarked gold pieces held in mid air between two men, one pair of hands in wide dark blue sleeves pushing it forward and one pair of open palms in wide rust-red sleeves refusing it, gold blazing in hard sunlight, a few pieces falling, both faces out of frame.", "grok"),
   b=(f"{BUYER}, digging alone in a wide dry field with a wooden-handled hoe at sunrise, dust in golden light, a low stone wall around the land.", "grok"),
   c=("Discovery: a half-buried cracked clay jar in freshly dug dark brown earth, its mouth broken open and spilling plain unmarked gold pieces, warm golden light glowing onto the soil, only earth and small stones around it, no tool anywhere, no person.", "grok"),
   d=(f"{BUYER}, kneeling alone in the empty field in front of the glowing hole, looking down at the shining clay jar of gold, absolutely nobody else for miles, long evening shadows, one lone tree.", "grok"),
   e=(f"{BUYER}, carrying the heavy clay jar on his shoulder along a village path between stone walls at dusk, gold glinting from its broken mouth, warm lamplight in a far doorway.", "grok"),
   f=(f"{SELLER}, standing full length with both feet and the whole hem of his robe clearly visible on the ground, in the doorway of a poor cracked mudbrick house, one flat palm raised in refusal toward a clay jar full of shining gold set on the ground before his door, the gold lighting up the poor wall.", "grok"),
   g=(f"A plain stone hall with one beam of light: three men all seen from directly behind: {BUYER.split(', seen')[0]} on the left, {SELLER.split(', seen')[0]} on the right, and a wise elder in a white robe and white turban seated between them with his back to the camera, the clay jar of gold glowing on the floor beyond them. No face and no front view of anyone.", "grok"),
   h=("Close view of two men's hands over the glowing clay jar of gold, one hand in a dark blue sleeve and one hand in a rust-red sleeve, both pointing outward in surprise at the same moment, faces out of frame, stone hall behind.", "grok"),
   i=("Joyful evening in a stone village: strings of small clay oil lamps on rooftops and walls, long mats with bread, dates and fruit for everyone, baskets of food set at the doors of the poor, golden dusk, no person.", "grok"),
   j=(f"{BUYER.split(', seen')[0]} and {SELLER.split(', seen')[0]}, both seen from directly behind, walking away together on the village road with an arm around each other's shoulders toward the lamplit village at dusk.", "grok")),
  desc="اشترى أرضاً فوجد فيها جرة ذهب، فردّها إلى البائع، فرفضها البائع! فاختصما، وكل منهما يقول: ليست لي. فلمن حكم بها القاضي؟\nمن سلسلة «عجائب صحيحة»: قصص لا تكاد تُصدَّق، ثبتت في الحديث الصحيح.",
  sources=["صحيح الإمام البخاري رحمه الله، رقم 3472، عن أبي هريرة رضي الله عنه عن النبي ﷺ. والحوار من لفظ الحديث. الدرجة: صحيح.",
           "الصور تخيّل للأجواء، والأصوات أداء لنص الحوار المنقول."],
  tags=["قصص نبوية", "الأمانة", "عجائب صحيحة", "جرة الذهب"]),

 dict(id="s03", event="السهم الذي لم ينطلق", structure=["سهم وهدف", "لغز", "الليلة", "المهمة", "شرط", "الدفء", "الهدف قريب", "صراع", "ذكرى الأمر", "البرد يعود", "العباءة"], period=CAMP,
  title="قائد العدو أمام سهمه! فلماذا أنزل القوس؟",
  blocks=[("قَائِدُ العَدُوِّ| أَمَامَ سَهْمِهِ!", ["a"]),
          ("فَلِمَاذَا| أَنْزَلَ القَوْسَ؟", ["b"]),
          ("حُذَيْفَةُ رَضِيَ اللهُ عَنْهُ| يَحْكِي لَيْلَةَ الأَحْزَابِ:", ["c"]),
          ("أَخَذَتْنَا| رِيحٌ شَدِيدَةٌ| وَبَرْدٌ!", ["f"], "hudhayfa"),
          (f"فَقَالَ النَّبِيُّ {NABI}:| قُمْ فَأْتِنَا| بِخَبَرِ القَوْمِ!", ["d"]),
          ("وَلَا تَذْعَرْهُمْ عَلَيَّ!| أَيْ: لَا تُثِرْهُمْ عَلَيْنَا!", ["c"]),
          ("فَلَمَّا وَلَّيْتُ مِنْ عِنْدِهِ| جَعَلْتُ كَأَنَّمَا| أَمْشِي فِي حَمَّامٍ!", ["e"], "hudhayfa"),
          ("دِفْءٌ عَجِيبٌ| وَسَطَ البَرْدِ!| حَتَّى وَصَلَ إِلَيْهِمْ!", ["e", "f"]),
          ("فَرَأَى قَائِدَهُمْ| يُدْفِئُ ظَهْرَهُ بِالنَّارِ!", ["g"]),
          ("فَوَضَعْتُ سَهْمًا| فِي كَبِدِ القَوْسِ،| فَأَرَدْتُ أَنْ أَرْمِيَهُ!", ["h"], "hudhayfa"),
          ("وَلَوْ رَمَيْتُهُ| لَأَصَبْتُهُ!", ["a"], "hudhayfa"),
          ("سَهْمٌ وَاحِدٌ!| فَهَلْ يَرْمِي؟", ["h"]),
          ("فَتَذَكَّرَ الأَمْرَ:| لَا تَذْعَرْهُمْ!| فَأَنْزَلَ القَوْسَ!", ["i", "b"]),
          ("فَلَمَّا عَادَ بِالخَبَرِ| رَجَعَ إِلَيْهِ البَرْدُ!", ["j"]),
          (f"فَغَطَّاهُ النَّبِيُّ {NABI}| بِعَبَاءَتِهِ،| حَتَّى نَامَ!", ["k"]),
          ("كَانَ السَّهْمُ فِي يَدِهِ،| وَكَانَتِ الطَّاعَةُ أَقْوَى!", ["b"])],
  images=dict(
   a=("Over-the-shoulder suspense at night, correct archery anatomy: in the near right foreground an archer in dark grey wool seen from behind his shoulder at full draw, left arm straight holding the wooden bow vertically, right hand pulling the string back near his cheek, the arrow nocked on the string and resting on the bow, pointing straight away from the camera across the dark toward a far campfire where one man in a wide black cloak and wound turban sits seen from directly behind; bright firelight, clear readable silhouettes, the archer's face completely out of frame.", "grok"),
   b=("Close view: hands in dark grey wool sleeves slowly lowering a wooden bow, the arrow loose between the fingers, trembling firelight on the wood, cold blue night around, face out of frame.", "grok"),
   c=(f"{SCOUT}, standing up alone at the edge of a dark trench at night, facing the far enemy campfires across a black plain, warm soft light from outside the frame on his shoulders, nobody else in frame.", "grok"),
   d=("Violent winter night storm over a rocky plain: sand and freezing mist driven sideways, tent ropes snapping tight, a goat-hair tent bending almost to the ground, moon behind racing clouds, no person.", "grok"),
   e=(f"{SCOUT}, walking calmly through the freezing storm, a faint warm golden glow resting on the ground around his steps while frost and flying sand fill everything else in blue darkness.", "grok"),
   f=("Chaos of the wind in a huge night camp: big copper cooking pots tumbling over, fires blown flat into streams of sparks, a tent tearing loose and flying, camels lying safe behind rocks, no person.", "grok"),
   g=("A broad army commander in a wide black cloak and dark wound turban seen from directly behind, sitting with his back close to a roaring campfire at night, wind bending the flames around him, dark tents beyond.", "grok"),
   h=("Extreme close view: fingers setting one arrow on the string of a wooden bow, dark grey wool sleeve, the string tightening, red firelight reflected on the polished wood, face out of frame.", "grok"),
   i=(f"{SCOUT}, frozen behind a rock with the drawn bow still in his hands, a soft warm light touching his shoulder from behind the camera as if a memory had just reached him, enemy fires beyond.", "grok"),
   j=(f"{SCOUT}, back at his own side of the trench before dawn, hugging his cloak tightly, breath white in the freezing blue air, frost on the ground, a small warm light ahead of him.", "grok"),
   k=("Tender quiet view at first light: a sleeping man on the ground completely covered from head to foot by a thick striped wool cloak, only the shape of the cloak visible, warm golden light on it, frost melting around, nobody else.", "grok")),
  desc="ليلة باردة في غزوة الأحزاب، ورجل واحد يصل إلى معسكر العدو، وقائدهم أمام سهمه! فلماذا لم يرمِ حذيفة بن اليمان رضي الله عنه؟\nمن سلسلة «عجائب صحيحة»: قصص لا تكاد تُصدَّق، ثبتت في الحديث الصحيح.",
  sources=["صحيح الإمام مسلم رحمه الله، رقم 1788، عن حذيفة رضي الله عنه نفسه، وأقواله من لفظ الحديث مختصرة، و«القُرّ» فيه هو البرد. الدرجة: صحيح.",
           "الصور تخيّل للأجواء ولا تصوّر النبي ﷺ بحال، والأصوات أداء لنص الحوار المنقول."],
  tags=["حذيفة بن اليمان رضي الله عنه", "غزوة الأحزاب", "عجائب صحيحة", "غزوة الخندق"]),

 dict(id="s04", event="ضيف الظلام", structure=["ظلام مفاجئ", "خطة", "جائع", "بيت بلا طعام", "تطوع", "المشكلة", "الاتفاق", "التمثيل", "الجوع", "من رآهما"], period=MADINA,
  title="جلس الضيف ليأكل فأطفؤوا السراج عمداً! لماذا؟",
  blocks=[("جَلَسَ الضَّيْفُ لِيَأْكُلَ،| وَفَجْأَةً| اِنْطَفَأَ السِّرَاجُ!", ["a", "b"]),
          ("لَمْ تُطْفِئْهُ الرِّيحُ!| كَانَتْ خُطَّةً!", ["b"]),
          (f"جَاءَ رَجُلٌ جَائِعٌ| إِلَى النَّبِيِّ {NABI}.", ["c", "d"]),
          ("إِنِّي مَجْهُودٌ!", ["c"], "guest"),
          (f"وَلَمْ يَكُنْ فِي بُيُوتِ النَّبِيِّ {NABI}| إِلَّا المَاءُ!", ["d"]),
          (f"فَقَالَ النَّبِيُّ {NABI}:| مَنْ يُضِيفُ هَذَا اللَّيْلَةَ؟", ["k"]),
          ("أَنَا، يَا رَسُولَ اللَّهِ!", ["e"], "host"),
          ("فَأَخَذَهُ إِلَى بَيْتِهِ،| وَسَأَلَ زَوْجَتَهُ:", ["j"]),
          ("هَلْ عِنْدَكِ شَيْءٌ؟", ["f"], "host"),
          ("لَا!| إِلَّا طَعَامَ الصِّغَارِ!", ["f"]),
          ("هَيِّئِي طَعَامَكِ،| وَنَوِّمِي صِبْيَانَكِ!", ["g"], "host"),
          ("إِذَا دَخَلَ ضَيْفُنَا| فَأَطْفِئِي السِّرَاجَ،| وَأَرِيهِ أَنَّا نَأْكُلُ!", ["f", "a"], "host"),
          ("فَانْطَفَأَ السِّرَاجُ!", ["b"]),
          ("الضَّيْفُ يَأْكُلُ،| وَهُمَا يَتَظَاهَرَانِ| بِالأَكْلِ!", ["h"]),
          ("وَبَاتَا جَائِعَيْنِ!", ["i"]),
          (f"فَلَمَّا أَصْبَحَ| قَالَ لَهُ النَّبِيُّ {NABI}:", ["j", "d"]),
          ("قَدْ عَجِبَ اللهُ| مِنْ صَنِيعِكُمَا بِضَيْفِكُمَا| اللَّيْلَةَ!", ["k"]),
          ("أَخْفَيَا الجُوعَ| عَنْ ضَيْفِهِمَا،| وَعَلِمَ اللهُ صَنِيعَهُمَا!", ["b", "k"])],
  images=dict(
   a=("Intimate dark room: one small clay oil lamp with a trembling golden flame in the middle of the frame, a single plate of bread and dates beside it on a mat, a man's hand in a cream sleeve reaching slowly toward the flame, deep shadows all around, faces out of frame.", "grok"),
   b=("The instant after: a small clay oil lamp just put out, one curl of white smoke rising from the glowing wick in almost complete darkness, thin blue moonlight from a small window touching the edge of one plate, no person.", "grok"),
   c=("A weary travel-worn guest in a wide patched grey cloak covering his whole back and shoulders down to his ankles and a dusty wound turban seen from directly behind, standing bent with exhaustion at the entrance of a simple palm-trunk mosque courtyard at sunset, a white-gold haze of light ahead of him, absolutely nobody and no shape in the light.", "grok"),
   d=("A row of very simple low mudbrick rooms at dusk, and in front of one closed door a single plain clay jug of water and an upturned empty plate, humble and quiet, no person.", "free"),
   e=(f"Inside {MASJID} at sunset, rows of seated {MEN}, and one man among them in a patched cream robe already standing up with his hand raised high, golden light ahead, nobody visible in the light.", "grok"),
   f=("Close view inside a poor mudbrick room: one small plate with a little bread and a few dates on a worn mat, lit by a clay oil lamp, everything around it empty, big empty shelf niche, no person.", "grok"),
   g=("Night in a quiet corner of a poor mudbrick room: three small rumpled dark wool blankets spread side by side on a woven mat, soft and uneven, tiny plain pillows, pale blue moonlight from a small window and a last glimmer of warm lamplight, nobody visible, nothing folded or stacked.", "free"),
   h=(f"Almost dark room lit only by blue moonlight: the guest in the grey cloak and {HOST.split(', seen')[0]}, both seen from directly behind, sitting at one mat; the guest's hand lifts bread, the host's empty hand rises toward his mouth holding nothing.", "grok"),
   i=("Dawn light through a small window on an empty clean plate, a few crumbs, and an extinguished clay oil lamp on a worn mat, very still, no person.", "free"),
   j=(f"{HOST}, walking at dawn along a narrow lane of palm trees and mudbrick walls toward a simple low mosque of palm trunks glowing in sunrise.", "grok"),
   k=("Overwhelming view from above at night: a dark sleeping oasis village under an immense sky full of stars, and one single poor small house in the middle bathed in a soft warm golden light, all other houses dark, no person.", "grok")),
  desc="ضيف جائع، وبيت ليس فيه إلا طعام الصغار. فاتفق صاحب البيت مع زوجته على خطة في الظلام! فماذا فعلا؟ وماذا قال لهما النبي ﷺ في الصباح؟\nمن سلسلة «عجائب صحيحة»: قصص لا تكاد تُصدَّق، ثبتت في الحديث الصحيح.",
  sources=["صحيح الإمام مسلم رحمه الله، رقم 2054، عن أبي هريرة رضي الله عنه: قول الضيف «إني مجهود»، وقول الأنصاري رضي الله عنه: «هل عندك شيء؟» و«فإذا دخل ضيفنا فأطفئي السراج وأريه أنا نأكل»، وقول النبي ﷺ: «قد عجب الله من صنيعكما بضيفكما الليلة». الدرجة: صحيح.",
           "صحيح الإمام البخاري رحمه الله، رقم 3798، عن أبي هريرة رضي الله عنه: نوم الصغار، وأنهما باتا طاويين. الدرجة: صحيح.",
           "الصور تخيّل للأجواء ولا تصوّر النبي ﷺ بحال، والأصوات أداء لنص الحوار المنقول."],
  tags=["قصص الإيثار", "إكرام الضيف", "عجائب صحيحة", "السيرة النبوية"]),

 dict(id="s05", event="الأسير الذي عاد", structure=["أسير لا يهرب", "من هو", "العمود", "سؤال اليوم الأول", "تحدٍّ", "اليوم الثاني", "إطلاق", "الخروج", "الرجوع", "الاعتراف"], period=MADINA,
  title="فكوا قيوده والطريق مفتوح! فإلى أين ذهب؟",
  blocks=[("فَكُّوا قُيُودَهُ،| وَالطَّرِيقُ مَفْتُوحٌ!| فَإِلَى أَيْنَ ذَهَبَ؟", ["a"]),
          ("ثُمَامَةُ بْنُ أُثَالٍ رَضِيَ اللهُ عَنْهُ!| كَانَ يَوْمَهَا سَيِّدًا فِي قَوْمِهِ،| وَمِنْ أَشَدِّ النَّاسِ بُغْضًا لِلْإِسْلَامِ!", ["b"]),
          ("فَأَسَرَتْهُ الخَيْلُ،| وَرَبَطُوهُ بِعَمُودٍ| فِي المَسْجِدِ!", ["c"]),
          (f"فَخَرَجَ إِلَيْهِ النَّبِيُّ {NABI}| وَقَالَ: مَا عِنْدَكَ| يَا ثُمَامَةُ؟", ["f", "d"]),
          ("إِنْ تُنْعِمْ| تُنْعِمْ عَلَى شَاكِرٍ!", ["e"], "thumama"),
          ("وَإِنْ أَرَدْتَ مَالًا،| فَسَلْ مِنْهُ مَا شِئْتَ!", ["d"], "thumama"),
          ("فَتَرَكَهُ!| وَفِي الغَدِ| السُّؤَالُ نَفْسُهُ،| وَالجَوَابُ نَفْسُهُ!", ["c"]),
          (f"وَفِي اليَوْمِ الثَّالِثِ| قَالَ النَّبِيُّ {NABI}:| أَطْلِقُوا ثُمَامَةَ!", ["f", "f", "g"]),
          ("بِلَا فِدْيَةٍ!| بِلَا شَرْطٍ!", ["a"]),
          ("فَمَضَى إِلَى نَخْلٍ قَرِيبٍ،| فَاغْتَسَلَ!", ["h", "i"]),
          ("ثُمَّ عَادَ| إِلَى المَسْجِدِ| بِنَفْسِهِ!", ["j"]),
          ("أَشْهَدُ أَنْ لَا إِلَهَ إِلَّا اللهُ،| وَأَشْهَدُ أَنَّ مُحَمَّدًا رَسُولُ اللهِ!", ["j", "k"], "thumama"),
          ("وَاللهِ مَا كَانَ عَلَى الأَرْضِ وَجْهٌ| أَبْغَضَ إِلَيَّ مِنْ وَجْهِكَ!", ["e"], "thumama"),
          ("فَقَدْ أَصْبَحَ وَجْهُكَ| أَحَبَّ الوُجُوهِ إِلَيَّ!", ["k"], "thumama"),
          ("رَبَطُوهُ ثَلَاثَةَ أَيَّامٍ،| فَلَمَّا أَطْلَقُوهُ| عَادَ حُرًّا يُحِبُّهُمْ!", ["l"])],
  images=dict(
   a=("Powerful low close view: a thick rope falling loose from two strong wrists in wide deep green sleeves onto sand, the open sunlit gate and a free road of palms beyond, dust in the light, face out of frame.", "grok"),
   b=(f"{CHIEF}, riding a splendid black horse at the head of his riders across a wide yellow plain, cloak flying, all riders seen from directly behind.", "grok"),
   c=(f"Inside {MASJID}: {CHIEF.split(', seen')[0]}, seen from directly behind, standing upright and proud with his hands tied behind a rough palm-trunk pillar by a plain rope, one hard beam of light on him, no injury.", "grok"),
   d=(f"Inside {MASJID}: a man in a deep green robe and black wound turban seen from directly behind, standing on the sand with both feet clearly visible and his whole robe down to the ankles, hands tied behind him with a plain rope beside a rough palm-trunk pillar, and before him a wide white-gold haze of sunlight filling the mosque entrance, absolutely nobody and no shape in the light.", "grok"),
   e=(f"Low heroic view from directly behind the tied chief in the deep green cloak and black wound turban, shoulders square, head high, facing blazing light, dust floating, tension in the rope, no injury.", "grok"),
   f=("The passing of time inside the same simple palm-trunk mosque: long moving beams of sunlight crossing the sand floor and the base of the pillar with the rope around it, rows of plain leather sandals at the edge, no person.", "free"),
   g=("Decisive close view: a man's hand in a plain white sleeve pulling open the knot of the rope on the palm-trunk pillar, the rope springing loose, sunlight flaring behind, faces out of frame.", "grok"),
   h=(f"{CHIEF}, free, walking away alone out of the mosque gate into a dense grove of palms, the open desert road on one side and the shaded grove on the other.", "grok"),
   i=("Close view of clear cold water poured from a leather bucket over a man's strong forearms and hands beside a stone well among palms, bright drops exploding in sunlight, wide green sleeves rolled up, face out of frame.", "grok"),
   j=(f"{CHIEF}, now with a clean white cloak over his shoulders, walking back with long steps through the palm grove straight toward the low palm-trunk mosque glowing in sunlight.", "grok"),
   k=(f"Inside {MASJID}: the same chief in a clean white cloak and black wound turban seen from directly behind, standing free before a wide flood of white-gold light, one index finger raised, rows of {MEN} on both sides, absolutely nobody and no shape in the light.", "grok"),
   l=(f"Inside {MASJID}, under its low palm-frond roof in warm evening light: the foot of one palm-trunk pillar in the foreground with a loose rope lying forgotten on the sand, the pillar reaching the roof, and far behind it rows of men sitting together seen from directly behind.", "free")),
  desc="أسير ربطوه ثلاثة أيام، ثم أطلقوه بلا فدية ولا شرط، فلم يهرب! ماذا فعل ثمامة بن أثال رضي الله عنه حين صار الطريق مفتوحاً أمامه؟\nمن سلسلة «عجائب صحيحة»: قصص لا تكاد تُصدَّق، ثبتت في الحديث الصحيح.",
  sources=["صحيح الإمام البخاري رحمه الله، رقم 4372، عن أبي هريرة رضي الله عنه. وأقوال ثمامة رضي الله عنه من لفظ الحديث، مختصرة. الدرجة: صحيح.",
           "الصور تخيّل للأجواء ولا تصوّر النبي ﷺ بحال، والأصوات أداء لنص الحوار المنقول."],
  tags=["ثمامة بن أثال رضي الله عنه", "قصة إسلام", "عجائب صحيحة", "السيرة النبوية"]),

 dict(id="s06", event="قدح اللبن", structure=["جوع وقدح", "أمر غير متوقع", "حديث النفس", "طاعة", "العد", "ترقب", "المفاجأة", "اشرب", "الامتلاء", "آخر من شرب"], period=MADINA,
  title="جائع وأمامه قدح لبن واحد! فلماذا دعا كل الجياع؟",
  blocks=[("كُنْتُ أَشُدُّ الحَجَرَ| عَلَى بَطْنِي| مِنَ الجُوعِ!", ["a"], "abuhurayra"),
          ("ثُمَّ وَجَدَ أَخِيرًا| قَدَحًا مِنْ لَبَنٍ!| قَدَحًا وَاحِدًا!", ["b"]),
          (f"فَقَالَ لَهُ النَّبِيُّ {NABI}:| اُدْعُ لِي أَهْلَ الصُّفَّةِ!", ["b", "b", "c"]),
          ("فُقَرَاءُ| لَا أَهْلَ لَهُمْ وَلَا مَالَ!| وَكُلُّهُمْ جِيَاعٌ!", ["c"]),
          ("فَقَالَ أَبُو هُرَيْرَةَ رَضِيَ اللهُ عَنْهُ| فِي نَفْسِهِ:", ["d"]),
          ("وَمَا هَذَا اللَّبَنُ| فِي أَهْلِ الصُّفَّةِ؟!", ["d"], "abuhurayra"),
          ("كُنْتُ أَحَقَّ| أَنْ أُصِيبَ مِنْهُ شَرْبَةً| أَتَقَوَّى بِهَا!", ["b"], "abuhurayra"),
          ("لَكِنَّهُ أَطَاعَ،| وَدَعَاهُمْ!| فَجَلَسُوا.", ["e"]),
          ("ثُمَّ جَاءَهُ الأَمْرُ:| خُذْ، فَأَعْطِهِمْ!", ["f"]),
          ("فَشَرِبَ الأَوَّلُ| حَتَّى رَوِيَ!| ثُمَّ الثَّانِي!| ثُمَّ الثَّالِثُ!", ["g", "h"]),
          ("أَبُو هُرَيْرَةَ رَضِيَ اللهُ عَنْهُ| يَحْمِلُ القَدَحَ وَهُوَ جَائِعٌ!| فَهَلْ يَبْقَى لَهُ شَيْءٌ؟", ["f"]),
          ("شَرِبُوا كُلُّهُمْ!| وَالقَدَحُ| مَا زَالَ فِيهِ لَبَنٌ!", ["i"]),
          (f"فَتَبَسَّمَ النَّبِيُّ {NABI}| وَقَالَ:| بَقِيتُ أَنَا وَأَنْتَ!", ["b", "b", "j"]),
          ("اُقْعُدْ فَاشْرَبْ!| فَشَرِبَ.| اِشْرَبْ!| فَشَرِبَ.| اِشْرَبْ!", ["k"]),
          ("لَا وَالَّذِي بَعَثَكَ بِالحَقِّ!| مَا أَجِدُ لَهُ مَسْلَكًا!", ["j"], "abuhurayra"),
          ("شَبِعَ| حَتَّى لَمْ يَبْقَ مَكَانٌ!", ["i"]),
          (f"ثُمَّ شَرِبَ النَّبِيُّ {NABI}| آخِرَ النَّاسِ!", ["l"])],
  images=dict(
   a=("Tight close view filling the frame from chest to hips only: a thin man's two hands tying a flat stone against his stomach over a worn wide brown wool robe with a strip of cloth, tense fingers, dusty golden side light, the head, legs and hem all outside the frame, fully clothed.", "grok"),
   b=("One single wooden bowl of pure white milk standing alone on a mat in a beam of light in a very simple mudbrick room, a tiny ripple on its surface, everything else in soft shadow, no person.", "grok"),
   c=(f"A long shaded veranda of palm trunks beside {MASJID}, dozens of poor {MEN}, in worn patched wool cloaks sitting close together on the sand.", "grok"),
   d=(f"{HUNGRY}, standing alone in a narrow mudbrick lane, shoulders slightly bent, both forearms folded in front of him and hidden by his body so no hand is seen on his back, long evening light in front of him.", "grok"),
   e=(f"A simple mudbrick room completely filled with seated {MEN}, in patched cloaks, and in the very middle on the floor one small lonely wooden bowl of milk in a beam of light.", "grok"),
   f=("Suspense close view from above: two thin hands in worn brown wool sleeves carrying one full wooden bowl of white milk very carefully, fingers outside the bowl, the milk trembling at the rim, the blurred crowd of seated men beyond seen from behind, the sleeves solid and sharp to the bottom edge of the frame, faces out of frame.", "grok"),
   g=("Close view of a wooden bowl of milk being passed between two men: a hand in a worn brown sleeve and a rough hand in a grey patched sleeve both holding the bowl from outside and below, no finger or thumb touching the milk, warm lamplight, faces out of frame.", "grok"),
   h=(f"The bowl of milk moving along a long row of seated {MEN}, hand to hand, glowing white in each pair of hands, warm lamplight and long shadows.", "grok"),
   i=("The impossible sight: looking straight down into the same small wooden bowl, still full of shining white milk, soft light glowing from its surface, many empty hands in patched sleeves around it on the mat, faces out of frame.", "grok"),
   j=(f"{HUNGRY}, sitting alone now in the emptied quiet room before a warm white-gold haze of light, the wooden bowl of milk on the mat between them, absolutely nobody and no shape in the light.", "grok"),
   k=(f"{HUNGRY}, sitting on the mat and tilting the wooden bowl up with both hands to drink deeply, seen from directly behind, natural soft warm window light in the room, no glowing outline around him.", "grok"),
   l=("The wooden bowl resting empty and clean on the mat in a pool of pure golden sunlight, one last white drop on its rim, a palm frond shadow moving across the wall, no person.", "free")),
  desc="جائع يشد الحجر على بطنه، وأمامه قدح لبن واحد. فقال له النبي ﷺ: ادعُ لي أهل الصفة! فهل يبقى لأبي هريرة رضي الله عنه شيء؟\nمن سلسلة «عجائب صحيحة»: قصص لا تكاد تُصدَّق، ثبتت في الحديث الصحيح.",
  sources=["صحيح الإمام البخاري رحمه الله، رقم 6452، عن أبي هريرة رضي الله عنه نفسه، والحوار من لفظ الحديث مختصراً. الدرجة: صحيح.",
           "الصور تخيّل للأجواء ولا تصوّر النبي ﷺ بحال، والأصوات أداء لنص الحوار المنقول."],
  tags=["أبو هريرة رضي الله عنه", "أهل الصفة", "عجائب صحيحة", "معجزات نبوية"]),
]
SPEAKERS = {f"{r['id']}_{n}": b[2] for r in REELS for n, b in enumerate(r["blocks"], 1) if len(b) > 2}

# صوت كل شخصية وأداؤها. والراوي وحده يقول كلام النبي ﷺ.
CAST = {
    "salama": ("Orus", "a fearless young runner on a mountain top, ringing proud voice carrying over the valley; his first call is one long loud alarm"),
    "raider_chief": ("Fenrir", "a desert raider chief, startled, pointing at the peak"),
    "raider": ("Enceladus", "an exhausted frightened raider, out of breath, defeated"),
    "buyer": ("Orus", "an honest villager, urgent and firm, almost begging the other man to take his gold back"),
    "seller": ("Algenib", "a gruff older villager, stubborn and warm, refusing a fortune"),
    "judge": ("Alnilam", "an old wise judge, slow, deep, with a hint of a smile"),
    "hudhayfa": ("Orus", "an old companion remembering the most dangerous night of his life, low, tense, near whisper, then quiet awe"),
    "guest": ("Enceladus", "an exhausted hungry traveller, weak honest voice"),
    "host": ("Alnilam", "a generous poor man, warm; when he speaks of the plan he is almost whispering, tender and determined"),
    "thumama": ("Algenib", "a proud captive chief: steel and dignity while tied; when he testifies his voice breaks with sincere emotion"),
    "abuhurayra": ("Sadaltager", "a very hungry gentle man; first an inner puzzled murmur, later laughing with fullness and joy"),
}
CAST_DIRECTOR = ("# AUDIO PROFILE: {who}.\n## THE SCENE: one line of dialogue inside a gripping true story.\n"
                 "### DIRECTOR'S NOTES\nStyle: real human acting, natural and restrained, spoken by an adult man, never chanted, never sung, no exaggeration.\n"
                 "Language: clear classical Arabic (fusha), exactly as voweled.\nSay the line ONCE only. Read ONLY the transcript below. Do not read these notes aloud.")

q.HERE, q.SLUG, q.REELS = HERE, "sahiha1", REELS
q.TOPIC = "عجائب صحيحة"
q.PLAYLIST = dict(title="عجائب صحيحة", privacy="private",
                  description="قصص لا تكاد تُصدَّق، ثبتت في الحديث الصحيح. كل ريل قصة كاملة وحده، ومصدرها ودرجتها في وصفه.")
q.FB_TITLE = "ريلز عجائب صحيحة: الدفعة الأولى (6)"
q.FB_NAMES = ["salama-yutarid-alfursan", "jarrat-aldhahab", "alsahm-alladhi-lam-yantaliq", "dayf-alzalam", "alasir-alladhi-aad", "qadah-allaban"]
q.PERIOD = {r["id"]: r["period"] for r in REELS}
q.MODERN = set()
q.CREATED = "2026-12-25T08:30Z"
_N = sum(len(r["images"]) for r in REELS)
q.CODEX_RULES = "\n".join([
    f"أمر واحد كامل لستة ريلز عمودية: {_N} صورة، ولا بطاقات ولا مصغّرات فيه، فالكتابة تُركَّب في المصنع.",
    "المستوى المطلوب أعلى من كل ما سبق: لقطة من فيلم ملحمي ضخم الميزانية. كل صورة لحظة من حدث يجري، لا منظر ساكن: يد تدفع، حبل يسقط، نار تنطفئ. وضوء واحد قوي الاتجاه، وعمق بطبقات، وتباين واضح على شاشة هاتف صغيرة.",
    "كل صورة عمودية 9:16 تملأ الإطار بلا حواف. ولّدها بالمقاس الأصلي للأداة 941×1672 (أو أقرب مقاس 9:16 تتيحه) واحفظها بلا تكبير في مسار deliver، ولا تكتب في images/: المصنع يكبّرها ×2.",
    "الصور s01a وs02a وs03a وs04a وs05a وs06a هي الثانية الأولى من كل ريل، وهي الأهم. ولّد لكل منها أربع نسخ على الأقل واحفظ الأقوى والأوضح.",
    "⛔ لا يظهر النبي ﷺ ولا ملَك في أي صورة بأي هيئة: لا شخص ولا ظل ولا يد ولا هيئة في الضوء أو السحاب. حيث يُذكر ضوء فهو ضوء خالٍ تماماً.",
    "لا وجه ظاهر لأي إنسان: من الظهر تماماً والرأس مستقيم فلا يظهر خد، أو اليدان وحدهما، أو وجه في ظل كامل حيث ذُكر ذلك.",
    "لا امرأة ولا طفل ولا ما يوهمهما. الرجل يُعرف من ظهره بعمامة ملفوفة تظهر الأذنين والعنق، لا بقماش منسدل. وفي s04g أغطية مطوية فقط بلا أي جسد ظاهر. والثياب واسعة لا تصف الجسد.",
    "ثبّت لباس كل شخصية في كل صورها: العدّاء كريمي وعباءة بنية مربوطة على كتف، والمشتري أزرق داكن، والبائع أحمر صدئ، والمتخفي رمادي داكن، والمضيف كريمي مرقّع، والضيف رمادي ممزق، والأسير أخضر داكن وعمامة سوداء ثم أبيض بعد الاغتسال في s05j وs05k، والجائع صوف بني.",
    "الجرة في s02 واحدة: فخار قديم مكسور الفم فيه قطع ذهب ملساء بلا نقش. والقدح في s06 واحد: خشبي صغير مملوء لبناً أبيض. والسراج في s04 واحد: فخار صغير بفتيلة.",
    "الأسير في s05 مربوط بحبل فقط، واقف بكرامة، بلا جرح ولا أثر ضرب ولا سلاح مصوّب إليه.",
    "العدّاء في s01 واحد وعلى قدميه دائماً، والفرسان على الخيل. لا أحد يُصاب بحجر ولا سهم، ولا حيوان يسقط. وفي s01l ناقة بلا راكب ولا هيئة فوقها.",
    "القوس والسهم في s03 أداة تشويق فقط: لا ينطلق السهم ولا يصيب أحداً. ولا سيف مسلول.",
    "المشاهد الليلية في s03 وs04 مضاءة بما يكفي لتُقرأ على هاتف في النهار. والحيوانات سليمة بتشريح طبيعي.",
    "لا كتابة ولا أرقام ولا شعارات ولا نقوش. ولا صلبان ولا ما يشبهها: انتبه لأعمدة السقف والأوتاد والنوافذ المتقاطعة. ولا دم ولا آلات موسيقية ولا أدوات حديثة.",
    "الثلث الأسفل هادئ قليل التفاصيل لأن الكتابة تُركَّب فوقه، والعنصر الرئيس في الثلث الأوسط.",
    "افحص كل صورة بعينك على accept قبل تسليمها، وأعد المخالف حتى ثلاث محاولات، ثم غيّر الزاوية.",
])

ACCENT = {w: 1 for w in """
أرى الجبل يهربون انتزع صباحاه وحده قدميه الخيل الحجارة الإبل رمحا أربعة تعرفونني سلمة أدركته فيدركني أظن ناقته
ذهبك ذهب يرفضها جرة يسكت حملها الذهب ثروة وما يحكم غلام جارية وتصدقوا أهلا أنت
سهمه القوس حذيفة ريح وبرد القوم تذعرهم حمام دفء بالنار سهما أرميه يرمي لأصبته البرد بعباءته نام الطاعة
انطفأ السراج خطة جائع مجهود الماء أنا الصغار يشعر فأطفئي يتظاهران جائعين عجب أخفيا صنيعهما زوجته
قيوده مفتوح بغضا بعمود عندك دم شاكر المال نفسه أطلقوا فدية شرط فاغتسل بنفسه أشهد أبغض أحب حرا
الحجر الجوع واحدا لبن جياع أطاع فأعطهم روي يبقى كلهم بقيت اشرب مسلكا شبع آخر شربة أحق
""".split()}


# وقفة بالثواني بعد كتل الذروة: تبقى الصورة والمؤثر بلا كلام. الناجح يطيل المشهد ولا يكدّس الأحداث، ومقاطع صفحتنا فوق الدقيقة أعلى مشاهدة.
BREATH = dict(s01_2=.7, s01_5=1.2, s01_7=.6, s01_9=.8, s01_11=.9, s01_14=1.0, s01_16=.8, s01_17=.6,
              s02_2=.7, s02_3=.9, s02_4=.9, s02_7=.8, s02_9=1.1, s02_14=.8, s02_15=.6,
              s03_2=1.0, s03_4=.8, s03_6=.5, s03_8=.8, s03_10=.8, s03_12=1.4, s03_13=1.2, s03_15=.8,
              s04_1=1.1, s04_2=.5, s04_9=.6, s04_12=.4, s04_13=1.2, s04_14=.9, s04_15=.9, s04_17=.8)


def finish():
    """الكلمات الملوّنة، وضربة التقريب، وأصوات الشخصيات، وبطاقة القصة، ومحاولتان لكل جملة في ملف الصوت."""
    strip = lambda t: re.sub(r"[^\u0621-\u063a\u0641-\u064a ]", "", t)  # noqa: E731
    load = lambda p: json.loads(p.read_text(encoding="utf-8"))  # noqa: E731
    save = lambda p, d: p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")  # noqa: E731
    cast = lambda i: dict(voice=CAST[SPEAKERS[i]][0], director=CAST_DIRECTOR.format(who=CAST[SPEAKERS[i]][1]))  # noqa: E731
    for n in ("codex_job.json", "queue_items.json"):        # القوس والرماح جزء من القصة في s01 وs03، فلا يتناقض الوصف
        text = (HERE / n).read_text(encoding="utf-8").split("\n")
        text = [t.replace("no weapons", "no swords and nobody aiming at the viewer") if re.search(r"\b(bow|arrow|spears)\b", t) else t for t in text]
        (HERE / n).write_text("\n".join(text), encoding="utf-8")
    blocks = load(HERE / "blocks.json")
    for b in blocks:
        b["accent"] = [w for c in b["caption"] for w in c.split() if strip(w) in ACCENT]
        if b["id"] in BREATH:
            b["breath"] = BREATH[b["id"]]
        if b["id"] in SPEAKERS:
            b.update(voice=cast(b["id"])["voice"], speaker=SPEAKERS[b["id"]])
    save(HERE / "blocks.json", blocks)
    save(HERE / "reels.json", [dict(r, punch=True, story=STORY[r["id"]]) for r in load(HERE / "reels.json")])
    path = q.ROOT / "ops" / "voice" / "sahiha1.json"
    base = [v for vs in load(path)["variants"].values() for v in vs]
    save(path, dict(slug="sahiha1", variants={"t" + k: [dict(v, id=v["id"] + k, **(cast(v["id"]) if v["id"] in SPEAKERS else {})) for v in base] for k in "ab"}))
    subprocess.run([sys.executable, str(q.ROOT / "tools" / "reel_story_gate.py"), str(HERE)], check=True)


# بطاقة القصة لكل ريل (tools/reel_story_gate.py): من نتابع، وماذا يريد أو يخشى، والسؤال، وكتلة جوابه، والجملة التي تُرسل للغير.
STORY = {
 "s01": dict(hero="سلمة رضي الله عنه", wants="أن يستردّ الإبل وحده", question="من هذا الذي يهربون منه؟ وهل يدركونه؟", answer="s01_14", share="s01_18"),
 "s02": dict(hero="المشتري", wants="أن يتخلص من مال ليس له", question="لمن سيُحكم بالذهب؟", answer="s02_14", share="s02_16"),
 "s03": dict(hero="حذيفة رضي الله عنه", wants="أن يعود بالخبر كما أُمر", question="لماذا أنزل القوس؟", answer="s03_13", share="s03_16"),
 "s04": dict(hero="المضيف الأنصاري", wants="أن يشبع ضيفه ولا يشعر", question="لماذا أطفأ السراج؟ وهل عرف أحد؟", answer="s04_17", share="s04_18"),
 "s05": dict(hero="ثمامة رضي الله عنه", wants="حريته", question="إلى أين ذهب حين أُطلق؟", answer="s05_12", share="s05_15"),
 "s06": dict(hero="أبو هريرة رضي الله عنه", wants="شربة لبن", question="هل يبقى له شيء؟", answer="s06_14", share="s06_17"),
}

if __name__ == "__main__":
    q.main()
    finish()
