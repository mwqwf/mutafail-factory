# -*- coding: utf-8 -*-
"""ريلز «فوائد قصيرة» لقناة الحكايات وصفحة فيسبوك (أمر المالك 2026-12-23).

المصدر الوحيد لنصوص الريلز وأوصاف صورها وعناوينها. يبني: blocks.json وreels.json وscript.md وqueue_items.json
وpublish.json وops/voice/qisar.json. لتوسعة المجموعة يُضاف مدخل إلى REELS ثم يُعاد التشغيل.
    python3 ops/research/qisar/build.py
في نص الكتلة: «|» تفصل ما يظهر معاً على الشاشة، و«[ذ]» في أولها تعني ذكراً أو دعاءً يُكتب مشكولاً ويبقى مجتمعاً.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SLUG = "qisar"
NABI = "صَلَّى اللهُ عَلَيْهِ وَسَلَّمَ"
HARAKAT = re.compile(r"[ً-ٰٟۖ-ۭـ]")

# كل ريل: event (حدث مستقل)، title، structure، blocks [(النص، [صوره])]، images {المعرّف: (الوصف، الحركة)}، desc، sources
REELS = [
 dict(id="r01", event="لدغة العقرب وأذكار المساء", structure=["مشهد ألم", "تعليم نبوي", "ذكر", "تطبيق"],
  title="لدغته عقرب ليلاً فعلّمه النبي ﷺ هذه الكلمات",
  blocks=[(f"لَدَغَتْهُ عَقْرَبٌ فِي اللَّيْلِ،| فَجَاءَ يَشْكُو| إِلَى النَّبِيِّ {NABI}.", ["a", "b"]),
          ("فَدَلَّهُ عَلَى كَلِمَاتٍ،| لَوْ قَالَهَا حِينَ أَمْسَى| لَمْ تَضُرَّهُ:", ["c"]),
          ("[ذ]أَعُوذُ بِكَلِمَاتِ اللهِ التَّامَّاتِ| مِنْ شَرِّ مَا خَلَقَ.", ["d"]),
          ("قُلْهَا كُلَّ مَسَاءٍ.", ["d"])],
  images=dict(
   a=("A man in a wide wool cloak recoiling and grabbing his own foot beside a small campfire at night, his back to the camera, one sandal off, a dark scorpion with raised tail on the sand in the sharp foreground.", "grok"),
   b=("Extreme close view of a single live scorpion with raised tail crossing rippled desert sand at night, moonlight on its shell, one small unattended campfire glowing far behind, completely empty desert, no person anywhere.", "grok"),
   c=("A lone traveller in a wide cloak and turban walking away from camera at first light toward a small mudbrick oasis town with palm trees, long footprints behind him on the sand.", "free"),
   d=("Dusk over a calm desert camp: one goat-hair tent with a clay oil lamp glowing at its opening, first stars above a deep indigo sky, a man seated in the distance with his back to camera, large empty sky in the middle of the frame.", "free")),
  desc="رجل لدغته عقرب فاشتكى إلى النبي ﷺ، فدلّه على كلمات تُقال في المساء. ذكر قصير يحفظه كل أحد ويقوله كل ليلة قبل أن ينام.\nالذكر تحصين، ومن لُدغ فليطلب العلاج فوراً.",
  sources=["صحيح مسلم رحمه الله، رقم 2709: «أما لو قلت حين أمسيت: أعوذ بكلمات الله التامات من شر ما خلق لم تضرك». الدرجة: صحيح.", "صحيح مسلم رحمه الله، رقم 2708: من نزل منزلاً ثم قالها لم يضره شيء حتى يرتحل من منزله ذلك. الدرجة: صحيح."],
  tags=["أذكار المساء", "أعوذ بكلمات الله التامات", "حديث صحيح"]),

 dict(id="r02", event="دعاء موضع الألم", structure=["سؤال للمشاهد", "فعل", "رقية", "تنبيه"],
  title="ضع يدك حيث يؤلمك وقل سبع مرات",
  blocks=[("أَيْنَ يُؤْلِمُكَ؟| ضَعْ يَدَكَ هُنَاكَ،| وَقُلْ:", ["a"]),
          ("[ذ]بِاسْمِ اللهِ.| ثَلَاثَ مَرَّاتٍ.", ["b"]),
          ("[ذ]ثُمَّ سَبْعَ مَرَّاتٍ:| أَعُوذُ بِاللهِ وَقُدْرَتِهِ| مِنْ شَرِّ مَا أَجِدُ وَأُحَاذِرُ.", ["c"]),
          (f"عَلَّمَهَا النَّبِيُّ {NABI}| لِصَاحِبٍ لَهُ شَكَا إِلَيْهِ وَجَعًا.| فَادْعُ بِهَا،| وَخُذْ دَوَاءَكَ.", ["d"])],
  images=dict(
   a=("Close view of an older man's weathered hand pressing firmly on his own aching shoulder over a thick wide linen robe, seen from behind, head turned fully away, warm window light, plain mudbrick wall.", "grok"),
   b=("Close view of a man's open palm resting flat on his own upper chest over a thick wide wool robe, only the hand, sleeve and cloth in frame, soft side light.", "free"),
   c=("Rays of early sunlight entering a dark mudbrick room through a small high window and falling on a simple empty reed mat, floating motes in the light, no person.", "free"),
   d=("A low wooden table with a clay cup of water, a small bowl of honey, black seeds and dried herbs in warm lamplight, no person.", "free")),
  desc="شكا عثمان بن أبي العاص رضي الله عنه إلى النبي ﷺ وجعاً يجده في جسده، فعلّمه أن يضع يده على موضع الألم ويقول هذا الدعاء.\nالدعاء مع العلاج وليس بديلاً عن مراجعة الطبيب.",
  sources=["صحيح مسلم رحمه الله، رقم 2202: «ضع يدك على الذي تألّم من جسدك وقل باسم الله ثلاثاً، وقل سبع مرات أعوذ بالله وقدرته من شر ما أجد وأحاذر». الدرجة: صحيح.", "عثمان بن أبي العاص الثقفي رضي الله عنه صحابي، والحديث من روايته عن نفسه في صحيح مسلم، كتاب السلام."],
  tags=["دعاء الألم", "الرقية الشرعية", "دعاء المريض"]),

 dict(id="r03", event="صوت في السحابة وحديقة المتصدق", structure=["عجيبة", "تتبع", "كشف السر"],
  title="رجل سمع صوتاً من سحابة: اسق حديقة فلان",
  blocks=[("رَجُلٌ فِي الصَّحْرَاءِ| سَمِعَ صَوْتًا مِنْ سَحَابَةٍ:| اِسْقِ حَدِيقَةَ فُلَانٍ!", ["a"]),
          ("فَمَالَتِ السَّحَابَةُ وَأَمْطَرَتْ،| فَتَبِعَ المَاءَ| حَتَّى وَجَدَ فَلَّاحًا| يَحْمِلُ الِاسْمَ نَفْسَهُ.", ["b", "c"]),
          ("سَأَلَهُ:| مَاذَا تَصْنَعُ فِيهَا؟", ["c"]),
          ("قَالَ: أَتَصَدَّقُ بِثُلُثِ مَا يَخْرُجُ مِنْهَا،| وَآكُلُ أَنَا وَعِيَالِي ثُلُثًا،| وَأَرُدُّ فِيهَا ثُلُثَهُ.", ["d"]),
          ("ثُلُثٌ لِلَّهِ،| فَسُقِيَتْ أَرْضُهُ مِنَ السَّمَاءِ.", ["e"])],
  images=dict(
   a=("A lone traveller seen from behind in a vast dry desert looking up, one hand shading his brow, at a single huge dark rain cloud hanging low above him, dramatic light around the cloud's edge.", "grok"),
   b=("Heavy rain from one dark cloud pouring onto a black stony plain, all the water gathering into one narrow rushing channel that runs toward the camera, dry empty desert everywhere else, no village and no person anywhere.", "grok"),
   c=("A farmer in a wide loose robe and turban, his back to camera, guiding bright running water with a simple wooden-handled spade into rows of young date palms in a green walled garden, desert beyond.", "grok"),
   d=("Three equal heaps of fresh dates on a woven palm mat in golden light, one heap already placed inside a basket ready to be given away, no person.", "free"),
   e=("A lush green orchard of date palms glowing after rain in the middle of an empty desert, sun breaking under one departing cloud, wide view, no person.", "free")),
  desc="سمع رجل صوتاً في سحابة يأمرها أن تسقي حديقة رجل بعينه، فتتبّع الماء حتى عرف السر: ثلث للصدقة، وثلث للعيال، وثلث يعود إلى الأرض.",
  sources=["صحيح مسلم رحمه الله، رقم 2984: حديث الرجل الذي سمع صوتاً في سحابة: اسق حديقة فلان. الدرجة: صحيح.", "وفي آخره عند مسلم: «فأتصدق بثلثه، وآكل أنا وعيالي ثلثاً، وأرد فيها ثلثه». الدرجة: صحيح."],
  tags=["فضل الصدقة", "قصص نبوية", "البركة في الرزق"]),

 dict(id="r04", event="الكلمات الأربع بعد الفجر", structure=["مقارنة وزن", "ذكر", "حساب الوقت"],
  title="أربع كلمات في نصف دقيقة وزنت ذكر ساعات",
  blocks=[("مِنَ الفَجْرِ إِلَى الضُّحَى| وَجُوَيْرِيَةُ أُمُّ المُؤْمِنِينَ رَضِيَ اللهُ عَنْهَا| تَذْكُرُ اللهَ فِي مُصَلَّاهَا.", ["a"]),
          (f"فَأَخْبَرَهَا النَّبِيُّ {NABI}| أَنَّهُ قَالَ بَعْدَهَا أَرْبَعَ كَلِمَاتٍ| ثَلَاثَ مَرَّاتٍ،| لَوْ وُزِنَتْ بِمَا قَالَتْ لَوَزَنَتْهُ:", ["b"]),
          ("[ذ]سُبْحَانَ اللهِ وَبِحَمْدِهِ،| عَدَدَ خَلْقِهِ،| وَرِضَا نَفْسِهِ،| وَزِنَةَ عَرْشِهِ،| وَمِدَادَ كَلِمَاتِهِ.", ["c", "d"]),
          ("ثَلَاثُ مَرَّاتٍ| فِي نِصْفِ دَقِيقَةٍ.", ["d"])],
  images=dict(
   a=("An empty simple reed prayer mat in a plain mudbrick room, a long blade of early sunlight sliding across the mat from a small window, no person at all.", "free"),
   b=("A plain old brass balance scale on a wooden table, one pan heaped with many small river pebbles, the other pan holding one small glowing smooth stone, both pans exactly level, dark background, no person.", "grok"),
   c=("A night sky crowded with countless stars above endless desert dunes, the dunes low in the frame, vast open space above, no person.", "free"),
   d=("A calm dark sea stretching to the horizon at first light, a simple reed pen and an open clay inkwell on a rock in the foreground, no writing, no paper, no person.", "free")),
  desc="خرج النبي ﷺ من عند جويرية رضي الله عنها بكرة وهي تذكر الله، ثم رجع بعد أن أضحى وهي جالسة، فعلّمها أربع كلمات تقال ثلاث مرات.",
  sources=["صحيح مسلم رحمه الله، رقم 2726: «لقد قلت بعدك أربع كلمات ثلاث مرات، لو وزنت بما قلت منذ اليوم لوزنتهن». الدرجة: صحيح.", "صيغة الذكر من الرواية نفسها في صحيح مسلم، كتاب الذكر والدعاء. الدرجة: صحيح."],
  tags=["سبحان الله وبحمده عدد خلقه", "أذكار الصباح", "فضل الذكر"]),

 dict(id="r05", event="دعاء الدين الذي مثل الجبل", structure=["ضائقة", "عرض صاحبي", "دعاء", "عمل"],
  title="دعاء قضاء الدين ولو كان مثل الجبل",
  blocks=[("دَيْنٌ مِثْلُ الجَبَلِ،| وَرَجُلٌ عَجَزَ عَنِ السَّدَادِ.", ["a"]),
          (f"قَالَ لَهُ عَلِيٌّ رَضِيَ اللهُ عَنْهُ:| أَلَا أُعَلِّمُكَ كَلِمَاتٍ| عَلَّمَنِيهِنَّ رَسُولُ اللهِ {NABI}؟", ["b"]),
          ("[ذ]اللَّهُمَّ اكْفِنِي بِحَلَالِكَ عَنْ حَرَامِكَ،| وَأَغْنِنِي بِفَضْلِكَ عَمَّنْ سِوَاكَ.", ["c"]),
          ("اُدْعُ بِهَا،| وَاسْعَ فِي السَّدَادِ.", ["d"])],
  images=dict(
   a=("A small man in a worn wide robe, seen from behind, bent under a heavy tied sack on his back, climbing a path at the foot of one enormous dark mountain that fills the frame above him.", "grok"),
   b=("Two broad-shouldered men in wool robes seated side by side on a mat in a plain mudbrick courtyard seen from far behind, each wearing a tightly wound turban that leaves his ears, short beard line and thick neck visible, never a draped cloth or hood, one leaning forward with bowed head, late sunlight between palm trunks.", "free"),
   c=("Two open hands raised in supplication seen from behind the man's shoulder against a bright dawn sky, wide loose sleeves, face not visible.", "free"),
   d=("Close view of a craftsman's strong hands shaping a wooden bowl with a simple hand tool, curls of wood on the bench, a few plain unmarked silver coins beside him, face out of frame.", "grok")),
  desc="جاء رجل إلى علي رضي الله عنه وقد عجز عن أداء ما عليه، فعلّمه كلمات علّمه إياهن رسول الله ﷺ، وقال: لو كان عليك مثل جبل صِير ديناً أداه الله عنك.",
  sources=["جامع الترمذي رحمه الله، رقم 3563، وقال: حديث حسن غريب. الدرجة: حسن.", "وفي الرواية نفسها أن السائل مكاتَب عجز عن كتابته، أي عن المال الذي يُعتَق بأدائه. الدرجة: حسن."],
  tags=["دعاء قضاء الدين", "دعاء الرزق", "دعاء الفرج"]),

 dict(id="r06", event="غصن الشوك في الطريق", structure=["نتيجة أولاً", "فعل", "قصد", "تطبيق"],
  title="غصن شوك واحد أدخل رجلاً الجنة",
  blocks=[("غُصْنُ شَوْكٍ| أَدْخَلَ رَجُلًا الجَنَّةَ!", ["a"]),
          ("رَآهُ عَلَى الطَّرِيقِ فَقَالَ:| وَاللهِ لَأُنَحِّيَنَّ هَذَا عَنِ المُسْلِمِينَ| لَا يُؤْذِيهِمْ.", ["b"]),
          ("فَأَزَاحَهُ،| فَشَكَرَ اللهُ لَهُ،| فَغَفَرَ لَهُ.", ["c"]),
          ("حَجَرٌ أَوْ زُجَاجٌ أَوْ مِسْمَارٌ:| أَزِحْهُ اليَوْمَ بِهَذِهِ النِّيَّةِ.", ["d"])],
  images=dict(
   a=("Close low view of a man's hand gripping a long dry thorny branch and lifting it off a dusty village path, sharp thorns in crisp focus, wide sleeve, face out of frame.", "grok"),
   b=("A man in a wide robe and turban seen from behind stopping on a narrow desert road where a large thorny branch blocks the way, small group of travellers with a donkey far behind.", "free"),
   c=("A clear open road between palm trees in golden morning light, the thorny branch now lying aside against a mudbrick wall, travellers seen from behind passing safely in the distance.", "free"),
   d=("Modern present-day quiet street at sunrise: a man's hand in a plain long sleeve picking up a jagged broken stone from the middle of the pavement, face out of frame, no signs, no cars with plates.", "grok")),
  desc="مرّ رجل بغصن شوك على الطريق فنحّاه حتى لا يؤذي المسلمين، فشكر الله له فغفر له. عمل يسير يقدر عليه كل أحد اليوم.",
  sources=["صحيح البخاري رحمه الله، رقم 652 و2472: «بينما رجل يمشي بطريق وجد غصن شوك على الطريق فأخّره، فشكر الله له، فغفر له». الدرجة: صحيح.", "صحيح مسلم رحمه الله، رقم 1914: «والله لأنحّين هذا عن المسلمين لا يؤذيهم، فأُدخل الجنة». الدرجة: صحيح."],
  tags=["إماطة الأذى عن الطريق", "أعمال تدخل الجنة", "قصص نبوية"]),

 dict(id="r07", event="خشبة الألف دينار", structure=["فعل غريب", "سبب", "مفاجأة", "قاعدة"],
  title="وضع ألف دينار في خشبة وألقاها في البحر",
  blocks=[("وَضَعَ أَلْفَ دِينَارٍ فِي خَشَبَةٍ،| وَأَلْقَاهَا فِي البَحْرِ!", ["a"]),
          ("كَانَتْ دَيْنًا جَعَلَ اللهَ كَفِيلَهُ،| وَحَلَّ المَوْعِدُ| وَلَمْ يَجِدْ سَفِينَةً.", ["b"]),
          ("وَعَلَى الشَّاطِئِ الآخَرِ| أَخَذَ الدَّائِنُ خَشَبَةً لِيُوقِدَ بِهَا،| فَلَمَّا نَشَرَهَا| وَجَدَ مَالَهُ كَامِلًا.", ["c", "d"]),
          ("مَنْ أَخَذَ أَمْوَالَ النَّاسِ| يُرِيدُ أَدَاءَهَا،| أَدَّى اللهُ عَنْهُ.", ["e"])],
  images=dict(
   a=("A strong broad-shouldered man in a dark navy wool cloak seen from behind on wave-washed rocks, wearing a tightly wound turban that leaves his ears, short beard line and thick neck visible, never a draped cloth or hood, feet planted wide in leather sandals, both arms fully extended throwing a thick rough wooden log out toward a stormy sea, spray in the air, grey dramatic sky.", "grok"),
   b=("A man seen from behind standing alone on an empty old wooden jetty searching the horizon, no ship anywhere on the wide grey sea.", "free"),
   c=("A thick rough log washed up on a quiet sandy shore in warm evening light, a man in a wide robe seen from behind bending to lift it.", "grok"),
   d=("Close view of a split wooden log on a workbench with a hollow full of plain unmarked gold coins spilling out, a hand saw beside it, sawdust, warm lamplight, no person.", "free"),
   e=("Calm golden sea at sunset with one small old wooden sailing boat with a plain sail far away, large open sky, no person visible.", "free")),
  desc="رجل ممن كان قبلنا اقترض ألف دينار وجعل الله كفيلاً، فلما حلّ الأجل ولم يجد مركباً وضع المال في خشبة واستودعها الله، فوصلت إلى صاحبها.",
  sources=["صحيح البخاري رحمه الله، رقم 2291: قصة الرجل من بني إسرائيل الذي استودع الله ألف دينار في خشبة. الدرجة: صحيح.", "صحيح البخاري رحمه الله، رقم 2387: «من أخذ أموال الناس يريد أداءها أدى الله عنه». الدرجة: صحيح."],
  tags=["قصص نبوية", "الأمانة", "قضاء الدين"]),

 dict(id="r08", event="دعاء الملك لمن دعا لأخيه بالغيب", structure=["وعد", "شرط", "جواب الملك", "تنفيذ فوري"],
  title="كيف تجعل ملكاً يقول آمين على دعائك",
  blocks=[("تُرِيدُ أَنْ يَقُولَ مَلَكٌ:| آمِينَ| عَلَى دُعَائِكَ؟", ["a"]),
          ("اُدْعُ لِأَخِيكَ| وَهُوَ لَا يَعْلَمُ.", ["b"]),
          (f"أَخْبَرَنَا النَّبِيُّ {NABI}| أَنَّ المَلَكَ المُوَكَّلَ بِهِ يَقُولُ:", ["c"]),
          ("[ذ]آمِينَ،| وَلَكَ بِمِثْلٍ.", ["c"]),
          ("تَذَكَّرِ الآنَ شَخْصًا وَاحِدًا،| وَادْعُ لَهُ.", ["d"])],
  images=dict(
   a=("Seen from behind, a broad-shouldered man wearing a tightly wound turban that leaves his ears, short beard line and thick neck visible, never a draped cloth or hood, two open hands raised in supplication at night toward a sky with one bright opening of soft light between clouds, wide wool sleeves, face not visible.", "grok"),
   b=("Through the doorway of a dim room, a man seen from behind sits on a mat with raised open hands, while outside in sunlight a distant friend walks away unaware along a path.", "free"),
   c=("Soft shafts of light breaking through high clouds over quiet desert hills before sunrise, no person, no figure, no wings, no shape of any being.", "free"),
   d=("Two men in wide robes seen from behind walking side by side toward the sunrise on a palm-lined path, one hand resting on the other's shoulder.", "grok")),
  desc="دعوة المسلم لأخيه وهو غائب مستجابة، وعند رأسه ملك موكَّل كلما دعا لأخيه بخير قال: آمين ولك بمثل. ادعُ الآن لمن تحب.",
  sources=["صحيح مسلم رحمه الله، رقم 2732: «من دعا لأخيه بظهر الغيب قال الملك الموكّل به: آمين ولك بمثل». الدرجة: صحيح.", "وأول الباب عند مسلم 2732: «ما من عبد مسلم يدعو لأخيه بظهر الغيب إلا قال الملك: ولك بمثل». الدرجة: صحيح."],
  tags=["الدعاء بظهر الغيب", "دعاء مستجاب", "حديث صحيح"]),

 dict(id="r09", event="كفارة المجلس", structure=["أمر مفاجئ", "ذكر", "أثره"],
  title="لا تقم من مجلسك قبل هذه الكلمات",
  blocks=[("لَا تَقُمِ الآنَ!| كَثُرَ الكَلَامُ فِي مَجْلِسِكُمْ.| قُلْ أَوَّلًا:", ["a"]),
          ("[ذ]سُبْحَانَكَ اللَّهُمَّ وَبِحَمْدِكَ،| أَشْهَدُ أَنْ لَا إِلَهَ إِلَّا أَنْتَ،| أَسْتَغْفِرُكَ وَأَتُوبُ إِلَيْكَ.", ["b"]),
          (f"قَالَ النَّبِيُّ {NABI}| فِيمَنْ قَالَهَا قَبْلَ أَنْ يَقُومَ:| غُفِرَ لَهُ مَا كَانَ فِي مَجْلِسِهِ ذَلِكَ.", ["c"])],
  images=dict(
   a=("View from behind the backs of three men in wide robes and wound turbans seated in a row on cushions in a lamplit room, a low copper tray of coffee cups beyond them, the middle man just beginning to rise, one hand pressing on his own knee, natural anatomy with two arms and two legs, nobody facing the camera, the far side of the room empty.", "grok"),
   b=("The same kind of lamplit room now quiet, one man seated alone seen from behind with head lowered, empty cups on the copper tray, soft window moonlight.", "free"),
   c=("An empty clean majlis at first light, cushions in order, a gentle curtain moved by the breeze, bright open doorway, no person.", "free")),
  desc="من جلس في مجلس فكثر فيه لغطه، فقال هذا الذكر قبل أن يقوم، غُفر له ما كان في مجلسه ذلك. ذكر ينتهي به كل لقاء.",
  sources=["جامع الترمذي رحمه الله، رقم 3433، وقال: حديث حسن غريب صحيح. الدرجة: صحيح.", "سنن أبي داود رحمه الله، رقم 4859، بلفظ الذكر نفسه: «كفارة لما يكون في المجلس». الدرجة: حسن صحيح."],
  tags=["كفارة المجلس", "أذكار يومية", "دعاء ختام المجلس"]),

 dict(id="r10", event="ذكر من استيقظ من الليل", structure=["موقف يومي", "ذكر طويل", "إجابة", "صلاة"],
  title="إذا استيقظت فجأة في الليل فقل هذا",
  blocks=[("اِسْتَيْقَظْتَ فَجْأَةً فِي اللَّيْلِ؟| قَبْلَ أَنْ تُمْسِكَ هَاتِفَكَ قُلْ:", ["a"]),
          ("[ذ]لَا إِلَهَ إِلَّا اللهُ| وَحْدَهُ لَا شَرِيكَ لَهُ،| لَهُ المُلْكُ وَلَهُ الحَمْدُ،| وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ.", ["b"]),
          ("[ذ]الحَمْدُ لِلَّهِ،| وَسُبْحَانَ اللهِ،| وَلَا إِلَهَ إِلَّا اللهُ،| وَاللهُ أَكْبَرُ،| وَلَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِاللهِ.", ["c"]),
          ("ثُمَّ اسْتَغْفِرْ أَوِ ادْعُ| يُسْتَجَبْ لَكَ.| وَإِنْ تَوَضَّأْتَ وَصَلَّيْتَ| قُبِلَتْ صَلَاتُكَ.", ["d"])],
  images=dict(
   a=("Modern dark bedroom at night: a man in a loose long-sleeved shirt seen from behind, just sat up on the edge of his bed, his hand reaching toward a dark phone lying face down on the bedside table, blue moonlight from the window.", "grok"),
   b=("View through a simple bedroom window at night, a full moon over quiet rooftops, thin curtain moving, no person, no minaret, no writing.", "free"),
   c=("A crowded field of stars over a silent sleeping village of low houses, one single window lit with warm light, no person.", "free"),
   d=("Close view of a man's forearm and hand catching clear running water poured from a clay jug over a stone basin by night lamplight, sleeve rolled to the elbow, face out of frame.", "grok")),
  desc="من استيقظ من الليل فقال هذا الذكر ثم قال: اللهم اغفر لي، أو دعا، استُجيب له، فإن توضأ وصلى قُبلت صلاته. لحظة تمر كل ليلة ولا ينتبه لها أكثر الناس.",
  sources=["صحيح البخاري رحمه الله، رقم 1154: «من تعارّ من الليل فقال: لا إله إلا الله وحده لا شريك له...». الدرجة: صحيح.", "تمام الرواية نفسها: «ثم قال اللهم اغفر لي أو دعا استُجيب، فإن توضأ وصلّى قُبلت صلاته». الدرجة: صحيح."],
  tags=["ذكر الاستيقاظ ليلا", "دعاء مستجاب", "قيام الليل"]),
]

STYLE = ("Vertical 9:16 full-frame photograph, main subject in the middle third, calm uncluttered area in the lower third for a caption. "
         "Cinematic photoreal documentary still, one clear subject readable at a glance on a phone, strong contrast between subject and background, "
         "warm amber light against deep teal shadows, soft 35mm film grain, crisp micro-detail.")
OLD = "Period details: early Islamic Arabia, low mudbrick houses, palm trunks, wool and linen robes, clay lamps, no domes, no minarets, no modern objects. "
SAFE = ("Every person is an adult man in wide loose clothing seen from behind or with the face completely out of frame. No visible face, no women. "
        "No text, no letters, no numbers, no logo, no watermark. No crosses, no religious symbols, no weapons, no blood, no musical instruments.")
NEGATIVE = ["any visible human face", "any woman or female figure", "any prophet, companion or angel in any form", "any text, letters, numbers, logos or watermarks",
            "crosses or cross-like shapes", "blood or an injured or suffering animal", "musical instruments", "extra fingers or fused hands", "tight clothing"]
MODERN = {"r06d", "r10a", "r10b", "r10c"}

CODEX_RULES = "\n".join([
    "أمر واحد كامل لعشرة ريلزات عمودية قصيرة: 41 صورة، ولا بطاقات ولا مصغّرات فيه، فالكتابة تُركَّب في المصنع.",
    "كل صورة عمودية 9:16 تملأ الإطار بلا حواف ولا إطار مزخرف. ولّدها بالمقاس الأصلي للأداة 941×1672 (أو أقرب مقاس 9:16 تتيحه) واحفظها بلا تكبير في مسار deliver، ولا تكتب في images/: المصنع يكبّرها ×2.",
    "لا وجه لأي إنسان: من الظهر، أو اليد وحدها والوجه خارج الإطار. ولا امرأة ولا ما يوهم امرأة، ولا ظلّ امرأة في صور جويرية رضي الله عنها (r04): المكان خالٍ تماماً.",
    "لا نبي ولا ملك ولا هيئة نور توهم شخصاً. ولا كتابة ولا أرقام ولا شعارات ولا نقوش على العملات. ولا صلبان ولا ما يشبهها (انتبه لأعمدة النوافذ والمراكب والحبال المتقاطعة).",
    "الثلث الأسفل هادئ قليل التفاصيل لأن الكتابة تُركَّب فوقه، والعنصر الرئيس في الثلث الأوسط واضح بنظرة واحدة على شاشة هاتف.",
    "الصورة a من كل ريل هي أول ما يراه المشاهد: فعل واضح في لحظة ذروته، لا وقفة ساكنة. والثياب واسعة لا تصف الجسد.",
    "الشخص الواحد يبقى بزيّه نفسه في صور ريله: صاحب العقرب r01 بعباءة صوفية بنية وعمامة رملية، والمسافر r03a بعباءة رمادية، والفلاح r03c بثوب ترابي، وصاحب الخشبة r07a وr07b بعباءة كحلية، والدائن r07c بثوب أبيض عاجي.",
    "إعادة (2026-12-23 مساءً): حُذفت من raw ست صور قُرئ فيها ما يخالف، فولّدها بوصفها الجديد مع ما بقي ناقصاً: r01b وr03b وr05b وr07a وr08a وr09a. السبب: رؤوس مغطاة بقماش منسدل توهم نساءً، وشخص بعيد كذلك، ويد مشوهة. الرجل يُعرف من ظهره بعمامة ملفوفة تظهر الأذنين والعنق.",
    "افحص كل صورة بعينك على accept قبل تسليمها، وأعد المخالف حتى ثلاث محاولات، ثم غيّر الزاوية.",
])

CLOSING = "بلا موسيقى. صُنع الصوت والصورة بمساعدة الذكاء الاصطناعي، والنص مراجَع على المصادر أدناه."
DIRECTOR = ("# AUDIO PROFILE: an Arabic storyteller with a warm, clear male voice (Charon).\n"
            "## THE SCENE: a very short vertical video that teaches one authentic benefit to someone scrolling on a phone.\n"
            "### DIRECTOR'S NOTES\nStyle: direct, warm and sincere, as if telling one friend something precious; {tone}. Full voice, never whispered, never shouted, never chanted.\n"
            "Pace: brisk and natural, no long pauses, start speaking at once.\n"
            "Language: clear classical Arabic (fusha), every letter and case ending exactly as voweled, sentence endings silent as in normal pausing.\n"
            "Read ONLY the transcript below. Do not read these notes aloud.")


# أرشيف نسخ فيسبوك (tools/facebook_kit.py): عنوانه واسم لاتيني لقصة كل ريل بالترتيب
FB_TITLE = "ريلز كنوز من السنة (10)"
FB_NAMES = ["ladghat-aqrab", "yaduka-ala-alalam", "sawt-min-sahaba", "arba-kalimat", "duaa-aldayn", "ghusn-shawk",
            "alf-dinar-fi-khashaba", "malak-yaqul-ameen", "kaffarat-almajlis", "istayqazta-laylan"]


def spoken(t):
    """نص الصوت: وقفٌ بالسكون في آخر الكتلة (بوابة النص تمنع التنوين هناك لأن المولّد ينطقه نوناً)."""
    t = re.sub(r"\s+", " ", t.replace("[ذ]", "").replace("|", " ")).strip()
    return re.sub(r"[\u064b-\u0650\u0652]+(ا?)([.!؟]*)$", lambda m: ("\u064e" if m[1] else "\u0652") + m[1] + m[2], t)


# أمر المالك 2026-12-23: قائمة واحدة تجمع الريلز. خاصة كالريلز نفسها حتى يقرر العلن.
PLAYLIST = dict(title="كنوز من السنة في أقل من دقيقة", privacy="private",
                description="أذكار وأدعية وقصص صحيحة من السنة النبوية، كل واحدة في أقل من دقيقة وبفائدة تعمل بها اليوم. المصادر ودرجاتها في وصف كل مقطع.")


# ما تغيّره مجموعة أخرى تستعمل هذا القالب (مثل ops/research/ajaib/build.py)
PERIOD, TOPIC, CREATED = {}, "فوائد قصيرة", "2026-12-23T20:15Z"


def main():
    blocks, reels, items, pub, voice, script = [], [], [], [], {}, []
    for r in REELS:
        ids = []
        used = []
        for n, (text, imgs, *speaker) in enumerate(r["blocks"], 1):
            bid = f"{r['id']}_{n}"
            ids.append(bid)
            dhikr = text.startswith("[ذ]")
            full = [f"{r['id']}{i}" for i in imgs]
            used += full
            # كتلة بلسان شخصية: كلام منقول من المصدر، ودورها يُعرّفه للحراس
            blocks.append(dict(id=bid, role=f"Q:{speaker[0]}" if speaker else "N", voice="Charon", text=spoken(text), dhikr=dhikr, imgs=full,
                               caption=[p.strip() for p in text.replace("[ذ]", "").split("|")]))
            tone = ("slow down slightly and pronounce every word of this supplication distinctly" if dhikr
                    else "the opening line lands with energy and surprise" if n == 1 else "keep the momentum")
            voice.setdefault(r["id"], []).append(dict(id=bid, voice="Charon", text=spoken(text), director=DIRECTOR.format(tone=tone)))
            script.append(f"[{bid}] N: {spoken(text)}")
        missing = {f"{r['id']}{k}" for k in r["images"]} ^ set(used)
        assert not missing, missing
        full_script = " ".join(spoken(b[0]) for b in r["blocks"])
        reels.append(dict(id=r["id"], event=r["event"], title=r["title"], structure=r["structure"], hook=blocks[-len(ids)]["text"],
                          blocks=ids, imgs=list(dict.fromkeys(used)), complete=True))
        desc = (r["desc"] + "\n\n" + CLOSING + "\n\nالمصادر:\n" + "\n".join("- " + s for s in r["sources"])
                + "\n\n" + " ".join("#" + t.replace(" ", "_") for t in r["tags"]))
        pub.append(dict(id=r["id"], file=r["id"] + ".mp4", title=r["title"], description=desc, privacy="private", tags=r["tags"], topic=r["event"],
                        short=dict(written_for_short=True, voiceover=True, script=full_script, structure=r["structure"],
                                   standalone=r["event"], text_only=False, film_seconds=0)))
        for k, (p, motion) in r["images"].items():
            name = r["id"] + k
            items.append(dict(file=f"images/{name}.jpg", prompt=f"{p} {STYLE} {'' if name in MODERN else PERIOD.get(r['id'], OLD)}{SAFE}",
                              size=[1882, 3344], native=[941, 1672], deliver=f"raw/{name}.jpg", motion=motion,
                              accept=dict(must_show=p.split(",")[0], must_not=NEGATIVE,
                                          review=["hands", "protected_faces_hidden", "no_women", "no_crosses", "no_text", "era", "artifacts"],
                                          max_attempts=3, min_sharpness=120)))
    job = dict(folder=SLUG, status="pending", created=CREATED, rules=CODEX_RULES,
               items=[{k: v for k, v in it.items() if k != "motion"} for it in items])
    out = {"codex_job.json": job, "blocks.json": blocks, "reels.json": reels, "queue_items.json": items,
           "publish.json": dict(slug=SLUG, channel="hikayat", channel_id="UC7owFa1Z0P8vv5tSzhRYfPw", reels_only=True, topic=TOPIC, series=TOPIC, playlistNew=PLAYLIST, reels=pub),
           "facebook.json": dict(title=FB_TITLE, names=dict(zip((r["id"] for r in REELS), FB_NAMES, strict=True)))}
    for name, data in out.items():
        (HERE / name).write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (HERE / "script.md").write_text("\n".join(script) + "\n", encoding="utf-8")
    vp = ROOT / "ops" / "voice" / f"{SLUG}.json"
    vp.write_text(json.dumps(dict(slug=SLUG, variants=voice), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for r in reels:
        t = " ".join(b["text"] for b in blocks if b["id"] in r["blocks"])
        print(r["id"], len(t), "حرفاً،", len(HARAKAT.sub("", t).split()), "كلمة،", len(r["imgs"]), "صور")
    print(len(items), "صورة؛ للتحريك:", sum(i["motion"] == "grok" for i in items))
    # كل حراس النص والبيانات قبل أي صوت أو صورة، لا عند الرفع (أمر المالك 2026-12-24)
    import subprocess
    import sys
    subprocess.run([sys.executable, str(Path(__file__).resolve().parents[3] / "tools" / "reels_text_gate.py"), str(HERE)], check=True)


if __name__ == "__main__":
    main()
