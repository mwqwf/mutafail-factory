# -*- coding: utf-8 -*-
"""ريلز «عجائب من التاريخ»: قصص نادرة مستقلة لقناة الحكايات وصفحة فيسبوك (طلب المالك 2026-12-24).

يستعمل قالب ops/research/qisar/build.py نفسه (الصيغة والأوصاف والمخرجات) بنصوص هذه المجموعة.
    python3 ops/research/ajaib/build.py
"""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("qisar_build", HERE.parent / "qisar" / "build.py")
q = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(q)

NABI = q.NABI
TURBAN = "tightly wound turban that leaves his ears, short beard line and thick neck visible, never a draped cloth or hood"
AWWAM = "a strong man in a dark knee-length wool tunic with a wide leather belt holding three small sealed leather pouches"
TAILOR = f"a thin old man in a patched ochre wool robe and an off-white {TURBAN}"
SAFINA = f"a sturdy man in a torn wet sand-coloured long robe and a grey {TURBAN}"
AKKA = "Period details: Mediterranean walled port city in the year 1190, honey-coloured stone sea walls, torches, wooden ships with plain triangular sails only, no domes, no modern objects. "
BAGHDAD = "Period details: ninth-century Abbasid Baghdad, tall mudbrick and baked-brick walls, wooden doors, clay and brass oil lamps, one plain square brick minaret only where asked, no modern objects. "
SHORE = "Period details: seventh century, wild wooded coast with dense reeds and trees, no buildings, no modern objects. "

