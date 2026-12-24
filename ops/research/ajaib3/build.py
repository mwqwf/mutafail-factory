# -*- coding: utf-8 -*-
"""الدفعة الثالثة من ريلز «عجائب من التاريخ» (طلب المالك 2026-12-24: «4 أخرى أقوى وأكثر إبهاراً وجودة ومهيأة لانتشار فيروسي»).

يستعمل إعداد الدفعة الأولى ops/research/ajaib/build.py (الموضوع والقائمة والإخراج) بنصوص هذه الدفعة.
    python3 ops/research/ajaib3/build.py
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
TURBAN = "tightly wound turban that leaves his ears and neck visible from directly behind, never a draped cloth or hood"

MEN = "men in coarse wide robes and wound turbans, all seen from directly behind"
SAILORS = "a small group of sailors in rough wide tunics and wound turbans, all seen from directly behind, holding burning torches"
BEAST = "a large four-legged beast completely covered from top to ground in extremely long thick dark shaggy hair, no visible face, eyes or mouth, natural heavy weight"
GIANT = "a colossal broad man seen only from behind, dark shapeless wide cloak, thick iron chains around his wrists drawn up to his neck and around his legs, his size dwarfing the hall"
DIMASHQI = f"a slim craftsman in a soot-stained rust-brown wide robe and a grey {TURBAN}"
TOWER = "gigantic wooden siege tower on wheels, five storeys high, covered in wet hides and mud, taller than the city wall"

SAHIL = "Period details: seventh century, wild empty Red Sea coast with pale sand and dark rocky mountains, no buildings, no modern objects. "
JAZIRA = "Period details: seventh century, remote volcanic island in a dark sea, wooden sailing ship with one plain triangular sail, windowless rough stone hall without any symbol or decoration, no modern objects. "
MADINA = "Period details: seventh century, green oasis of palm trees with low mudbrick houses between dark lava hills, no domes, no minarets, no modern objects. "
AKKA = "Period details: twelfth-century walled stone port city on the sea, torches, plain cream tents, no banners, no emblems, no modern objects. "

REELS = [
 dict(id="c01", event="حوت العنبر وثلاثمئة جائع", structure=["مشهد مستحيل", "جوع", "تلّ على الشاطئ", "كشف", "قياس الحجم", "رزق"], period=SAHIL,
  title="13 رجلاً جلسوا داخل عين واحدة! ما هذا المخلوق؟",
  blocks=[("ثَلَاثَةَ عَشَرَ رَجُلًا| جَلَسُوا فِي تَجْوِيفِ| عَيْنٍ وَاحِدَةٍ!", ["a"]),
          ("قَبْلَهَا كَانَ ثَلَاثُمِئَةٍ مِنَ الصَّحَابَةِ| رَضِيَ اللهُ عَنْهُمْ| عَلَى سَاحِلِ البَحْرِ،| وَقَدِ اشْتَدَّ بِهِمُ الجُوعُ.", ["b"]),
          ("نَصِيبُ الرَّجُلِ مِنْهُمْ| تَمْرَةٌ وَاحِدَةٌ فِي اليَوْمِ!", ["c"]),
          ("وَفَجْأَةً| رَأَوْا عَلَى الشَّاطِئِ| شَيْئًا كَالتَّلِّ الضَّخْمِ!", ["d"]),
          ("اقْتَرَبُوا مِنْهُ،| فَإِذَا هُوَ حُوتٌ هَائِلٌ| أَلْقَاهُ البَحْرُ!", ["e"]),
          ("أَكَلَ مِنْهُ الجَيْشُ كُلُّهُ| شَهْرًا كَامِلًا!", ["f"]),
          ("وَنَصَبَ أَبُو عُبَيْدَةَ رَضِيَ اللهُ عَنْهُ| ضِلَعًا مِنْ أَضْلَاعِهِ،| فَمَرَّ مِنْ تَحْتِهِ| أَعْظَمُ جَمَلٍ مَعَهُمْ!", ["g"]),
          (f"وَلَمَّا أَخْبَرُوا النَّبِيَّ {NABI}| قَالَ: هُوَ رِزْقٌ| أَخْرَجَهُ اللهُ لَكُمْ.", ["h"]),
          ("لَمْ يَجِدُوا طَعَامًا فِي البَرِّ،| فَجَاءَهُمْ رِزْقُهُمْ| مِنْ قَلْبِ البَحْرِ!", ["i"])],
  images=dict(
   a=(f"Mind-bending scale shot: a row of thirteen {MEN}, sitting side by side inside one enormous rounded hollow of pale bone, like a cave in a colossal whale skull on a beach, looking out at the bright sea, sunbeams and sea mist around them.", "grok"),
   b=(f"Wide view: a long exhausted column of {MEN}, walking slowly along an endless empty shore between dark mountains and a glittering sea, heat haze, small under a huge sky.", "grok"),
   c=("Extreme close view of one single dry date lying in the middle of a man's open dusty palm, hard sunlight, blurred empty desert behind, face out of frame.", "grok"),
   d=("A vast dark rounded shape as big as a hill lying on a misty shore at dawn, waves bursting against it, its nature not yet clear, tiny human figures seen from behind far in front of it.", "grok"),
   e=("Side view, low angle: an entire beached sperm whale lying on its belly along the shore like a dark grey wall, square blunt head, long narrow lower jaw, small closed eye, flipper and tail fluke clearly visible in the distance, wrinkled slate-grey wet skin with no wound and no blood; a few " + MEN + " stand tiny in front of it, sea spray and golden light. Unmistakably a whale, horizontal body, never an upright or rounded isolated shape.", "grok"),
   f=("Night camp on the shore: dozens of small cooking fires with clay pots and steam stretching along the beach, dark sea and stars, the huge arching silhouette of whale ribs rising behind the camp, no person near the camera.", "grok"),
   g=("Epic low angle: one single clean white whale rib, a simple smooth curved bone of even thickness without any branch or horn, both ends set in the sand so it forms a tall plain arch; a very tall saddled camel walks through under it with plenty of space above, no person, huge rising sun behind the arch, sand glowing.", "grok"),
   h=("First light over a green oasis with thousands of palm trees and low mudbrick houses, a small caravan of loaded camels arriving on the path, seen from far behind.", "grok"),
   i=("A single powerful wave rising and breaking toward the camera at sunrise, light shining through the green water, the enormous shadow of a whale gliding inside the depth, no person.", "grok")),
  desc="خرج ثلاثمئة من الصحابة رضي الله عنهم مع أبي عبيدة رضي الله عنه، فنفد طعامهم على ساحل البحر حتى صار نصيب الرجل تمرة. ثم رأوا على الشاطئ شيئاً كالتلّ. فما هو؟ وكيف جلس ثلاثة عشر رجلاً في موضع عينه؟",
  sources=["صحيح مسلم، رقم 1935، عن جابر بن عبد الله رضي الله عنه. الدرجة: صحيح. وفيه التمرة، والإقامة شهراً، وجلوس ثلاثة عشر رجلاً في وقب عينه، ومرور أعظم بعير تحت ضلعه، وقول النبي ﷺ: هو رزق أخرجه الله لكم.",
           "صحيح الإمام البخاري رحمه الله، رقم 4361، عن جابر رضي الله عنه. الدرجة: صحيح. وفيه أنهم أكلوا منه نصف شهر، والعدد مختلف بين الروايات."],
  tags=["حوت العنبر", "سرية الخبط", "رزق من البحر", "قصص عجيبة"]),

 dict(id="c02", event="جزيرة الجسّاسة وتميم الداري", structure=["سجين مجهول", "ضياع", "مخلوق", "كلام", "سؤال غريب", "كشف الهوية", "حماية"], period=JAZIRA,
  title="جزيرة مجهولة فيها رجل مقيّد ينتظر الخروج!",
  blocks=[("فِي جَزِيرَةٍ مَجْهُولَةٍ| رَجُلٌ مُقَيَّدٌ بِالحَدِيدِ| يَنْتَظِرُ الخُرُوجَ!", ["a"]),
          ("تَاهَتْ سَفِينَةٌ فِي البَحْرِ| شَهْرًا كَامِلًا،| وَفِيهَا تَمِيمٌ الدَّارِيُّ رَضِيَ اللهُ عَنْهُ| وَثَلَاثُونَ رَجُلًا.", ["b"]),
          ("ثُمَّ نَزَلُوا جَزِيرَةً| عِنْدَ غُرُوبِ الشَّمْسِ.", ["c"]),
          ("فَلَقِيَتْهُمْ دَابَّةٌ كَثِيرَةُ الشَّعَرِ،| لَا يُعْرَفُ وَجْهُهَا مِنْ ظَهْرِهَا!", ["d"]),
          ("قَالُوا: مَا أَنْتِ؟| فَتَكَلَّمَتْ وَقَالَتْ:| أَنَا الجَسَّاسَةُ!", ["e"]),
          ("انْطَلِقُوا إِلَى هَذَا الرَّجُلِ،| فَإِنَّهُ مُشْتَاقٌ| إِلَى خَبَرِكُمْ!", ["f"]),
          ("فَأَسْرَعُوا إِلَيْهِ،| فَإِذَا أَعْظَمُ إِنْسَانٍ رَأَوْهُ قَطُّ،| مَشْدُودٌ بِالحَدِيدِ!", ["g"]),
          ("سَأَلَهُمْ:| هَلْ فِي بُحَيْرَةِ طَبَرِيَّةَ مَاءٌ؟| قَالُوا: هِيَ كَثِيرَةُ المَاءِ.", ["h"]),
          ("قَالَ:| يُوشِكُ مَاؤُهَا أَنْ يَذْهَبَ!", ["i"]),
          ("ثُمَّ كَشَفَ لَهُمْ مَنْ هُوَ:| إِنَّهُ المَسِيحُ الدَّجَّالُ!", ["a"]),
          ("يَدْخُلُ كُلَّ بَلَدٍ| إِلَّا مَكَّةَ وَالمَدِينَةَ،| فَالمَلَائِكَةُ تَحْرُسُهُمَا.", ["j"]),
          (f"قِصَّةٌ حَدَّثَ بِهَا النَّبِيُّ {NABI} أَصْحَابَهُ،| فَاسْتَعِذْ بِاللهِ مِنْ فِتْنَتِهِ| فِي آخِرِ كُلِّ صَلَاةٍ.", ["k"])],
  images=dict(
   a=(f"Terrifying scale, low angle: {GIANT}, sitting in the centre of a huge dark rough stone hall, one shaft of cold light falling on his back and the massive taut chains fixed to the floor, dust in the air.", "grok"),
   b=("A small wooden ship with one plain triangular sail climbing the face of an enormous black storm wave at night, lightning far behind the clouds, foam flying, no person visible.", "grok"),
   c=("A small rowing boat landing on the black sand of a jagged volcanic island at blood-red sunset, the ship waiting behind on dark water, " + SAILORS + ", stepping ashore.", "grok"),
   d=(f"Horror-mystery: {BEAST}, standing in the misty mouth of a black rock pass, long hair swaying, back-lit by the last red light, facing the camera or facing away, impossible to tell.", "grok"),
   e=("Night in the misty rock pass: " + SAILORS + ", leaning back in alarm; in front of them stands " + BEAST + ", low and long like a huge ox on four legs, its back horizontal, not taller than the men, never upright, never human-shaped; torchlight shines on its long hair. No building and no sail.", "grok"),
   f=("A lonely huge rough stone building without windows on a black hill under a cold moon, one narrow dark doorway with a faint red glow inside, a stony path leading up to it, no person, no symbol on the building.", "grok"),
   g=(f"View from behind {SAILORS}, standing tiny in a tall doorway, looking at {GIANT}, sitting far inside the hall, his shadow covering the whole wall.", "grok"),
   h=("A wide calm blue lake between green hills at sunrise seen from above, full of clear water to its shores, birds crossing, no person, no building.", "grok"),
   i=("The bed of a great lake almost completely dry: endless cracked mud between green-brown hills, one last thin strip of water shining in the middle, an old wooden boat lying on the dry ground, no person.", "grok"),
   j=("A narrow pass between two dark rocky mountains filled with a brilliant wall of pure white light pouring down from the sky, a green oasis of palms safe behind it, no figure and no person.", "grok"),
   k=("A simple woven prayer mat with no pattern on a mudbrick floor before dawn, a soft beam of light from a small opening falling on it, calm, no person.", "free")),
  desc="تاهت سفينة تميم الداري رضي الله عنه شهراً في البحر، ثم نزل ومن معه جزيرة فيها دابة تكلمت، ورجل مشدود بالحديد يسأل عن أخبار العالم. حدّث النبي ﷺ أصحابه بهذه القصة على المنبر.\nوكان ﷺ يأمر بالاستعاذة من فتنة المسيح الدجال بعد التشهد.",
  sources=["صحيح مسلم، رقم 2942، حديث الجسّاسة عن فاطمة بنت قيس رضي الله عنها. الدرجة: صحيح. والحوار مختصر من لفظ الحديث، وتمامه فيه.",
           "صحيح مسلم، رقم 588، عن أبي هريرة رضي الله عنه: الأمر بالاستعاذة من أربع بعد التشهد، ومنها فتنة المسيح الدجال. الدرجة: صحيح.",
           "الصور تخيّل للأجواء وليست وصفاً لهيئة أحد."],
  tags=["الجساسة", "المسيح الدجال", "حديث الجساسة", "علامات الساعة"]),

 dict(id="c03", event="المطر الذي أحاط بالمدينة", structure=["مشهد مستحيل", "قحط", "دعاء", "سحابة", "طوفان", "دعاء ثانٍ", "انشقاق السحاب"], period=MADINA,
  title="مدينة تحت الشمس والمطر حولها من كل جهة!",
  blocks=[("مَدِينَةٌ تَحْتَ الشَّمْسِ،| وَالمَطَرُ حَوْلَهَا| مِنْ كُلِّ جِهَةٍ!", ["a"]),
          ("قَبْلَهَا بِأُسْبُوعٍ| كَانَ القَحْطُ| قَدْ أَهْلَكَ المَوَاشِيَ.", ["b"]),
          (f"فَدَخَلَ رَجُلٌ المَسْجِدَ| وَالنَّبِيُّ {NABI} يَخْطُبُ،| فَقَالَ: ادْعُ اللهَ| أَنْ يُغِيثَنَا.", ["c"]),
          (f"فَرَفَعَ {NABI} يَدَيْهِ وَدَعَا،| وَمَا فِي السَّمَاءِ| قِطْعَةُ سَحَابٍ!", ["d"]),
          ("فَطَلَعَتْ مِنْ وَرَاءِ الجَبَلِ| سَحَابَةٌ مِثْلُ التُّرْسِ.", ["e"]),
          ("فَلَمَّا تَوَسَّطَتِ السَّمَاءَ| انْتَشَرَتْ،| ثُمَّ أَمْطَرَتْ!", ["f"]),
          ("وَلَمْ يَرَوُا الشَّمْسَ| أُسْبُوعًا كَامِلًا!", ["g"]),
          ("وَفِي الجُمُعَةِ التَّالِيَةِ| دَخَلَ رَجُلٌ وَقَالَ:| ادْعُ اللهَ| أَنْ يُمْسِكَهَا عَنَّا!", ["h"]),
          (f"فَرَفَعَ {NABI} يَدَيْهِ وَقَالَ:| اللَّهُمَّ حَوَالَيْنَا وَلَا عَلَيْنَا.", ["g", "i"]),
          ("فَانْشَقَّ السَّحَابُ عَنِ المَدِينَةِ،| وَخَرَجُوا| يَمْشُونَ فِي الشَّمْسِ!", ["j", "a"]),
          ("جَاءَ المَطَرُ بِدُعَاءٍ،| وَانْصَرَفَ بِدُعَاءٍ،| فَلَا تَسْتَصْغِرْ دُعَاءَكَ.", ["k"])],
  images=dict(
   a=("Impossible spectacle from high above: a perfect circular opening in a gigantic black storm, golden sunlight falling only on a green oasis town of palms and low mudbrick houses in its centre, dense walls of grey rain standing all around it on every side.", "grok"),
   b=("A parched valley under a white burning sky: cracked earth, a dry well with a leaning rope, withered palm trunks, three thin living goats standing in the little shade, no person.", "grok"),
   c=("A man in a dusty travel robe and wound turban seen from directly behind, stopping in the bright doorway of a simple mosque built of palm trunks and mudbrick, rows of seated men seen from behind inside, the front of the hall hidden by strong light.", "grok"),
   d=("Looking straight up between the tops of tall palms at an absolutely empty blazing blue sky, hard sun, not a single cloud, no person.", "grok"),
   e=("One small round shield-shaped white cloud rising alone from behind a dark rocky hill into an empty blue sky, its edge shining, low mudbrick houses and palms below, no person.", "grok"),
   f=("Time-lapse feeling: a colossal cloud exploding outward across the whole sky above an oasis, its dark belly bursting into the first heavy curtain of rain, huge drops striking dry dust close to the camera, no person.", "grok"),
   g=("Torrential rain at night over a mudbrick oasis town, brown water rushing down the lane between the houses and the palm trunks, lightning in the clouds, no person.", "grok"),
   h=("A man in a soaked wide robe and wound turban seen from directly behind, standing in the doorway of a simple palm-trunk mosque, heavy rain pouring behind and around the doorway, water streaming from the palm roof.", "grok"),
   i=("The black storm ceiling seen from below, a first thin blade of golden light cutting straight through it above the palms, rain still falling on both sides, no person.", "grok"),
   j=(f"Several {MEN}, walking out along a wet shining lane into dazzling sunlight, puddles reflecting blue sky, while a wall of dark rain stands far beyond the last houses.", "grok"),
   k=("Close view of a man's two open palms raised in supplication, wet with raindrops, golden sun breaking through dark clouds behind them, face out of frame.", "grok")),
  desc="دخل رجل المسجد يشكو القحط والنبي ﷺ يخطب، فدعا وما في السماء سحابة. ثم لم يروا الشمس أسبوعاً! فماذا حدث في الجمعة التالية؟\nصلّى الله على نبيّنا محمد ﷺ.",
  sources=["صحيح الإمام البخاري رحمه الله، رقم 1013، وصحيح مسلم، رقم 897، عن أنس بن مالك رضي الله عنه. الدرجة: صحيح. وفيهما السحابة مثل الترس، ودعاء «اللهم حوالينا ولا علينا»، وخروجهم يمشون في الشمس.",
           "صحيح الإمام البخاري رحمه الله، رقم 933، عن أنس رضي الله عنه. الدرجة: صحيح. وفيه انفراج السحاب حتى صارت المدينة مثل الجوبة، أي فتحة وسط السحاب.",
           "صحيح الإمام البخاري رحمه الله، رقم 1021، عن أنس رضي الله عنه: كانت تمطر حول المدينة ولا تمطر فيها قطرة. الدرجة: صحيح."],
  tags=["نزول المطر", "الدعاء", "اللهم حوالينا ولا علينا", "قصص عجيبة"]),

 dict(id="c04", event="الدمشقي وأبراج عكا", structure=["سخرية", "ثلاثة وحوش", "يأس", "رجل ملوم", "خدعة", "اشتعال", "رفض المكافأة"], period=AKKA,
  title="رماهم بقدور لا تشتعل… ثم احترقت أبراج عكا الثلاثة!",
  blocks=[("رَمَاهُمْ بِقُدُورٍ لَا تَشْتَعِلُ،| فَرَقَصُوا سَاخِرِينَ!| وَلَمْ يَعْرِفُوا الخُدْعَةَ.", ["a"]),
          ("ثَلَاثَةُ أَبْرَاجٍ عِمْلَاقَةٍ| تَزْحَفُ نَحْوَ أَسْوَارِ عَكَّا،| فِي حِصَارِهَا| أَيَّامَ صَلَاحِ الدِّينِ رَحِمَهُ اللهُ.", ["b"]),
          ("غُطِّيَتْ بِالجُلُودِ وَالطِّينِ،| فَلَمْ تُؤَثِّرْ فِيهَا النَّارُ!", ["c"]),
          ("وَأَيْقَنَ أَهْلُ المَدِينَةِ| أَنَّهَا سَتَسْقُطُ.", ["d"]),
          ("إِلَّا رَجُلًا مِنْ دِمَشْقَ،| كَانَ النَّاسُ يَلُومُونَهُ| عَلَى وَلَعِهِ بِعُلُومِ النَّارِ!", ["e"]),
          ("قَالَ: أَنَا أُحْرِقُهَا!| فَرَمَى قِدْرًا بَعْدَ قِدْرٍ،| وَلَا شَيْءَ يَشْتَعِلُ!", ["f"]),
          ("وَالحَقِيقَةُ| أَنَّ البُرْجَ كَانَ يَتَشَرَّبُ| خَلْطَتَهُ فِي صَمْتٍ!", ["g"]),
          ("ثُمَّ رَمَى قِدْرًا أُخْرَى،| وَهَذِهِ المَرَّةَ| فِيهَا النَّارُ!", ["h"]),
          ("فَاشْتَعَلَ البُرْجُ الأَوَّلُ،| ثُمَّ الثَّانِي،| ثُمَّ الثَّالِثُ!", ["i"]),
          ("وَعَرَضَ عَلَيْهِ صَلَاحُ الدِّينِ رَحِمَهُ اللهُ| أَمْوَالًا كَثِيرَةً،| فَلَمْ يَأْخُذْ شَيْئًا!", ["j"]),
          ("وَقَالَ:| إِنَّمَا عَمِلْتُهُ لِلهِ،| وَلَا أُرِيدُ الجَزَاءَ| إِلَّا مِنْهُ.", ["k"])],
  images=dict(
   a=(f"Explosive low angle at the instant of impact: a big round clay pot with a narrow neck and two handles, clearly recognisable as pottery, bursting into flying terracotta shards against the front of a {TOWER}, a great splash of dark oily liquid spreading over the wet hides, no fire anywhere, dramatic sunset light, the tower filling the frame, no person visible.", "grok"),
   b=(f"Epic wide view: three {TOWER}s standing in a row on the plain and rolling toward the walls of a stone port city, dust clouds, sea and red sky behind, tiny people far below.", "grok"),
   c=(f"Close view up the front of a {TOWER}: burning arrows and small flames dying out on the wet hides and mud, thick smoke, the tower untouched, no person.", "grok"),
   d=("On top of a stone city wall: a line of defenders in plain cloaks and wound turbans seen from directly behind, completely still, the enormous shadow of a siege tower falling over all of them.", "grok"),
   e=(f"Night workshop: {DIMASHQI}, seen from exactly behind with his head straight and upright, no cheek, no jaw and no beard visible from any side, standing at a wooden table crowded with plain clay pots, copper vessels and powders, small coloured flames lighting the dark room.", "grok"),
   f=("Side view of a big wooden catapult on a stone city wall at the instant its arm swings up, a clay pot leaving the sling, ropes whipping, dust, no fire, no person visible.", "grok"),
   g=("Extreme close view of thick dark shining liquid slowly soaking into rough wooden beams and wet hides, dripping between the planks, broken clay pieces stuck in it, no person.", "grok"),
   h=("Night: a single clay pot full of blazing fire crossing the black sky like a comet above the city wall, leaving a bright trail of sparks, a huge dark siege tower waiting ahead, no person.", "grok"),
   i=(f"Breathtaking night view: three empty {TOWER}s with straight vertical box-like sides exactly like the tower of c04a, standing in a row on the open plain OUTSIDE the stone city wall, all three blazing from wheels to top, sparks rising to the stars, orange light on the wall and the sea, no person, no pyramid shape, no bare crossed beams.", "grok"),
   j=("Close view inside a tent: an open wooden chest full of plain unmarked gold coins in lamplight, a soot-stained man's open palm gently pushing it away, face out of frame.", "grok"),
   k=(f"{DIMASHQI}, seen from directly behind, walking away alone along the top of a stone sea wall toward a huge sunrise over the sea, thin smoke far behind him.", "grok")),
  desc="ثلاثة أبراج أعلى من أسوار عكا لا تؤثر فيها النار، ورجل من دمشق كان الناس يلومونه على ولعه بعلوم النار. رمى قدوراً لا تشتعل فسخروا منه، ثم انكشفت الخدعة.\nوالقصة وقعت في حصار عكا سنة 586هـ.",
  sources=["الكامل في التاريخ لابن الأثير رحمه الله، ج 12 ص 45–47، سنة 586هـ، وهو مؤرّخ معاصر للحصار. وفيه الأبراج الثلاثة، والقدور التي لا نار فيها، ورقص من فوق البرج، ورفض المكافأة.",
           "قوله «إنما عملته لله تعالى ولا أريد الجزاء إلا منه» منقول من الموضع نفسه، وبقية الحوار بمعناه."],
  tags=["أبراج عكا", "تاريخ المسلمين", "حصار عكا", "قصص تاريخية"]),
]

q.HERE, q.SLUG, q.REELS = HERE, "ajaib3", REELS
q.FB_TITLE = "ريلز عجائب من تاريخ المسلمين: الدفعة الثالثة (4)"
q.FB_NAMES = ["hut-alanbar", "jazirat-aljassasa", "matar-almadina", "abraj-akka"]
q.PERIOD = {r["id"]: r["period"] for r in REELS}
q.CREATED = "2026-12-24T14:10Z"
_N = sum(len(r["images"]) for r in REELS)
q.CODEX_RULES = "\n".join([
    f"أمر واحد كامل لأربعة ريلز قصصية عمودية: {_N} صورة، ولا بطاقات ولا مصغّرات فيه، فالكتابة تُركَّب في المصنع.",
    "المستوى المطلوب لقطة من فيلم ضخم الميزانية: مقياس هائل يظهر بمقارنة شيء صغير بشيء عملاق، وضوء واحد قوي الاتجاه، وعمق بطبقات (قريب ومتوسط وبعيد)، وغبار أو رذاذ أو دخان في الضوء. لا صورة مسطحة ولا خالية من نقطة جذب.",
    "كل صورة عمودية 9:16 تملأ الإطار بلا حواف. ولّدها بالمقاس الأصلي للأداة 941×1672 (أو أقرب مقاس 9:16 تتيحه) واحفظها بلا تكبير في مسار deliver، ولا تكتب في images/: المصنع يكبّرها ×2.",
    "الصورة a من كل ريل هي أول ما يراه المشاهد في الثانية الأولى، وهي أهم صورة في ريلها. ولّد لها ثلاث نسخ على الأقل واحفظ الأقوى على شاشة هاتف صغيرة.",
    "لا وجه لأي إنسان: من الظهر تماماً والرأس مستقيم إلى الأمام فلا يظهر خد ولا لحية من الجانب، أو اليد وحدها والوجه خارج الإطار. ولا امرأة ولا ما يوهمها. الرجل يُعرف من ظهره بعمامة ملفوفة تظهر الأذنين والعنق، لا بقماش منسدل.",
    "لا كتابة ولا أرقام ولا شعارات ولا رايات ولا نقوش على العملات. ولا صلبان ولا ما يشبهها: السفن بشراع مثلث واحد بلا عارضة متقاطعة مع الصاري، والأبراج والمنجنيق بلا أخشاب متصالبة بارزة، ومبنى الجزيرة في c02 حجر أصمّ بلا أي رمز ولا نافذة.",
    "لا جثة إنسان ولا دم ولا جرح ولا لحم مقطوع. حوت c01 سليم الجلد في صورة e، وعظام نظيفة بيضاء في a وf وg. ولا إنسان في النار أو قربها في c04.",
    "الرجل المقيّد في c02 من الظهر وحده كتلة ضخمة معتمة بعباءة، لا وجه ولا عين ولا شعر ولا ملامح ولا قرون. والدابة كلها شعر طويل بلا وجه ولا عين ولا فم، ولا تشبه امرأة ولا إنساناً.",
    "في c03 لا يظهر أي شخص في صدر المسجد ولا على منبر ولا ظله ولا يداه: ضوء قوي يملأ الصدر. ولا ملاك ولا هيئة شخص في الضوء في c02j.",
    "الثلث الأسفل هادئ قليل التفاصيل لأن الكتابة تُركَّب فوقه، والمشهد الليلي مضاء بما يكفي ليُقرأ، والثياب واسعة لا تصف الجسد.",
    "لا أدوات حديثة: لا زجاج في الفوانيس ولا أسنّة معدنية ولا قوارير زجاجية في معمل c04e، بل فخار ونحاس.",
    "الشخص الواحد يبقى بزيّه نفسه في صور ريله: الدمشقي c04 بثوب بني محمرّ عليه سخام وعمامة رمادية، والبحّارة c02 بقمصان خشنة وعمائم ملفوفة.",
    "المولَّد في الجولة الأولى مقبول كله إلا ست صور حُذفت من raw/ فتُعاد وحدها: c01e لم يُفهم أنه حوت، وc01g ضلع له قرن، وc02e الدابة واقفة كإنسان، وc04a القدر كأنها كرة، وc04e ظهر خد الرجل، وc04i أبراج كالأهرام داخل السور. لا تلمس الصور الباقية.",
    "افحص كل صورة بعينك على accept قبل تسليمها، وأعد المخالف حتى ثلاث محاولات، ثم غيّر الزاوية.",
])

# كلمات مفتاحية تُلوَّن بالذهبي في الكتابة، وتُطابَق بلا تشكيل ولا علامات
ACCENT = {w: 1 for w in """
واحدة ثلاثمئة الجوع تمرة الضخم حوت هائل شهرا ضلعا جمل رزق رزقهم البحر مقيد بالحديد تاهت ثلاثون جزيرة دابة فتكلمت الجساسة أعظم إنسان مشدود
طبرية يذهب الدجال مكة والمدينة فتنته الشمس والمطر القحط يغيثنا سحاب سحابة الترس أمطرت أسبوعا يمسكها حوالينا علينا فانشق دعاءك
تشتعل الخدعة عملاقة النار ستسقط دمشق أحرقها يتشرب فاشتعل الأول الثاني الثالث أموالا لله
""".split()}


def finish():
    """يضيف إلى الناتج الكلمات الملوّنة وضربة التقريب في الثانية الأولى."""
    strip = lambda t: re.sub(r"[^\u0621-\u063a\u0641-\u064a ]", "", t)  # noqa: E731
    path = HERE / "blocks.json"
    blocks = json.loads(path.read_text(encoding="utf-8"))
    for b in blocks:
        b["accent"] = [w for c in b["caption"] for w in c.split() if strip(w) in ACCENT]
    path.write_text(json.dumps(blocks, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    path = HERE / "reels.json"
    reels = [dict(r, punch=True) for r in json.loads(path.read_text(encoding="utf-8"))]
    path.write_text(json.dumps(reels, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    q.main()
    finish()
