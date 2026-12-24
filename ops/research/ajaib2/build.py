# -*- coding: utf-8 -*-
"""الدفعة الثانية من ريلز «عجائب من التاريخ» (طلب المالك 2026-12-24: «استثنائية وتخطف المشاهد من أول ثانية»).

يستعمل إعداد الدفعة الأولى ops/research/ajaib/build.py (الموضوع والقائمة والإخراج) بنصوص هذه الدفعة.
    python3 ops/research/ajaib2/build.py
"""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("ajaib_build", HERE.parent / "ajaib" / "build.py")
a = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(a)
q, NABI = a.q, a.NABI
# بلا ذكر اللحية: ذكرها في الدفعة الأولى أظهر جانب الوجه وأسقط مقطعين عند التحريك
TURBAN = "tightly wound turban that leaves his ears and thick neck visible from directly behind, never a draped cloth or hood"

RAI = f"a lean shepherd in a coarse undyed brown wool robe and a dusty cream {TURBAN}, holding a plain straight wooden staff"
NAQB = f"a broad-shouldered soldier in a plain dark grey wool cloak over a knee-length mail coat, and a charcoal {TURBAN}"
WOLF = "one large grey Arabian wolf with thick fur, amber eyes and natural anatomy"
NAJD = "Period details: seventh-century Arabian valley with acacia trees and dark rocks, no buildings unless asked, no modern objects. "
HISN = "Period details: early eighth-century stone frontier fortress on a rocky mountain, square towers, torches, goat-hair tents, no banners, no modern objects. "
FATIH = "Period details: spring of 1453, green hills above a narrow sea inlet, Ottoman wooden galleys with a single mast and one plain cream triangular sail, men in wound turbans and wide robes seen from behind, no banners, no domes, no church, no modern objects. "