REELS = [
 dict(id="a01", event="أمانة عيسى العوّام في حصار عكا", structure=["مفارقة", "مهمة ليلية", "انقطاع العلامة", "عودة الأمانة", "تطبيق"], period=AKKA,
  title="غاب في البحر بألف دينار… ثم سلّم الأمانة!",
  blocks=[("غَرِقَ فِي البَحْرِ،| وَبَعْدَ أَيَّامٍ| سَلَّمَ الأَمَانَةَ إِلَى أَصْحَابِهَا!", ["a"]),
          ("كَانَ العَدُوُّ يُحَاصِرُ عَكَّا| بَرًّا وَبَحْرًا،| وَجُنْدُهَا يَنْتَظِرُونَ الذَّهَبَ وَالرَّسَائِلَ.", ["b"]),
          ("فَكَانَ سَبَّاحٌ اسْمُهُ عِيسَى رَحِمَهُ اللهُ| يَشُدُّ الذَّهَبَ وَالرَّسَائِلَ عَلَى وَسَطِهِ،| وَيَنْزِلُ إِلَى البَحْرِ لَيْلًا.", ["c"]),
          ("يَغُوصُ تَحْتَ سُفُنِ العَدُوِّ،| وَيَخْرُجُ مِنَ الجَانِبِ الآخَرِ!", ["d"]),
          ("فَإِذَا وَصَلَ| أَطْلَقُوا طَائِرًا| يُبَشِّرُ بِسَلَامَتِهِ.", ["e"]),
          ("وَفِي لَيْلَةٍ حَمَلَ أَلْفَ دِينَارٍ،| وَغَابَ فِي المَاءِ.", ["f"]),
          ("وَانْتَظَرُوا الطَّائِرَ،| فَلَمْ يَأْتِ.| فَعَرَفُوا أَنَّهُ هَلَكَ.", ["g"]),
          ("وَبَعْدَ أَيَّامٍ،| كَانَ أَهْلُ عَكَّا عَلَى الشَّاطِئِ،| فَإِذَا البَحْرُ يُعِيدُ إِلَيْهِمْ عِيسَى رَحِمَهُ اللهُ،", ["h"]),
          ("وَعَلَى وَسَطِهِ| الذَّهَبُ وَالرَّسَائِلُ!", ["i"]),
          ("أَدَّى الأَمَانَةَ فِي حَيَاتِهِ،| ثُمَّ أَدَّاهَا بَعْدَ مَوْتِهِ.", ["j"]),
          ("فَاحْفَظْ أَمَانَتَكَ| مَا دُمْتَ حَيًّا.", ["j"])],
  images=dict(
   a=(f"Night sea in heavy swell: only the raised arm and shoulder of {AWWAM} cutting through a huge dark wave, seen from behind, moonlight on the foam, the wet leather pouches on his belt catching the light.", "grok"),
   b=("Wide dusk view over a walled stone port city on the sea, a long half-ring of dark warships with plain triangular sails closing off its harbour, hundreds of small camp fires on the land side.", "grok"),
   c=(f"Close view of a man's hands tightening a wide leather belt with three small sealed leather pouches over a dark wool tunic, black night sea and one torch behind, face out of frame.", "grok"),
   d=(f"Underwater night view: {AWWAM} swimming deep, seen from behind and below, passing beneath the enormous dark wooden hull of a ship, shafts of moonlight falling through the water, air bubbles.", "grok"),
   e=("A man's hand opening on top of a stone sea wall at first light and a single white pigeon bursting upward out of it, wings spread wide, sea far below, face out of frame.", "grok"),
   f=(f"View from the dark shore: {AWWAM} seen from behind wading chest-deep into black water at night toward distant ship lanterns, only his back and head above the surface.", "grok"),
   g=(f"A soldier in a plain mail coat and wide cloak seen from behind, wearing a {TURBAN}, standing alone on a stone sea wall staring at a completely empty pale morning sky over the sea.", "free"),
   h=("Early morning on a sandy shore beneath stone city walls: a line of men in wide cloaks and wound turbans seen from behind, standing still at the water's edge looking at the breaking waves, no body, nothing lying on the sand.", "grok"),
   i=("Extreme close view of a soaked wide leather belt on wet sand with three small leather pouches, one open and spilling plain unmarked gold coins, beside a small roll sealed in wax, thin sea foam sliding around it, no person.", "grok"),
   j=("One small leather pouch resting on an old wooden table in a beam of morning light, the calm sea visible through an open stone window, no person.", "free")),
  desc="في حصار عكا أيام صلاح الدين رحمه الله كان عيسى العوّام رحمه الله يحمل المال والرسائل إلى المحاصَرين سباحةً تحت سفن العدو. وفي ليلة لم يصل خبره، ثم جاء البحر بالأمانة كاملة.\nمن أعجب ما سُجّل في حفظ الأمانة، كتبه مؤرّخ حضر الحصار.",
  sources=["النوادر السلطانية والمحاسن اليوسفية لابن شداد رحمه الله، ص 207 (تحقيق الشيّال، الخانجي 1994). خبر تاريخي رواه مؤرّخ معاصر كان مع صلاح الدين رحمه الله في حصار عكا، وقع في رجب 586هـ.",
           "عبارة «أدّى الأمانة في حياته ثم أدّاها بعد موته» بمعنى كلام ابن شداد في الموضع نفسه."],
  tags=["سباح عكا", "حصار عكا", "الأمانة", "قصص تاريخية"]),

 dict(id="a02", event="الخيّاط وأذان نصف الليل", structure=["تهديد غريب", "لغز", "كشف السر", "مواجهة الخليفة", "علامة"], period=BAGHDAD,
  title="خيّاط فقير هدّد أميراً بالأذان… فارتعب!",
  blocks=[("خَيَّاطٌ فَقِيرٌ| قَالَ لِأَمِيرٍ ظَالِمٍ:| أَعْطِهِ حَقَّهُ| وَإِلَّا أَذَّنْتُ!", ["a"]),
          ("فَتَغَيَّرَ لَوْنُ الأَمِيرِ،| وَدَفَعَ الحَقَّ كُلَّهُ!", ["b"]),
          ("وَقَدْ عَجَزَ عَنْهُ الكِبَارُ قَبْلَهُ!| فَمَا سِرُّ هَذَا الأَذَانِ؟", ["c"]),
          ("قَبْلَ ذَلِكَ بِزَمَنٍ| خَطَفَ أَمِيرٌ سَكْرَانُ امْرَأَةً مِنَ الطَّرِيقِ.", ["d"]),
          ("فَقَامَ الخَيَّاطُ يُدَافِعُ عَنْهَا،| فَضَرَبُوهُ وَطَرَدُوهُ.", ["e"]),
          ("فَلَمْ يَسْتَسْلِمْ!| صَعِدَ المَنَارَةَ فِي نِصْفِ اللَّيْلِ| وَأَذَّنَ،", ["f"]),
          ("لِيَظُنَّ الأَمِيرُ أَنَّ الفَجْرَ طَلَعَ| فَيُطْلِقَهَا.", ["d"]),
          ("فَامْتَلَأَ الطَّرِيقُ بِالجُنْدِ:| مَنْ أَذَّنَ هَذِهِ السَّاعَةَ؟| الخَلِيفَةُ يَطْلُبُكَ!", ["g"]),
          ("وَقَفَ يَرْتَعِدُ أَمَامَ المُعْتَضِدِ،| وَحَكَى لَهُ كُلَّ شَيْءٍ.", ["h"]),
          ("فَأَعَادَ الخَلِيفَةُ المَرْأَةَ إِلَى بَيْتِهَا،| وَعَاقَبَ الأَمِيرَ،", ["i"]),
          ("وَقَالَ لِلْخَيَّاطِ:| إِذَا رَأَيْتَ ظُلْمًا| وَلَمْ تَصِلْ إِلَيَّ،| فَالعَلَامَةُ بَيْنَنَا الأَذَانُ.", ["f"]),
          ("وَلَمْ يَحْتَجْ أَنْ يُؤَذِّنَ بَعْدَهَا.| صَارَ الظَّالِمُ يَخَافُ| مِنْ خَيَّاطٍ!", ["k"])],
  images=dict(
   a=(f"Seen from behind, {TAILOR}, one arm raised with a pointing finger, confronting a huge richly dressed man in a dark red brocade robe whose face is hidden in deep shadow, in a lamplit palace hall.", "grok"),
   b=("Close view of a rich man's ringed hands hurriedly pouring plain unmarked gold coins from a chest into a simple cloth sack held open by a merchant's hands, faces out of frame, lamplight.", "grok"),
   c=("A tiny humble tailor's shop at night in a narrow brick alley, a needle and thread stuck in folded cloth beside one burning oil lamp, no person.", "free"),
   d=("A massive closed wooden palace gate in a high brick wall at night, two torches burning beside it, a narrow light under the door, the alley completely empty, no person.", "free"),
   e=(f"Night alley: {TAILOR}, seen from behind, fallen on one knee in the dust before a massive gate that is slamming shut, one hand on the ground, no blood, no weapon.", "grok"),
   f=(f"Night, low angle: {TAILOR}, seen from behind, climbing the last steps of a plain square brick minaret with a small lamp in his hand, sleeping dark city far below, big moon.", "grok"),
   g=("A narrow brick street at night suddenly filled with mounted guards and torch bearers in wide cloaks and wound turbans, all seen from behind, dust and torch smoke in the air, no visible face.", "grok"),
   h=(f"Vast Abbasid throne hall with tall brick arches and hanging lamps: {TAILOR}, small and alone, seen from behind, standing with bowed head before a distant raised empty-looking dais lost in shadow, no other face visible.", "grok"),
   i=("The massive wooden palace gate now thrown wide open, warm light pouring out into the dark alley, broken seal bar on the ground, no person.", "grok"),
   k=(f"Morning in a busy brick market street: {TAILOR}, seen from behind, sitting calmly sewing at his small shop while rich men in fine robes seen from behind step aside at a distance.", "free")),
  desc="تاجر عجز عن استرداد ماله من أمير ظالم، فاسترده له خيّاط فقير بكلمة واحدة: وإلا أذّنت. ما سر هذا الأذان؟ قصة من بغداد في زمن الخليفة المعتضد.\nمن وقف مع مظلوم فقد يجعل الله لصوته هيبة لا يملكها صاحب مال.",
  sources=["البداية والنهاية لابن كثير رحمه الله، ج 11 ص 89، ترجمة الخليفة المعتضد (ت 289هـ)، عن القاضي أبي الحسن محمد بن عبد الواحد الهاشمي عن شيخ من التجار.",
           "الدرجة: خبر تاريخي مشهور، راويه شيخ من التجار غير مسمّى فلا يُجزم بثبوته، والحوار منقول بمعناه."],
  tags=["الخليفة المعتضد", "نصرة المظلوم", "قصص تاريخية", "بغداد"]),

 dict(id="a03", event="سفينة مولى النبي ﷺ والأسد", structure=["خطران", "تحطم", "مواجهة", "تحوّل", "وداع", "تطبيق"], period=SHORE,
  title="نجا من الغرق… فأقبل عليه أسد! بماذا كلّمه؟",
  blocks=[("نَجَا مِنَ الغَرَقِ،| فَخَرَجَ لَهُ أَسَدٌ!", ["a"]),
          (f"اِسْمُهُ سَفِينَةُ رَضِيَ اللهُ عَنْهُ،| خَادِمُ رَسُولِ اللهِ {NABI}.", ["b"]),
          ("انْكَسَرَ مَرْكَبُهُ فِي البَحْرِ،| فَتَعَلَّقَ بِلَوْحٍ مِنْ خَشَبِهِ،", ["c"]),
          ("فَرَمَاهُ المَوْجُ| عِنْدَ غَابَةٍ كَثِيفَةٍ،| فِيهَا أَسَدٌ.", ["d"]),
          ("أَقْبَلَ الأَسَدُ يُرِيدُهُ!| فَكَلَّمَهُ سَفِينَةُ رَضِيَ اللهُ عَنْهُ:", ["e"]),
          (f"يَا أَبَا الحَارِثِ،| أَنَا مَوْلَى رَسُولِ اللهِ {NABI}.", ["f"]),
          ("فَطَأْطَأَ الأَسَدُ رَأْسَهُ!", ["g"]),
          ("ثُمَّ أَقْبَلَ عَلَيْهِ| يَدْفَعُهُ بِكَتِفِهِ،| حَتَّى أَخْرَجَهُ مِنَ الغَابَةِ| وَأَوْقَفَهُ عَلَى الطَّرِيقِ.", ["h", "i"]),
          ("ثُمَّ هَمْهَمَ الأَسَدُ،| كَأَنَّهُ يُوَدِّعُهُ!", ["j"]),
          (f"أَسَدٌ لَانَ| حِينَ سَمِعَ اسْمَ| رَسُولِ اللهِ {NABI}.| فَصَلِّ عَلَيْهِ الآنَ.", ["k"])],
  images=dict(
   a=(f"Low angle on a stormy wooded shore: an enormous male lion with a dark mane stepping out of tall reeds toward {SAFINA}, who is seen from behind in the foreground, on his knees on wet sand.", "grok"),
   b=(f"Seen from behind, {SAFINA}, standing on the bow of an old wooden sailing boat with one plain triangular sail, wide sunlit sea ahead.", "free"),
   c=(f"Violent storm at sea: {SAFINA}, seen from behind, clinging with both arms to one long broken ship plank on the slope of a huge wave, scattered broken timber around him, no other person.", "grok"),
   d=("A dark dense coastal thicket of tall reeds and twisted trees above a grey beach with a broken ship plank washed up on the sand, two faint amber animal eyes glowing deep inside the shadows, no person.", "grok"),
   e=("Front view of a powerful male lion walking straight toward the camera through tall reeds, shoulders low, intense amber eyes, mane moving in the wind, no person.", "grok"),
   f=(f"Seen from behind, {SAFINA}, standing still with one open empty hand held out calmly at his side, facing a huge male lion a few steps away among reeds, soft light between them.", "grok"),
   g=("Close view of a huge male lion lowering its great maned head toward the ground, eyes half closed, calm and gentle, golden light on the mane, no person.", "grok"),
   h=(f"Side-back view in a forest: a huge calm male lion walking pressed against the side of {SAFINA}, its shoulder gently pushing his hip forward between the trees, the man seen from behind, no injury.", "grok"),
   i=(f"The edge of the forest opening onto a clear sunlit dirt road: {SAFINA}, seen from behind, standing on the road, the huge lion sitting calmly beside him.", "grok"),
   j=("A huge male lion seen from the side at the edge of the trees, looking back once with its mouth slightly open in a soft rumble, evening light, no person.", "grok"),
   k=("An empty sunlit road leading away from a dark forest toward golden hills at sunset, large open sky, no person, no animal.", "free")),
  desc="انكسر بسفينة رضي الله عنه مركبه في البحر، فنجا على لوح إلى غابة فيها أسد. ماذا قال له؟ وكيف صار الأسد دليله إلى الطريق؟\nصلّى الله على نبيّنا محمد ﷺ.",
  sources=["المستدرك على الصحيحين للحاكم رحمه الله، رقم 6712 (وموضعه الآخر 4281 في ترقيم طبعة أخرى)، عن محمد بن المنكدر عن سفينة. الدرجة: صحيح، قال الحاكم: على شرط مسلم، ووافقه الذهبي.",
           "سفينة رضي الله عنه مولى النبي ﷺ وخادمه. و«أبو الحارث» كنية الأسد عند العرب. وأخرجه الطبراني في المعجم الكبير، رقم 6432. الدرجة: صحيح بما قبله."],
  tags=["سفينة مولى رسول الله", "قصص الصحابة", "قصص عجيبة"]),
]