REELS = [
 dict(id="b01", event="الذئب الذي كلّم الراعي", structure=["عجيبة", "خطف", "عتاب", "أعجب منها", "تصديق"], period=NAJD,
  title="ذئب جلس أمام راعٍ وكلّمه بأعجب خبر!",
  blocks=[("ذِئْبٌ| جَلَسَ أَمَامَ رَاعٍ| وَكَلَّمَهُ!", ["a"]),
          ("خَطَفَ شَاةً مِنْ غَنَمِهِ،| فَلَحِقَهُ الرَّاعِي| وَانْتَزَعَهَا مِنْهُ.", ["b"]),
          ("فَجَلَسَ الذِّئْبُ وَقَالَ:| أَلَا تَتَّقِي اللهَ؟| تَنْزِعُ مِنِّي رِزْقًا| سَاقَهُ اللهُ إِلَيَّ!", ["c"]),
          ("قَالَ الرَّاعِي:| يَا عَجَبِي!| ذِئْبٌ يُكَلِّمُنِي!", ["d"]),
          ("فَقَالَ الذِّئْبُ:| أَلَا أُخْبِرُكَ| بِأَعْجَبَ مِنْ ذَلِكَ؟", ["e"]),
          (f"مُحَمَّدٌ {NABI}| بِيَثْرِبَ،| يُخْبِرُ النَّاسَ بِأَنْبَاءِ مَا قَدْ سَبَقَ!", ["f"]),
          ("فَسَاقَ الرَّاعِي غَنَمَهُ| حَتَّى دَخَلَ المَدِينَةَ،", ["g"]),
          (f"وَأَخْبَرَ رَسُولَ اللهِ {NABI}،| فَجَمَعَ النَّاسَ| لِيَسْمَعُوا مِنْهُ.", ["h"]),
          (f"ثُمَّ قَالَ {NABI}:| صَدَقَ وَالَّذِي نَفْسِي بِيَدِهِ،", ["h"]),
          ("لَا تَقُومُ السَّاعَةُ| حَتَّى يُكَلِّمَ السِّبَاعُ الإِنْسَ.", ["i"])],
  images=dict(
   a=(f"Low angle, close: {WOLF} sitting upright on its haunches like a person waiting to speak, staring straight ahead with its mouth slightly open, one metre in front of {RAI}, who is seen from behind at the edge of the frame, dusk light, breath visible in the cold air.", "grok"),
   b=(f"Full-speed chase across a stony valley: {RAI}, seen from behind, running hard with robe flying after {WOLF}, a frightened white sheep standing free between them, unhurt, dust in the air, no blood, no contact.", "grok"),
   c=(f"Tight front portrait of {WOLF} sitting on its haunches on a dark rock, looking directly into the camera with an intelligent reproachful stare, jaw slightly open, fur moving in the wind, no person.", "grok"),
   d=(f"Seen from behind: {RAI}, stepping back in shock with both open hands raised, his staff falling to the ground, {WOLF} sitting calmly facing him a few steps away.", "grok"),
   e=(f"Side silhouette of {WOLF} sitting on a high rock, head turned toward the camera, a huge full moon rising behind it, no person.", "grok"),
   f=("Wide view from a rocky ridge at first light over a distant green oasis of thousands of palm trees with low mudbrick houses, sun rays breaking over dark lava hills, no person.", "grok"),
   g=(f"{RAI}, seen from behind, hurrying a flock of white and brown sheep along a dusty path toward low mudbrick houses among palm trees, morning sun ahead.", "grok"),
   h=("Rows of men in wide robes and wound turbans, all seen from behind, sitting closely together on the ground of an open courtyard with plain palm-trunk pillars and a palm-frond roof, all in the same rows and nobody standing or facing them, the front of the courtyard empty and washed in soft daylight.", "free"),
   i=(f"{WOLF}, walking away along a mountain ridge under a vast darkening sky with the last red line of sunset, turning its head back once, no person.", "grok")),
  desc="خطف ذئب شاة فانتزعها منه الراعي، فجلس الذئب وكلّمه بكلام الناس، ثم أخبره بما هو أعجب. فماذا فعل الراعي؟ وماذا قال النبي ﷺ حين سمع الخبر؟",
  sources=["مسند الإمام أحمد رحمه الله، رقم 11792، عن أبي سعيد الخدري رضي الله عنه. الدرجة: صحيح، رجاله ثقات رجال الصحيح. ورواه الحاكم في المستدرك ج 4 ص 467 وقال: صحيح على شرط مسلم، ووافقه الذهبي. وقال البيهقي في دلائل النبوة ج 6 ص 41: إسناده صحيح.",
           "كلام الذئب وقول النبي ﷺ منقولان بلفظ الحديث مع اختصار، وتمامه في المسند."],
  tags=["الذئب الذي تكلم", "علامات الساعة", "حديث صحيح", "قصص عجيبة"]),

 dict(id="b02", event="صاحب النقب ومسلمة بن عبد الملك", structure=["اختفاء", "خطر", "فتح", "نداء", "ثلاثة شروط", "دعاء"], period=HISN,
  title="دخل وحده ففُتح الحصن… فمن هو صاحب النقب؟",
  blocks=[("دَخَلَ وَحْدَهُ،| فَفُتِحَ الحِصْنُ،| ثُمَّ اخْتَفَى!", ["a"]),
          ("حِصْنٌ اسْتَعْصَى عَلَى جَيْشٍ كَامِلٍ،| وَفِي سُورِهِ نَقْبٌ:| فَتْحَةٌ ضَيِّقَةٌ.", ["b"]),
          ("طَلَبَ القَائِدُ مَسْلَمَةُ رَحِمَهُ اللهُ| مَنْ يَدْخُلُهَا،| وَالدَّاخِلُ قَدْ لَا يَعُودُ!", ["c"]),
          ("فَخَرَجَ رَجُلٌ مِنَ الجَيْشِ وَدَخَلَ،| فَفَتَحَ اللهُ الحِصْنَ!", ["d"]),
          ("نَادَى القَائِدُ:| أَيْنَ صَاحِبُ النَّقْبِ؟| فَلَمْ يَأْتِهِ أَحَدٌ!", ["e"]),
          ("ثُمَّ جَاءَ رَجُلٌ وَقَالَ:| أَنَا أُخْبِرُكُمْ عَنْهُ،| وَلَهُ ثَلَاثَةُ شُرُوطٍ:", ["f"]),
          ("لَا تَكْتُبُوا اسْمَهُ إِلَى الخَلِيفَةِ،", ["g"]),
          ("وَلَا تَأْمُرُوا لَهُ بِشَيْءٍ،", ["h"]),
          ("وَلَا تَسْأَلُوهُ مَنْ هُوَ.", ["f"]),
          ("قَالَ القَائِدُ: لَهُ ذَلِكَ.| فَقَالَ الرَّجُلُ:| أَنَا هُوَ!", ["k"]),
          ("وَمَضَى،| وَلَمْ يُعْرَفِ اسْمُهُ إِلَى اليَوْمِ!", ["i"]),
          ("فَكَانَ مَسْلَمَةُ رَحِمَهُ اللهُ| يَدْعُو فِي كُلِّ صَلَاةٍ:| اللَّهُمَّ اجْعَلْنِي| مَعَ صَاحِبِ النَّقْبِ.", ["j"]),
          ("النَّاسُ لَا يَعْرِفُونَهُ،| وَاللهُ يَعْرِفُهُ.", ["i"])],
  images=dict(
   a=(f"Night, dramatic: {NAQB}, seen from behind, forcing himself alone into a narrow jagged breach at the foot of a colossal stone fortress wall, fierce orange firelight blazing out of the opening around his silhouette, sparks and dust in the air.", "grok"),
   b=("A gigantic stone fortress on a cliff at dusk, torches along the top of the wall, and one small dark jagged hole low in the wall, tiny camp fires on the plain below, no person.", "grok"),
   c=("Close view into a narrow black jagged hole in a thick stone wall at night, smoke drifting out of it, a faint red glow deep inside, broken stones on the ground, no person.", "grok"),
   d=("The enormous iron-studded wooden gate of a stone fortress swinging wide open from the inside at first light, golden light and dust flooding out toward the camera, no person.", "grok"),
   e=("Dawn camp: long straight ranks of soldiers in wide cloaks and wound turbans, all seen from behind, standing completely still and silent, one empty gap in the front rank.", "free"),
   f=(f"Night: {NAQB}, seen from behind, standing at the open entrance of a large goat-hair commander's tent, warm lamplight falling on his cloak from inside, the inside of the tent empty.", "grok"),
   g=("Close view of a man's hand holding a reed pen that stops just above a completely blank parchment sheet on a low wooden table, an oil lamp beside it, face out of frame.", "grok"),
   h=("Close view of an open wooden chest full of plain unmarked gold coins in lamplight, a man's open palm slowly pushing it away, face out of frame.", "grok"),
   k=(f"Close shot from behind: {NAQB}, only his turban, shoulders and back filling the frame, lamplight outlining him with a bright golden rim, dark tent beyond.", "free"),
   i=(f"{NAQB}, seen from behind, walking away alone from a camp of tents into a misty blue plain at first light, footprints behind him, his figure small.", "grok"),
   j=("A simple woven prayer mat with no pattern on the floor of an empty tent, a beam of dawn light falling on it, a sheathed sword lying aside on a folded cloak, no person.", "free")),
  desc="حصن استعصى على جيش كامل، ورجل واحد دخل من فتحة في سوره ففتحه الله. بحث عنه القائد مسلمة بن عبد الملك رحمه الله فجاءه بثلاثة شروط عجيبة.\nأعظم الأعمال ما لا يعلم به إلا الله.",
  sources=["عيون الأخبار لابن قتيبة رحمه الله، ج 1 ص 265، ورواه ابن عساكر رحمه الله في تاريخ دمشق من طريق الأصمعي (مختصره ج 7 ص 273).",
           "الدرجة: خبر تاريخي مشهور في كتب الأدب والتاريخ، لا يُجزم بثبوت تفاصيله، والحوار منقول بمعناه."],
  tags=["صاحب النقب", "فتح الحصن", "الإخلاص", "قصص تاريخية"]),

 dict(id="b03", event="سفن الفاتح على اليابسة", structure=["مشهد مستحيل", "شاهد", "عقبة", "فكرة", "تنفيذ", "مفاجأة الصباح", "تطبيق"], period=FATIH,
  title="سفن حربية تبحر فوق اليابسة! كيف وصلت إلى الميناء؟",
  blocks=[("سُفُنٌ حَرْبِيَّةٌ| تُبْحِرُ فَوْقَ اليَابِسَةِ!", ["a"]),
          ("لَيْسَ خَيَالًا!| كَتَبَهُ طَبِيبٌ| كَانَ دَاخِلَ الحِصَارِ.", ["b"]),
          ("مُحَمَّدٌ الفَاتِحُ رَحِمَهُ اللهُ| يُحَاصِرُ القُسْطَنْطِينِيَّةَ،| وَعُمْرُهُ إِحْدَى وَعِشْرُونَ سَنَةً!", ["c"]),
          ("وَسِلْسِلَةٌ ضَخْمَةٌ| تُغْلِقُ المِينَاءَ| أَمَامَ سُفُنِهِ.", ["d"]),
          ("فَإِنْ أُغْلِقَ البَحْرُ،| فَلْتَمْشِ السُّفُنُ عَلَى البَرِّ!", ["e"]),
          ("مَهَّدُوا طَرِيقًا فَوْقَ التَّلِّ،| وَفَرَشُوهُ بِأَخْشَابٍ مَدْهُونَةٍ،", ["f"]),
          ("وَجَرُّوا السُّفُنَ بِالحِبَالِ،| وَأَشْرِعَتُهَا مَرْفُوعَةٌ،", ["e"]),
          ("وَالبَحَّارَةُ فَوْقَهَا| يُجَدِّفُونَ فِي الهَوَاءِ!", ["g"]),
          ("وَفِي الصَّبَاحِ| نَظَرَ أَهْلُ المَدِينَةِ،| فَإِذَا نَحْوُ سَبْعِينَ سَفِينَةً| دَاخِلَ المِينَاءِ!", ["h"]),
          ("وَبَعْدَ أَسَابِيعَ| فُتِحَتِ المَدِينَةُ| الَّتِي انْتَظَرَهَا المُسْلِمُونَ| ثَمَانِيَةَ قُرُونٍ.", ["i"]),
          ("إِذَا أُغْلِقَ أَمَامَكَ بَابٌ،| فَابْحَثْ عَنْ طَرِيقٍ| لَمْ يَخْطُرْ عَلَى بَالِ أَحَدٍ.", ["j"])],
  images=dict(
   a=("Impossible spectacle, low angle: a huge wooden war galley with its cream triangular sail full of wind cresting the top of a grassy hill on dry land, its bow bursting over the ridge straight toward the camera, ropes taut, torches and dust around the hull, dawn sky behind.", "grok"),
   b=("Close view of a man's hand writing with a quill in an open old journal whose lines are only faint unreadable strokes, a candle beside it, through the stone window behind a dark harbour with many ships, face out of frame.", "grok"),
   c=(f"A young commander in a wide deep green robe and a large white {TURBAN}, seen from behind on a white horse on a hill, looking at the immense triple stone walls of a great city by the sea at sunrise.", "grok"),
   d=("A gigantic rusted iron chain with links as thick as a man, floating on wooden logs across the mouth of a narrow harbour at dusk, waves breaking on it, wooden galleys waiting far outside it.", "grok"),
   e=("Wide night view: a long procession of wooden galleys with raised cream triangular sails climbing one behind another up a grassy hill on dry land, pulled by long lines of men with ropes seen from behind, hundreds of torches.", "grok"),
   f=("Low close view along a freshly cut road of round greased wooden logs climbing a green hill, wet shining fat on the wood, torchlight, men's hands laying one more log at the edge of the frame, faces out of frame.", "grok"),
   g=("Side view of a wooden galley sliding across dry grass, a full row of long oars sweeping through empty air above the ground in one rhythm, rowers in turbans seen from behind above the rail, torches and dust below.", "grok"),
   h=("View from the top of a high stone city wall at sunrise: the narrow harbour below suddenly filled with dozens of wooden galleys with cream triangular sails, morning mist on the water, no person.", "grok"),
   i=("A massive arched stone city gate standing wide open in huge ancient walls, brilliant morning light pouring through it over an empty paved road, white birds rising, no person.", "grok"),
   j=("One wooden galley with its triangular sail resting on top of a green hill at golden hour, the calm blue sea inlet shining far below, no person.", "free")),
  desc="سلسلة حديدية أغلقت الميناء أمام سفن محمد الفاتح رحمه الله، فجعل السفن تعبر التلّ على اليابسة وأشرعتها مرفوعة وبحّارتها يجدّفون في الهواء. قصة كتبها من عاشوا الحصار.",
  sources=["يوميات نيقولو باربارو، طبيب بحري من البندقية كان داخل القسطنطينية في الحصار، يوم 22 أبريل 1453م: طريق ممهّد فوق التل، وأخشاب مدهونة بالشحم، و72 سفينة نُقلت إلى الميناء.",
           "تاريخ السلطان محمد الفاتح رحمه الله، للمؤرخ كريتوفولوس، الفقرات 174–177: جرّ السفن بالحبال، ورفع الأشرعة، وتجديف البحّارة على اليابسة، ونحو 67 سفينة في الميناء.",
           "وُلد الفاتح في مارس 1432م وفُتحت المدينة في 29 مايو 1453م. و«ثمانية قرون» من أول غزو إسلامي لها في القرن الهجري الأول."],
  tags=["فتح القسطنطينية", "السلطان الفاتح", "سفن على اليابسة", "قصص تاريخية"]),
]

q.HERE, q.SLUG, q.REELS = HERE, "ajaib2", REELS
q.FB_TITLE = "ريلز عجائب من تاريخ المسلمين: الدفعة الثانية (3)"
q.FB_NAMES = ["aldhib-almutakallim", "sahib-alnaqb", "sufun-alfatih"]
q.PERIOD = {r["id"]: r["period"] for r in REELS}
q.CREATED = "2026-12-24T09:30Z"
_N = sum(len(r["images"]) for r in REELS)
q.CODEX_RULES = "\n".join([
    f"أمر واحد كامل لثلاثة ريلز قصصية عمودية: {_N} صورة، ولا بطاقات ولا مصغّرات فيه، فالكتابة تُركَّب في المصنع.",
    "كل صورة عمودية 9:16 تملأ الإطار بلا حواف. ولّدها بالمقاس الأصلي للأداة 941×1672 (أو أقرب مقاس 9:16 تتيحه) واحفظها بلا تكبير في مسار deliver، ولا تكتب في images/: المصنع يكبّرها ×2.",
    "الصورة a من كل ريل هي أول ما يراه المشاهد في الثانية الأولى، وهي أهم صورة في ريلها: فعل واحد مدهش في ذروته، يملأ الثلثين الأعلى والأوسط، بتباين قوي يُفهم على شاشة هاتف بلا كتابة. ولّد لها نسختين على الأقل واحفظ الأقوى.",
    "لا وجه لأي إنسان: من الظهر تماماً والرأس مستقيم إلى الأمام فلا يظهر خد ولا لحية من الجانب، أو اليد وحدها والوجه خارج الإطار. ولا امرأة ولا ما يوهمها. الرجل يُعرف من ظهره بعمامة ملفوفة تظهر الأذنين والعنق، لا بقماش منسدل.",
    "لا كتابة ولا أرقام ولا شعارات ولا رايات ولا نقوش على العملات. ولا صلبان ولا ما يشبهها: في b03 كل سفينة بشراع مثلث واحد بلا عارضة متقاطعة مع الصاري، ولا كنيسة ولا قبة ولا برج يعلوه شيء، ولا أخشاب متقاطعة.",
    "لا جثة ولا دم ولا جرح ولا سلاح مشهر. الشاة في b01 سليمة، ولا يؤذي الراعي الذئب ولا يؤذيه الذئب.",
    "صورة b01h جلوس من الظهر في صفوف متشابهة: لا أحد واقف ولا مواجه ولا متميز بينهم، ولا ضوء على هيئة شخص.",
    "الذئب في b01 واحد بهيئته نفسها: رمادي كثيف الفراء كهرماني العينين، بتشريح طبيعي، لا يبتسم ولا يقف كالإنسان.",
    "الثلث الأسفل هادئ قليل التفاصيل لأن الكتابة تُركَّب فوقه، والمشهد الليلي مضاء بما يكفي ليُقرأ، والثياب واسعة لا تصف الجسد.",
    "الشخص الواحد يبقى بزيّه نفسه في صور ريله: الراعي b01 بثوب صوفي بني وعمامة كريمية وعصا، وصاحب النقب b02 بعباءة رمادية داكنة وعمامة فحمية، والفاتح b03 بثوب أخضر وعمامة بيضاء كبيرة.",
    "افحص كل صورة بعينك على accept قبل تسليمها، وأعد المخالف حتى ثلاث محاولات، ثم غيّر الزاوية.",
])

if __name__ == "__main__":
    q.main()