# مدد وقواعد تخالف ما كُتب لريلز الأذكار
q.HERE, q.SLUG, q.REELS = HERE, "ajaib", REELS
q.FB_TITLE = "ريلز عجائب من تاريخ المسلمين (3)"
q.FB_NAMES = ["ghareeq-akka", "khayyat-almutadid", "safina-wal-asad"]
q.PERIOD = {r["id"]: r["period"] for r in REELS}
q.TOPIC = "عجائب من التاريخ"
q.CREATED = "2026-12-24T08:00Z"
q.SCENE = "a short vertical video that tells one astonishing true story from Islamic history to someone scrolling on a phone"
q.DIRECTOR = q.DIRECTOR.replace("a very short vertical video that teaches one authentic benefit to someone scrolling on a phone", q.SCENE).replace(
    "as if telling one friend something precious", "a gripping storyteller who can hardly wait to reveal what happened next")
q.PLAYLIST = dict(title="عجائب من تاريخ المسلمين", privacy="private",
                  description="قصص نادرة وحوادث عجيبة من تاريخ المسلمين، كل واحدة كاملة في نحو دقيقة. المصادر ودرجاتها في وصف كل مقطع.")
_N = sum(len(r["images"]) for r in REELS)
q.CODEX_RULES = "\n".join([
    f"أمر واحد كامل لثلاثة ريلز قصصية عمودية: {_N} صورة، ولا بطاقات ولا مصغّرات فيه، فالكتابة تُركَّب في المصنع.",
    "كل صورة عمودية 9:16 تملأ الإطار بلا حواف. ولّدها بالمقاس الأصلي للأداة 941×1672 (أو أقرب مقاس 9:16 تتيحه) واحفظها بلا تكبير في مسار deliver، ولا تكتب في images/: المصنع يكبّرها ×2.",
    "لا وجه لأي إنسان: من الظهر، أو اليد وحدها والوجه خارج الإطار. ولا امرأة ولا ظلّها ولا ما يوهمها في أي صورة، ومنها صور باب القصر في a02. الرجل يُعرف من ظهره بعمامة ملفوفة تظهر الأذنين والعنق، لا بقماش منسدل.",
    "لا كتابة ولا أرقام ولا شعارات ولا نقوش على العملات. ولا صلبان ولا ما يشبهها: السفن بأشرعة مثلثة وحدها بلا عارضة متقاطعة مع الصاري، ولا أعمدة نوافذ متقاطعة.",
    "لا جثة ولا دم ولا سلاح مشهر. صورة a01h رجال ينظرون إلى الموج وحده، وصورة a01i حزام على الرمل بلا جسد.",
    "الأسد في a03 واحد بهيئته نفسها: ذكر ضخم بلبدة داكنة وتشريح طبيعي، ولا يؤذي أحداً ولا يؤذيه أحد.",
    "الثلث الأسفل هادئ قليل التفاصيل لأن الكتابة تُركَّب فوقه، والعنصر الرئيس في الثلث الأوسط واضح بنظرة واحدة على شاشة هاتف، والمشهد الليلي مضاء بما يكفي ليُقرأ.",
    "الصورة a من كل ريل هي أول ما يراه المشاهد: فعل واضح في لحظة ذروته. والثياب واسعة لا تصف الجسد.",
    "الشخص الواحد يبقى بزيّه نفسه في صور ريله: السبّاح a01 بقميص صوفي داكن وحزام جلدي بثلاثة أكياس، والخيّاط a02 بثوب مغرّة مرقّع وعمامة مائلة إلى البياض، وسفينة a03 بثوب رملي ممزق وعمامة رمادية.",
    "افحص كل صورة بعينك على accept قبل تسليمها، وأعد المخالف حتى ثلاث محاولات، ثم غيّر الزاوية.",
])

if __name__ == "__main__":
    q.main()
