# -*- coding: utf-8 -*-
"""يبني حزمة طابور فيلم الخندق (عمرو بن عبد ود) — أمر المالك 2026-12-14.

لا يولّد صوتًا ولا صورة. يكتب في proj/: blocks.json · sections.json · script.md · shotlist.json · shots.json ·
style_bible.json · publish.json · titles.json · thumbs.json · film_plan.json · fingerprint.json · queue_items.json · routed_assets.json · claims.json · lexical_review.json
ثم تُشغَّل البوابات: python3 tools/preproduction_gate.py ops/research/khandaq-amr-2026-12-14/proj
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE / "proj"
P.mkdir(exist_ok=True)
SEC = 0.5627  # ث/كلمة: معايرة صوت القناة الفعلي (أجنادين)، للتوقيتات في fingerprint.json

# (الفصل، الطور، الكتل) — الكتلة: (الدور، النص، الصورة، المتكلم، رقم الدعوى)؛ hold: لقطة صامتة بلا كلام
S = []


def sec(title, phase):
    S.append({"title": title, "phase": phase, "blocks": []})


def b(text, img, role="N", speaker=None, claim=None, hold=None):
    S[-1]["blocks"].append({"role": role, "text": text, "img": img, "speaker": speaker, "claim": claim, "hold": hold})


def q(text, img, speaker, claim="K1"):
    b(text, img, "Q", speaker, claim)


def h(img, sec_):
    b("", img, hold=sec_)


sec("عمرو يقتحم الخندق", None)
b("عَمْرُو بْنُ عَبْدِ وُدٍّ يَدْفَعُ فَرَسَهُ نَحْوَ الْخَنْدَقْ…", "I01")
h("I01b", 1.4)
b("فَيَثِبُ الْفَرَسُ فَوْقَ الْحُفْرَةْ!", "I02")
h("I02b", 1.4)
b("وَعَلِيُّ بْنُ أَبِي طَالِبٍ يَرَاهُ مِنْ خَلْفِ الْخَنْدَقْ.", "I03")
b("فَارِسُ قُرَيْشٍ يَقِفُ وَحْدَهُ فِي السَّبْخَةْ.", "I04")
q("مَنْ يُبَارِزْ؟", "I04c", "عمرو")
b("وَيَسْكُتُ الصَّفُّ كُلُّهُ…", "I05")
h("I05b", 1.4)
b("فَمَنْ يَخْرُجُ إِلَى فَارِسِ قُرَيْشْ؟", "I05c")
b("وَمَاذَا جَرَى فِي تِلْكَ السَّبْخَةِ حَقًّا؟", "I03b")
b("سَتَرَى كَيْفَ بَدَأَ ذَلِكَ الْيَوْمُ… وَكَيْفَ انْتَهَى.", "I47")

sec("الخندق", "setup")
b("قَبْلَ ذَلِكَ الْيَوْمِ… جَاءَتْ قُرَيْشٌ وَغَطَفَانُ وَأَحْزَابُهُمَا إِلَى الْمَدِينَةْ.", "I06")
b("فَوَجَدُوا أَمَامَهُمْ مَا لَمْ تَعْرِفْهُ الْعَرَبُ فِي حُرُوبِهَا: خَنْدَقًا يَسُدُّ الطَّرِيقْ.", "I07")
b("جَيْشٌ مِنْ عَشَرَةِ آلَافِ مُقَاتِلٍ، فِي السَّنَةِ الْخَامِسَةِ لِلْهِجْرَةِ، يَقِفُ أَمَامَ حُفْرَةْ.", "I06b")
b("حَفَرَهُ الْمُسْلِمُونَ بِأَيْدِيهِمْ، فِي غَدَاةٍ بَارِدَةٍ، وَهُمْ جِيَاعْ.", "I48", claim="K5")
b("وَالنَّبِيُّ صَلَّى اللَّهُ عَلَيْهِ وَسَلَّمَ يَنْقُلُ التُّرَابَ مَعَهُمْ، حَتَّى وَارَى التُّرَابُ بَيَاضَ بَطْنِهْ.", "I49", claim="K5")
b("وَعَرَضَتْ لَهُمْ كُدْيَةٌ شَدِيدَةٌ، فَضَرَبَهَا بِالْمِعْوَلِ فَعَادَتْ كَثِيبًا.", "I50", claim="K5")
b("فَوَقَفَتِ الْأَحْزَابُ وَرَاءَهُ قَرِيبًا مِنْ شَهْرٍ، لَا تَعْبُرُ…", "I07b")

sec("أيام النبل", "battle")
b("لَكِنَّ الْحِصَارَ لَمْ يَكُنْ هَادِئًا…", "I51")
b("كَانَتِ السِّهَامُ تَعْبُرُ الْخَنْدَقَ، حَيْثُ لَا تَعْبُرُ الْخَيْلْ.", "I52")
b("وَأُصِيبَ سَعْدُ بْنُ مُعَاذٍ بِسَهْمٍ فِي ذِرَاعِهِ، رَمَاهُ رَجُلٌ مِنْ قُرَيْشْ.", "I53", claim="K5")
b("وَاشْتَدَّ الْقِتَالُ يَوْمًا عَلَى الْخَنْدَقِ، حَتَّى غَرَبَتِ الشَّمْسُ وَلَمْ يُصَلِّ الْمُسْلِمُونَ الْعَصْرَ.", "I54",
  claim="K5")
b("وَجَاءَ الْخَبَرُ أَنَّ بَنِي قُرَيْظَةَ، مِنْ خَلْفِ الْمَدِينَةِ، نَقَضُوا عَهْدَهُمْ.", "I55b", claim="K9")
b("فَصَارَ الْخَطَرُ مِنْ أَمَامِ الْمُسْلِمِينَ… وَمِنْ خَلْفِهِمْ.", "I55c")
b("وَوَصَفَ الْقُرْآنُ تِلْكَ الْأَيَّامَ: زَاغَتِ الْأَبْصَارُ، وَبَلَغَتِ الْقُلُوبُ الْحَنَاجِرَ.", "I55", claim="K6")
b("كُلُّ ذَلِكَ… وَالْخَنْدَقُ لَمْ يُعْبَرْ بَعْدُ.", "I07c")
b("فَمَنْ يَجْرُؤُ عَلَى عُبُورِهِ؟", "I07c")

sec("فارس بني عامر", "battle")
b("عَمْرُو بْنُ عَبْدِ وُدٍّ، مِنْ بَنِي عَامِرِ بْنِ لُؤَيٍّ، يَسِيرُ بِفَرَسِهِ عَلَى حَافَّةِ الْخَنْدَقْ.", "I08")
b("رَجُلٌ قَاتَلَ يَوْمَ بَدْرٍ حَتَّى أَثْبَتَتْهُ الْجِرَاحْ.", "I09", claim="K1")
b("فَلَمْ يَشْهَدْ يَوْمَ أُحُدْ…", "I09b")
b("فَلَمَّا كَانَ يَوْمُ الْخَنْدَقِ، خَرَجَ مُعْلِمًا.", "I10", claim="K1")
b("عَلَيْهِ عَلَامَةٌ يَعْرِفُهُ بِهَا الْجَيْشَانِ، لِيُرَى مَكَانُهْ.", "I10b", claim="K1")
b("غَابَ عَنْ أُحُدٍ جَرِيحًا… فَجَاءَ الْخَنْدَقَ يُرِيدُ أَنْ يَرَاهُ النَّاسُ.", "I10c")
b("وَمَعَهُ نَفَرٌ مِنْ فُرْسَانِ قُرَيْشٍ، يَطُوفُونَ بِالْخَنْدَقِ يَمِينًا وَشِمَالًا.", "I11")
b("يَبْحَثُونَ عَنْ مَوْضِعٍ تَعْبُرُ مِنْهُ الْخَيْلْ…", "M01")
b("وَالْمُسْلِمُونَ وَرَاءَ الْخَنْدَقِ يَرْقُبُونَهُمْ مِنْ فَوْقِ التُّرَابِ الْمَحْفُورْ.", "I15")
b("أَيْنَ تَكُونُ الثَّغْرَةُ؟", "M01")

sec("الثغرة", "battle")
b("ثُمَّ تَيَمَّمُوا مَكَانًا مِنَ الْخَنْدَقِ ضَيِّقًا.", "M01", claim="K1")
b("مَوْضِعًا يَقْصُرُ فِيهِ مَا بَيْنَ الْحَافَّتَيْنْ.", "I47b")
b("فَدَفَعُوا خَيْلَهُمْ نَحْوَهُ…", "I11b")
b("فَوَثَبَتْ!", "I12")
b("وَالتُّرَابُ يَتَسَاقَطُ مِنَ الْحَافَّةِ تَحْتَ الْحَوَافِرْ…", "I12c")
b("فَرَسٌ بَعْدَ فَرَسٍ، فَوْقَ الْحُفْرَةِ الَّتِي حُفِرَتْ لِتَمْنَعَهَا.", "I12b")
b("وَجَالَتْ بِهِمْ فِي السَّبْخَةِ، بَيْنَ الْخَنْدَقِ وَجَبَلِ سَلْعْ.", "M02", claim="K1")
b("صَارَ فُرْسَانٌ مِنْ قُرَيْشٍ دَاخِلَ الْخَطِّ الَّذِي وَقَفَتْ أَمَامَهُ الْأَحْزَابُ أَيَّامًا.", "I13")
b("وَهُنَا خَرَجَ عَلِيُّ بْنُ أَبِي طَالِبٍ فِي نَفَرٍ مِنَ الْمُسْلِمِينْ.", "I14", claim="K1")
b("لَمْ يَخْرُجُوا إِلَى الْفُرْسَانِ… بَلْ إِلَى الثَّغْرَةِ نَفْسِهَا.", "I14b")
b("حَتَّى أَخَذُوا عَلَيْهِمُ الثَّغْرَةَ الَّتِي اقْتَحَمُوا مِنْهَا.", "M03", claim="K1")
b("فَصَارَ الْفُرْسَانُ فِي السَّبْخَةِ، وَوَرَاءَهُمُ الْخَنْدَقُ، وَعَلَى مَخْرَجِهِمْ رِجَالُ عَلِيٍّ.", "I15b")
b("فَمَنْ يَبْدَأُ؟", "I15c")

sec("النداء", "battle")
b("فَأَقْبَلَتْ تِلْكَ الْخَيْلُ نَحْوَهُمْ…", "I16", claim="K1")
b("وَتَقَدَّمَ عَمْرٌو حَتَّى وَقَفَ هُوَ وَخَيْلُهُ.", "I16b", claim="K1")
b("ثُمَّ رَفَعَ صَوْتَهُ:", "I17")
q("مَنْ يُبَارِزْ؟", "I17b", "عمرو")
b("كَلِمَتَانِ فَقَطْ… يَسْمَعُهُمَا كُلُّ رَجُلٍ عَلَى الْخَنْدَقْ.", "I20")
b("وَالْمُبَارَزَةُ فِي حُرُوبِ الْعَرَبِ رَجُلٌ أَمَامَ رَجُلٍ، وَالْجَيْشَانِ يَنْظُرَانِ.", "I20b")
b("لَا صَفَّ يَحْمِي أَحَدًا فِي السَّبْخَةِ… مَنْ يَخْرُجُ، يَخْرُجُ وَحْدَهُ.", "I20")
b("وَمُبَارَزَةٌ أُخْرَى وَقَفَ فِيهَا خَالِدُ بْنُ الْوَلِيدِ أَمَامَ هُرْمُزَ، شَاهِدْ أَيْضًا فِيلْمَهَا.", "I37")
b("أَمَّا هَذِهِ… فَمَنْ يَخْرُجُ فِيهَا إِلَى عَمْرٍو؟", "I20c")

sec("من عبر معه؟", "battle")
b("قَبْلَ الْجَوَابِ… مَنْ كَانَ مَعَ عَمْرٍو فِي تِلْكَ السَّبْخَةِ؟", "I19")
b("وَمَعَهُ عِكْرِمَةُ بْنُ أَبِي جَهْلٍ، وَهُبَيْرَةُ بْنُ أَبِي وَهْبٍ، وَضِرَارُ بْنُ الْخَطَّابْ.", "I19b", claim="K1")
b("وَعُبُورُهُ الْخَنْدَقَ مَشْهُورٌ عِنْدَ أَهْلِ الْمَغَازِي.", "I18")
b("وَأَخْبَارٌ مُتَأَخِّرَةٌ تَضَعُ بَيْنَهُمْ خَالِدَ بْنَ الْوَلِيدْ.", "C01")
b("وَالْأَخْبَارُ الْأَقْدَمُ لَا تَذْكُرُهُ، فَنَأْخُذُ بِهَا.", "C01")
b("لَكِنَّ السُّؤَالَ الْآنَ عَنْ رَجُلٍ وَاحِدْ…", "I21")

sec("يا عمرو", "battle")
b("فَقَامَ عَلِيُّ بْنُ أَبِي طَالِبٍ، وَمَشَى إِلَيْهِ.", "I21b", claim="K1")
b("رَجُلٌ مِنْ رِجَالِ الثَّغْرَةِ، يَخْرُجُ وَحْدَهُ إِلَى فَارِسٍ عَلَى فَرَسِهْ.", "I21c")
b("فَلَمَّا دَنَا مِنْهُ، قَالَ:", "I22")
q("يَا عَمْرُو، إِنَّكَ كُنْتَ عَاهَدْتَ اللَّهَ", "I22b", "علي")
q("أَلَّا يَدْعُوَكَ رَجُلٌ مِنْ قُرَيْشٍ إِلَى إِحْدَى خَلَّتَيْنِ إِلَّا أَخَذْتَهَا مِنْهْ.", "I22c", "علي")
b("قَالَ عَمْرٌو:", "I23")
q("أَجَلْ.", "I23", "عمرو")
b("فَمَا الَّذِي سَيَعْرِضُهُ عَلَيْهِ؟", "I23b")
q("فَإِنِّي أَدْعُوكَ إِلَى اللَّهِ وَرَسُولِهِ، وَإِلَى الْإِسْلَامْ.", "I24", "علي")
b("دَعْوَةٌ إِلَى الْإِسْلَامِ… قَبْلَ السَّيْفْ.", "I24b")
q("لَا حَاجَةَ لِي بِذَلِكْ.", "I25", "عمرو")
q("فَإِنِّي أَدْعُوكَ إِلَى النِّزَالْ.", "I26", "علي")
q("لِمَ يَا ابْنَ أَخِي؟ فَوَاللَّهِ مَا أُحِبُّ أَنْ أَقْتُلَكْ.", "I27", "عمرو")
b("كَلِمَةُ فَارِسٍ كَبِيرٍ، لِشَابٍّ يَقِفُ أَمَامَهْ.", "I27b")
q("لَكِنِّي وَاللَّهِ أُحِبُّ أَنْ أَقْتُلَكْ.", "I28", "علي")
b("فَمَاذَا يَفْعَلُ فَارِسُ قُرَيْشٍ بَعْدَ هَذِهِ الْكَلِمَةِ؟", "I28b")

sec("النزال", "battle")
b("فَحَمِيَ عَمْرٌو عِنْدَ ذَلِكْ…", "I29", claim="K1")
b("فَاقْتَحَمَ عَنْ فَرَسِهِ، وَنَزَلَ إِلَى الْأَرْضِ.", "I30", claim="K1")
b("ثُمَّ أَقْبَلَ عَلَى عَلِيٍّ.", "I31", claim="K1")
b("رَجُلٌ أَمَامَ رَجُلٍ، فِي سَبْخَةٍ مَكْشُوفَةْ.", "I31b")
b("فَتَنَازَلَا…", "I32", claim="K1")
b("وَتَجَاوَلَا…", "I32b", claim="K1")
b("وَالْجَيْشَانِ يَنْظُرَانِ…", "I32c")
b("فَقَتَلَهُ عَلِيٌّ.", "I33", claim="K2")
b("وَقَتْلُ عَلِيٍّ لَهُ مُبَارَزَةً ثَابِتْ.", "I34")
b("وَخَرَجَتْ خَيْلُ قُرَيْشٍ مُنْهَزِمَةْ…", "I35", claim="K1")
b("حَتَّى اقْتَحَمَتِ الْخَنْدَقَ هَارِبَةْ.", "I35b", claim="K1")
b("فَارِسُ بَنِي عَامِرٍ الَّذِي خَرَجَ لِيُرَى مَكَانُهُ… بَقِيَ مَكَانُهُ فِي السَّبْخَةْ.", "I36")
b("إِنْ كَانَتْ قِصَصُ أَبْطَالِ الْإِسْلَامِ تَعْنِيكَ، فَاشْتَرِكْ فِي الْقَنَاةِ وَفَعِّلِ الْجَرَسْ.", "I36b")
b("لَكِنَّ هَذِهِ الْمُبَارَزَةَ لَمْ تَبْقَ كَمَا وَقَعَتْ…", "I38")

sec("حكاية البصاق", "battle")
b("فَقَدْ زَادَ عَلَيْهَا النَّاسُ حِكَايَةً مَشْهُورَةْ.", "I38b")
b("أَنَّ عَمْرًا بَصَقَ فِي وَجْهِ عَلِيٍّ، وَهُوَ تَحْتَ سَيْفِهْ.", "I39")
b("فَقَامَ عَنْهُ عَلِيٌّ حَتَّى يَسْكُنَ غَضَبُهُ…", "I40")
b("كَيْ لَا يَقْتُلَهُ لِنَفْسِهِ، بَلْ لِلَّهْ.", "I40b")
b("حِكَايَةٌ جَمِيلَةٌ، تَتَنَاقَلُهَا الْأَلْسِنَةُ كَثِيرًا…", "I41")
b("لَكِنَّهَا لَا يُعْرَفُ لَهَا أَصْلٌ فِي كُتُبِ السِّيرَةِ وَالْمَغَازِي…", "I41b", claim="K7")
b("وَمَا ثَبَتَ أَبْلَغُ مِنْهَا:", "I42")
b("دَعَاهُ إِلَى الْإِسْلَامِ، قَبْلَ أَنْ يَدْعُوَهُ إِلَى السَّيْفْ.", "I42b", claim="K1")
b("فَمَاذَا بَقِيَ لِلْأَحْزَابِ بَعْدَ أَنْ سَقَطَ فَارِسُهُمْ؟", "I42c")

sec("الريح", "aftermath")
b("بَعْدَ أَيَّامٍ، أَرْسَلَ اللَّهُ عَلَى الْأَحْزَابِ رِيحًا فِي لَيْلَةٍ بَارِدَةْ.", "I43", claim="K6")
b("وَفِي تِلْكَ اللَّيْلَةِ، بَعَثَ النَّبِيُّ صَلَّى اللَّهُ عَلَيْهِ وَسَلَّمَ حُذَيْفَةَ بْنَ الْيَمَانِ لِيَأْتِيَهُ بِخَبَرِ الْقَوْمْ.",
  "I43b", claim="K8")
b("فَدَخَلَ مُعَسْكَرَهُمْ فِي الْبَرْدِ، وَرَأَى أَبَا سُفْيَانَ يَصْلِي ظَهْرَهُ بِالنَّارْ.", "I43c", claim="K8")
b("وَالرِّيحُ تُطْفِئُ نِيرَانَهُمْ، وَتَكْفَأُ قُدُورَهُمْ، فَرَحَلُوا لَيْلًا.", "I44", claim="K1")
b("وَخَبَرُ الْمُبَارَزَةِ كُلُّهُ مَحْفُوظٌ عِنْدَ أَهْلِ السِّيَرْ.", "I45")
b("وَقَالَ النَّبِيُّ صَلَّى اللَّهُ عَلَيْهِ وَسَلَّمَ: الْآنَ نَغْزُوهُمْ، وَلَا يَغْزُونَنَا.", "I46", claim="K4")
b("وَبَقِيَتْ تِلْكَ الثَّغْرَةُ الضَّيِّقَةُ شَاهِدَةً عَلَى رَجُلٍ خَرَجَ وَحْدَهُ إِلَى فَارِسِ قُرَيْشْ.", "I47c")

# ── الكتل والفصول ─────────────────────────────────────────────
blocks, sections, lines, n = [], [], [], 0
for s in S:
    first = True
    for x in s["blocks"]:
        if x["hold"]:
            continue
        n += 1
        bid = "d_%03d" % n
        x["id"] = bid
        e = {"id": bid, "role": x["role"], "text": x["text"]}
        if x["speaker"]:
            e["speaker"] = x["speaker"]
        if x["claim"]:
            e["claim"] = x["claim"]
        blocks.append(e)
        if first:
            sec_e = {"id": bid, "title": s["title"]}
            if s["phase"]:
                sec_e["phase"] = s["phase"]
            sections.append(sec_e)
            lines.append("\n## [%s]" % s["title"])
            first = False
        lines.append("%s|%s|%s" % (bid, x["role"], x["text"]))

HAR = re.compile(r"[ً-ْٰـ]")
plain = lambda t: HAR.sub("", t)
words = lambda t: len(plain(t).split())
start, t = {}, 0.0
for x in blocks:
    start[x["id"]] = t
    t += words(x["text"]) * SEC
RUNTIME = round(t)


def at(voice):
    v = plain(voice)
    for x in blocks:
        if v in plain(x["text"]).replace("مبارزةً", "مبارزة"):
            return round(start[x["id"]] + 0.5, 1)
    raise SystemExit("جملة الحكم غائبة: " + voice)


def jw(name, obj):
    (P / name).write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


jw("blocks.json", blocks)
jw("sections.json", sections)
(P / "script.md").write_text(
    "# سيناريو «عمرو بن عبد ود وعلي يوم الخندق» — تحقيق روايات — 2026-12-14\n"
    "# الصيغة: <الكتلة>|<الدور>|<النص> — N الراوي · Q الكلام المأثور. المصادر ودرجاتها في الوصف وبطاقات fingerprint.json.\n"
    + "\n".join(lines) + "\n", encoding="utf-8")

# ── الصور: دليل أسلوب واحد، وأوامر بعد lint، وشروط قبول لكل صورة ─────────
AMR = "the Qurayshi champion Amr ibn Abd Wudd"
bible = {
    "look": "cinematic historical documentary still, photoreal, palette of pale chalk-and-sand earth, iron grey mail and "
            "dusk blue, with one restrained accent of ember orange reserved for Amr's red-dyed marking plume, soft 35mm "
            "film grain, gentle halation, high dynamic range, crisp micro-detail, native 16:9 composition",
    "motif": "the same narrow gap in the trench, marked by a fallen palm trunk on its lip, opens and closes the film",
    "era": "7th-century Hijaz, Medina in the year 5 AH: a freshly dug dry trench with raw crumbling earth banks, piled "
           "spoil mounds, the rocky hill of Sal' behind the Muslim line, salt-flat ground (sabkha) between trench and hill, "
           "black goat-hair tents and campfires of the besiegers, Arabian horses with simple leather saddles and no "
           "stirrups, straight double-edged swords in leather scabbards, round leather shields, mail shirts, plain wool "
           "robes, turbans and face-veils (litham)",
}
jw("style_bible.json", bible)

IMG = {
 "I01": ("A massive armoured Arabian horse in mid-air leaping across a narrow dry trench, its rider %s in mail with a red-dyed "
         "plume, roaring, dust and crumbling earth spraying from the bank" % AMR, "medium", "low", "day", True),
 "I02": ("%s reining his horse on the inner side of the trench, the raw earth bank behind him, Muslim defenders seen from "
         "behind in the foreground holding round shields" % AMR, "wide", "over", "day", True),
 "I03": ("A single defender in mail and turban seen from behind standing among a few Muslim men seen from behind on a spoil "
         "mound, watching a distant rider across the salt flat", "medium", "over", "day", False),
 "I04": ("%s standing in his stirrupless saddle, sword raised high, shouting a challenge across the empty salt flat" % AMR,
         "close", "low", "day", True),
 "I05": ("High view of the trench line curving around Medina, a tiny cluster of horsemen on the inner side, the rocky "
         "hill of Sal' behind", "wide", "aerial", "golden", False),
 "I06": ("Endless black goat-hair tents and campfires of a besieging army of ten thousand spread across the plain north of "
         "Medina, horsemen seen at distance", "wide", "high", "golden", False),
 "I07": ("A long freshly dug dry trench with piled spoil mounds blocking the plain, besieging horsemen seen at distance "
         "halted on the far edge", "wide", "eye", "day", False),
 "I08": ("%s among Qurayshi cavalry, mail shirt, red-dyed plume on his helmet, scarred and grim, his horse stamping" % AMR,
         "medium", "eye", "day", True),
 "I09": ("Old healed sword scars on the forearm and mail of %s as he tightens a leather strap" % AMR, "detail", "eye",
         "day", True),
 "I10": ("%s fixing a red-dyed marking plume to his helmet before battle, his horse waiting beside a tent" % AMR, "medium",
         "eye", "golden", True),
 "I11": ("A small group of Qurayshi horsemen seen at distance riding along the outer edge of the trench in dust", "wide",
         "high", "day", False),
 "I12": ("Several horses leaping a narrow gap in the trench one after another, riders seen from behind, earth crumbling, "
         "dust exploding", "wide", "low", "day", False),
 "I13": ("Qurayshi horsemen seen at distance circling on a white salt flat inside the trench line, the rocky hill behind",
         "wide", "high", "day", False),
 "I14": ("A small party of Muslim defenders seen from behind running along the inner bank of the trench toward a breach, "
         "shields and straight swords", "medium", "over", "day", False),
 "I15": ("The narrow gap in the trench now held by defenders seen from behind, a fallen palm trunk on its lip, horsemen "
         "trapped beyond on the salt flat", "wide", "over", "day", False),
 "I16": ("%s walking his horse forward alone onto the salt flat, his companions halted behind him" % AMR, "wide", "eye",
         "day", True),
 "I17": ("Extreme close shot of %s shouting a challenge, veins standing out on his neck, mail rings catching the sun" % AMR,
         "close", "low", "day", True),
 "I18": ("The white salt flat between the trench and the hill of Sal', hoofprints leading from the narrow gap to a "
         "lone rider", "wide", "high", "day", False),
 "I19": ("Three Qurayshi horsemen seen at distance behind their champion, veiled with litham, spears upright", "medium",
         "eye", "day", False),
 "I20": ("Wind moving across an empty white salt flat, a lone rider waiting at its centre, the Muslim line seen from behind",
         "wide", "over", "day", False),
 "I21": ("A lone Muslim warrior in mail and turban seen from behind stepping out from the line onto the salt flat toward a "
         "mounted rider", "wide", "over", "day", False),
 "I22": ("A lone warrior seen from behind, sword still sheathed, facing %s who sits on his horse" % AMR, "medium",
         "over", "day", True),
 "I23": ("%s looking down from his saddle with contempt" % AMR, "close", "low", "day", True),
 "I24": ("The open right hand of a warrior seen from behind, extended in calling, a mounted rider beyond", "detail",
         "over", "day", False),
 "I25": ("%s turning his face away from his saddle with contempt" % AMR, "close", "eye", "day", True),
 "I26": ("A straight double-edged sword drawn slowly from a leather scabbard, the warrior seen from behind", "detail",
         "over", "day", False),
 "I27": ("%s laughing scornfully from his saddle, leaning down" % AMR, "close", "low", "day", True),
 "I28": ("A warrior seen from behind planting his feet on the salt flat, sword lowered and ready", "medium", "low",
         "day", False),
 "I29": ("%s face flushed with fury, gripping his reins" % AMR, "close", "low", "day", True),
 "I30": ("%s leaping down from his horse, sword swinging, the horse rearing" % AMR, "medium", "low", "day", True),
 "I31": ("%s advancing on foot with sword and shield toward a warrior seen from behind" % AMR, "medium", "over", "day",
         True),
 "I32": ("Two warriors circling each other on the salt flat in a ring of thrown-up dust, one seen from behind and one "
         "%s, swords crossed" % AMR, "wide", "eye", "day", True),
 "I33": ("A sword raised against the sun at the top of its arc, the warrior seen from behind in silhouette", "medium",
         "low", "golden", False),
 "I34": ("A fallen helmet with a red-dyed plume lying on the white salt flat, dust settling", "detail", "high", "day",
         False),
 "I35": ("Qurayshi horsemen seen at distance fleeing, horses leaping back across the narrow gap of the trench", "wide",
         "high", "day", False),
 "I36": ("Empty white salt flat at dusk, a riderless horse standing alone beside the dropped plume", "wide", "eye",
         "golden", False),
 "I37": ("A lone horseman seen from behind riding out between two Arab and Persian armies on a desert plain under a "
         "high sun", "wide", "over", "day", False),
 "I38": ("Men around a night campfire seen from behind, telling stories, sparks rising", "medium", "over", "night", False),
 "I39": ("Stylised shadow play on a tent wall: two duelling figures in silhouette, one falling", "medium", "eye", "night",
         False),
 "I40": ("A warrior seen from behind in silhouette standing still with his sword lowered, firelight", "medium", "over",
         "night", False),
 "I41": ("Old rolled parchments and closed leather-bound codices on a wooden shelf in lamplight, dust in the air",
         "detail", "eye", "interior", False),
 "I42": ("A warrior seen from behind on the salt flat, his open hand raised in calling before his sword hand", "medium",
         "over", "golden", False),
 "I43": ("A violent cold night wind tearing through a besieging camp, tents straining, sparks blown flat", "wide", "eye",
         "night", False),
 "I44": ("Overturned cooking pots and extinguished fires in an abandoned camp at dawn, horsemen seen at distance leaving",
         "wide", "high", "dawn", False),
 "I45": ("The trench at first light, empty and quiet, the narrow gap with its fallen palm trunk", "wide", "eye", "dawn",
         False),
 "I46": ("Muslim defenders seen from behind standing on the spoil mound at sunrise, looking out over the empty plain",
         "wide", "over", "dawn", False),
 "I47": ("Close on the narrow gap in the trench with the fallen palm trunk, dust settling in morning light", "detail",
         "eye", "dawn", False),
 "I48": ("Rows of men seen from behind digging a long trench with iron picks and palm-fibre baskets in grey cold morning "
         "light, breath visible, raw earth piled high", "wide", "high", "dawn", False),
 "I49": ("Palm-fibre baskets full of fresh earth stacked on the bank of a new trench, cold morning mist, no person "
         "visible", "detail", "low", "dawn", False),
 "I50": ("A hard white rock in the floor of the trench shattered into crumbling sand, an iron pickaxe lying beside it, "
         "no person visible", "detail", "low", "day", False),
 "I51": ("A volley of arrows arcing over the dry trench against a pale sky, defenders seen from behind raising round "
         "shields", "wide", "low", "day", False),
 "I52": ("Arrows stuck in the crumbling earth bank of the trench and in a round leather shield lying on the ground",
         "detail", "eye", "day", False),
 "I53": ("A defender seen from behind pressing his hand to his forearm where an arrow struck his sleeve, comrades seen from behind helping him down from the "
         "bank", "medium", "over", "day", False),
 "I54": ("The sun setting red behind the trench line, defenders seen from behind still standing guard with shields, "
         "long shadows", "wide", "eye", "golden", False),
 "I55": ("Defenders seen from behind on the spoil mound facing an immense camp of tents and banners stretching to the "
         "horizon", "wide", "over", "day", False)
}
MAPS = {
 "M01": "trench arc north of Medina, Qurayshi horsemen moving along its outer edge, the narrow point highlighted",
 "M02": "horsemen crossing at the narrow point into the salt flat between the trench and the hill of Sal'",
 "M03": "Muslim party closing the narrow point behind them, the horsemen cut off on the salt flat",
}
COMPARE = {"C01": "split screen of two old manuscript-style lists of riders, one marked earlier and one later"}

sl = []
for k, (subj, size, angle, light, amr) in IMG.items():
    e = {"id": k, "subject": subj, "size": size, "angle": angle, "light": light}
    if amr:
        e["permitted_visible_subject"] = AMR
    sl.append(e)
jw("shotlist.json", sl)

# طابور كوديكس: أمر كل صورة بعد فحصه، وشرط قبولها (tools/queue_contract_guard.py يرفض الطابور بدونه)
import sys as _sys
_sys.path.insert(0, str(HERE.parents[2] / "tools"))
from image_prompts import REVIEW_KEYS, bible as _bible, compose  # noqa: E402

BB = _bible(str(P))
MUST_NOT_ALL = ["any woman", "the Prophet in any form, even as light or silhouette", "crosses, domes, minarets, stirrups, "
                "curved scimitars or gunpowder", "any text, letters, numbers, logos or watermarks", "blood or gore",
                "modern objects, paved roads or buildings", "extra fingers, fused hands or broken weapons"]
queue = []
for e in sl:
    face = bool(e.get("permitted_visible_subject"))
    queue.append({
        "file": "images/%s.jpg" % e["id"], "prompt": compose(e, BB), "size": [3344, 1882],
        "accept": {
            "must_show": e["subject"].split(",")[0],
            "must_not": (["any face other than %s; every other figure from behind or in silhouette" % AMR] if face
                         else ["any visible human face; every figure from behind, in silhouette or at distance"]) + MUST_NOT_ALL,
            "review": list(REVIEW_KEYS), "max_attempts": 3, "min_sharpness": 120,
            "quality": "generate at the tool's native 16:9 size (1672x941), then upscale exactly 2x with "
                       "RealESRGAN_x2plus only (never a plain resize) to 3344x1882 and record it under upscale; no clipped highlights over 1% and no crushed shadows over 3%; key action "
                       "inside the central 90% (TV safe area); same palette, lens and grain as style_bible.json",
            "on_fail": "regenerate up to 3 times, then change the shot size or angle; never accept a weaker image"},
    })
jw("queue_items.json", queue)
routed = {k: {"kind": "battle_map", "tool": "tools/battlemap.py", "must_show": v} for k, v in MAPS.items()}
routed.update({k: {"kind": "comparison_card", "tool": "tools/cards.py", "must_show": v} for k, v in COMPARE.items()})
jw("routed_assets.json", routed)

# اللقطات: لقطة لكل كتلة، ولقطات صامتة (hold) للأكشن في الافتتاح؛ تشترك اللقطات في الصورة بحركة مختلفة
MOVES = ["dolly_in", "pan_right", "dolly_out", "pan_left", "tilt_up", "orbit_left"]
base = lambda i: i if i in IMG or i in MAPS or i in COMPARE else i.rstrip("bc")
shots, seen, tg = [], {}, 0.0
for s in S:
    for x in s["blocks"]:
        img = base(x["img"])
        seen[img] = seen.get(img, 0) + 1
        sh = {"id": "S%03d" % (len(shots) + 1), "file": img,
              "move3d": MOVES[(len(shots) + seen[img]) % len(MOVES)], "kind": "kb3d"}
        if x["hold"]:
            sh.update(blocks=[], hold=x["hold"])
            dur = x["hold"]
        else:
            sh["blocks"] = [x["id"]]
            dur = words(x["text"]) * 0.46
        if img.startswith("M"):
            # الخريطة صورة جاهزة من المولّد بأسمائها (بند بطاقة صريح) تُحرَّك بـkb3d؛ battlemap يحتاج طبقات أسهم لم تُطلب
            sh["kind"] = "map"
        elif img.startswith("C"):
            sh["kind"] = "compare"
        elif tg < 60.0:
            # الدقيقة الأولى حيّة كلها: مقطع فيديو من الصورة نفسها (لا لقطة ساكنة أطول من 4 ث)
            sh.update(kind="live", clip=sh["id"],
                      video_prompt="slow cinematic push with natural motion: dust drifting, horse mane and cloth moving "
                                   "in wind; steady camera, no shake, no morphing, faces unchanged")
        shots.append(sh)
        tg += dur
jw("shots.json", shots)

# ── العناوين والمصغرات ─────────────────────────────────────────
TITLES = [
 {"id": "a", "title": "عمرو بن عبد ود يعبر الخندق فيخرج إليه علي وحده",
  "thumb_text": "من يبارز؟",
  "complement_reason": "العنوان يسمي الرجلين والعبور، والمصغرة تنقل صيحة التحدي نفسها بوجه عمرو"},
 {"id": "b", "title": "فارس قريش يقتحم الخندق وينادي من يبارز",
  "thumb_text": "اقتحم الخندق",
  "complement_reason": "العنوان يحكي النداء، والمصغرة تجمّد لحظة القفز فوق الخندق"},
 {"id": "c", "title": "مبارزة علي بن أبي طالب وعمرو بن ود في الخندق",
  "thumb_text": "ما أحب أن أقتلك",
  "complement_reason": "العنوان بلفظ البحث الأشهر، والمصغرة بجملة عمرو قبل النزال"},
]
THUMBS = [
 {"id": "a", "file": "thumb-a.jpg", "text": ["من يبارز؟"], "source_asset": "images/I17.jpg",
  "concept": "وجه عمرو بن عبد ود قريبًا جدًا يصرخ بالتحدي وسيفه مرفوع، نهار ساطع عالي التباين، غبار أبيض من السبخة، "
             "والريشة الحمراء على خوذته اللون الوحيد الحار",
  "evidence": ["وجه الخصم بانفعاله (هرمز: المصغرة C بوجه هرمز فازت)", "نهارية زاهية (ثلاث من الناجحات الأربع)",
               "كلمتان، بلا شارة حلقة"]},
 {"id": "b", "file": "thumb-b.jpg", "text": ["اقتحم", "الخندق"], "source_asset": "images/I01.jpg",
  "concept": "فرس ضخم في الهواء فوق خندق ضيق، وعمرو عليه يزأر، والتراب يتطاير من حافة الخندق، لقطة منخفضة من داخل الخندق "
             "نحو السماء الزرقاء",
  "evidence": ["مشهد حي واضح بفعل واحد (وصفة الناجحات)", "إضاءة نهارية عالية التباين", "كلمتان تعيدان وعد العنوان"]},
 {"id": "c", "file": "thumb-c.jpg", "text": ["ما أحب", "أن أقتلك"], "source_asset": "images/I31.jpg",
  "concept": "عمرو راجلًا بسيف وترس ينظر باحتقار إلى رجل واحد واقف أمامه نراه من الخلف بلا وجه، دائرة غبار حولهما، "
             "ضوء غروب ذهبي جانبي",
  "evidence": ["خصم مسمى يفعل فعلًا محددًا أمام البطل (شرط النجاح 2)", "جملة مأثورة قصيرة تفتح سؤالًا",
               "اختبار ضوء ذهبي مقابل النهار الساطع في أ وب"]},
]
TAIL = ("Keep it photoreal, matching the attached film still. Arabic letters must be correct, connected and right-to-left, "
        "bold white with a thick black outline, very large and readable on a phone screen. No other text, no logo, no episode "
        "number, no badge, no border. No woman, no blood, and the Prophet never shown in any form. Output 1920x1080, 16:9, "
        "JPG under 2 MB.")
CHATGPT = {
 "a": "Using the attached film still images/I17.jpg, make a YouTube thumbnail, 1920x1080, 16:9. Crop tight on the Qurayshi "
      "champion Amr ibn Abd Wudd's face as he shouts his challenge: eyes wide, mouth open, veins on his neck, sword raised at "
      "the right edge. Bright hard midday sun, high contrast, white salt-flat dust behind him, his red-dyed plume the only warm "
      "colour. Put this exact Arabic text on one line in the left third: «من يبارز؟». " + TAIL,
 "b": "Using the attached film still images/I01.jpg, make a YouTube thumbnail, 1920x1080, 16:9. Low angle from inside a dry "
      "trench looking up at a huge Arabian horse in mid-air across the gap against a deep blue sky, its rider Amr ibn Abd "
      "Wudd roaring, earth and dust bursting from the trench edge. Crisp daylight, strong contrast. Put this exact Arabic text "
      "on two lines in the lower left: line 1 «اقتحم», line 2 «الخندق». " + TAIL,
 "c": "Using the attached film still images/I31.jpg, make a YouTube thumbnail, 1920x1080, 16:9. Amr ibn Abd Wudd on foot "
      "with sword and round shield, looking down with contempt at a single warrior who stands before him seen only from "
      "behind, his face never visible. A ring of dust around them on the salt flat, warm golden side light at sunset. Put "
      "this exact Arabic text on two lines at the top right: line 1 «ما أحب», line 2 «أن أقتلك». " + TAIL,
}
for t in THUMBS:
    t["chatgpt_prompt"] = CHATGPT[t["id"]]
jw("titles.json", {"pairs": TITLES})
jw("thumbs.json", {"thumbs": THUMBS})

DESC = ("عمرو بن عبد ود، فارس قريش، عبر أضيق موضع في الخندق يوم غزوة الأحزاب، ووقف في السبخة ينادي: من يبارز؟\n"
        "فخرج إليه علي بن أبي طالب رضي الله عنه وحده. ما الذي ثبت من خبر تلك المبارزة، وما الذي زاده الناس عليها؟\n\n"
        "{CHAPTERS}\n\n"
        "المصادر ودرجة كل خبر:\n"
        "١. عبور عمرو ومن معه من أضيق موضع، والنداء والحوار وهزيمة الخيل: البداية والنهاية لابن كثير (4/ 105) عن ابن إسحاق، حسن عند أهل المغازي.\n"
        "٢. قتل علي عمرًا مبارزة: المستدرك للحاكم (3/ 33)، صححه الحاكم ووافقه الذهبي.\n"
        "٣. الخبر كاملًا برواية ابن إسحاق: السنن الكبرى للبيهقي (18/ 431)، مرسل معتمد عند أهل المغازي.\n"
        "٤. الحفر في الغداة الباردة مع الجوع، ونقل التراب، والكدية، وإصابة سعد بن معاذ، وفوات صلاة العصر، و«الآن نغزوهم ولا يغزوننا»: "
        "صحيح البخاري، كتاب المغازي، باب غزوة الخندق (4099، 4101، 4106، 4111، 4122، 4109).\n"
        "٥. خبر بني قريظة يوم الخندق: صحيح البخاري، كتاب الجهاد (2846).\n"
        "٦. بعث حذيفة بن اليمان ليلة الريح: صحيح مسلم، كتاب الجهاد والسير، باب غزوة الأحزاب (1788).\n"
        "٧. «إذ جاءوكم من فوقكم ومن أسفل منكم وإذ زاغت الأبصار وبلغت القلوب الحناجر»: سورة الأحزاب، الآيتان 9 و10.\n"
        "٨. حكاية البصاق في وجه علي: لا يُعرف لها أصل في كتب السيرة والمغازي.\n\n"
        "المشاهد المصوّرة رسوم توضيحية مولّدة بالذكاء الاصطناعي، لا تُظهر وجوه الصحابة ولا تصوّر النبي ﷺ.\n\n"
        "#غزوة_الخندق #علي_بن_أبي_طالب #عمرو_بن_ود")
CLAIMS = {
 "K1": {"text": "عبور عمرو ومن معه، والنداء والحوار والنزال وهزيمة الخيل، وصفة عمرو يوم بدر وأحد والخندق",
        "book": "البداية والنهاية لابن كثير", "volume": "4", "page": "105", "grade": "حسن"},
 "K2": {"text": "قتل علي عمرا مبارزة", "book": "المستدرك للحاكم", "volume": "3", "page": "33", "grade": "ثابت"},
 "K3": {"text": "الخبر كاملا برواية ابن إسحاق", "book": "السنن الكبرى للبيهقي", "volume": "18", "page": "431",
        "grade": "حسن"},
 "K4": {"text": "الآن نغزوهم ولا يغزوننا", "book": "صحيح البخاري", "number": "4109", "grade": "ثابت"},
 "K5": {"text": "الحفر في الغداة الباردة والجوع، ونقل التراب، والكدية، وسهم سعد، وفوات العصر",
        "book": "صحيح البخاري", "number": "4099، 4101، 4106، 4111، 4122", "grade": "ثابت"},
 "K6": {"text": "زاغت الأبصار وبلغت القلوب الحناجر، والريح", "book": "القرآن الكريم", "number": "الأحزاب 9–10",
        "grade": "ثابت"},
 "K7": {"text": "حكاية البصاق لا أصل لها في كتب السيرة", "book": "كتب السيرة والمغازي (لا أصل لها فيها)",
        "grade": "لا أصل لها"},
 "K9": {"text": "نقض بني قريظة عهدهم وبعث الزبير يأتي بخبرهم يوم الخندق", "book": "صحيح البخاري",
        "number": "2846", "grade": "ثابت"},
 "K8": {"text": "بعث حذيفة ليلة الريح ورؤيته أبا سفيان يصلي ظهره بالنار", "book": "صحيح مسلم", "number": "1788",
        "grade": "ثابت"},
}
jw("claims.json", CLAIMS)
publish = {"slug": "khandaq-amr", "genre": "battle", "hero": "علي بن أبي طالب", "publicNow": False,
           "thumbs": [{"bg": "I17", "l1": "من يبارز؟"}, {"bg": "I01", "l1": "اقتحم", "l2": "الخندق"},
                      {"bg": "I31", "l1": "ما أحب", "l2": "أن أقتلك"}],
           "film": {"title": TITLES[0]["title"], "title_b": TITLES[1]["title"], "title_c": TITLES[2]["title"],
                    "description": DESC,
                    "tags": ["غزوة الخندق", "علي بن أبي طالب", "عمرو بن ود", "عمرو بن عبد ود", "مبارزة علي وعمرو بن ود",
                             "غزوة الأحزاب", "معارك الإسلام"]}}
jw("publish.json", publish)

plan = {
 "channel": "history", "slug": "khandaq-amr-ibn-wudd", "format": "تحقيق_روايات",
 "topic": "عبور عمرو بن عبد ود الخندق ومبارزة علي بن أبي طالب له يوم الأحزاب",
 "angle": "تتبع ما ثبت من خبر عبور فارس قريش الثغرة الضيقة في الخندق ومن خرج إليه، وفصله عما أضافه القصاصون بعد قرون",
 "central_question": "ما الذي يصح في خبر الفارس العامري الذي اقتحم الخندق وطلب المبارزة، وما الذي أضيف إليه",
 "structure": [s["title"] for s in S],
 "duration_min": round(RUNTIME / 60, 1),
 "title": TITLES[0]["title"], "titles": [x["title"] for x in TITLES[1:]],
 "thumbnail_concept": THUMBS[0]["concept"],
 "description_opening": DESC.split("\n")[0],
}
jw("film_plan.json", plan)

cards = [
 ("عبور عمرو ومن معه من أضيق موضع في الخندق", "البداية والنهاية", "4", "105", "حسن", "وعبوره الخندق مشهور عند أهل المغازي"),
 ("قتل علي عمرا مبارزة", "المستدرك للحاكم", "3", "33", "ثابت", "وقتل علي له مبارزة ثابت"),
 ("خبر المبارزة كاملا برواية ابن إسحاق", "السنن الكبرى للبيهقي", "18", "431", "حسن", "وخبر المبارزة كله محفوظ عند أهل السير"),
]
fp = {"runtime_s": RUNTIME, "kind": "battle",
      "source_cards": [{"at_s": at(v), "dur_s": 3, "claim": c, "book": bk, "volume": vo, "page": pg, "grade": g,
                        "voice": v, "asset": "cards/c%d.png" % (i + 1)} for i, (c, bk, vo, pg, g, v) in enumerate(cards)],
      "weak_reports_kept": [],
      "comparisons": [{"at_s": at("وأخبار متأخرة تضع بينهم"), "dur_s": 6,
                       "reports": ["عبر مع عمرو عكرمة وهبيرة وضرار", "أخبار متأخرة تذكر خالدا بينهم"],
                       "preferred": "الأخبار الأقدم", "why": "أقدم وعليها أهل المغازي", "asset": "cmp/C01.png"}],
      "myth_segment": {"at_s": at("فقد زاد عليها الناس"), "dur_s": round(sum(words(x["text"]) for x in S[-2]["blocks"]) * SEC),
                       "myth": "بصق عمرو في وجه علي فتركه حتى يسكن غضبه",
                       "why_dropped": "لا يعرف لها أصل في كتب السيرة، والثابت أنه دعاه إلى الإسلام قبل النزال"},
      "maps": [{"at_s": at("يبحثون عن موضع"), "dur_s": round(sum(words(x["text"]) for s in S for x in s["blocks"]
                                                                  if x["img"].startswith("M")) * SEC),
                "battle": "الخندق", "movement": "عبور الخيل من الثغرة الضيقة إلى السبخة ثم سدّها خلفهم",
                "asset": "maps/M01.png"}]}
jw("fingerprint.json", fp)
print("✅ %d كتلة · %d فصل · %d صورة · %d لقطة · %d ث (%.1f د)" % (len(blocks), len(sections), len(IMG), len(shots),
                                                                   RUNTIME, RUNTIME / 60))

# مراجعة اتجاه الأفعال (الحارس اللفظي): الفاعل والمفعول والمصدر لكل فعل قتل ومبارزة
REV = "Claude — مراجعة 2026-12-14 على نص البداية والنهاية والمستدرك"
SRC1, SRC2 = "البداية والنهاية 4/ 105", "المستدرك للحاكم 3/ 33"
jw("lexical_review.json", {"direction": [
 {"text": "من يبارز", "verb": "بارز", "subject": "من يخرج من المسلمين", "object": "عمرو بن عبد ود",
  "note": "عمرو هو المنادي الطالب للمبارزة", "source": SRC1, "reviewer": REV},
 {"text": "وينادي من يبارز", "verb": "بارز", "subject": "من يخرج من المسلمين", "object": "عمرو بن عبد ود",
  "note": "فاعل ينادي عمرو", "source": SRC1, "reviewer": REV},
 {"text": "فقتله علي", "verb": "قتل", "subject": "علي بن أبي طالب", "object": "عمرو بن عبد ود", "source": SRC1,
  "reviewer": REV},
 {"text": "وقتل علي له مبارزة", "verb": "قتل", "subject": "علي بن أبي طالب", "object": "عمرو بن عبد ود",
  "source": SRC2, "reviewer": REV},
 {"text": "كي لا يقتله لنفسه بل لله", "verb": "قتل", "subject": "علي بن أبي طالب", "object": "عمرو بن عبد ود",
  "source": "الحكاية المردودة نفسها كما تُحكى؛ لا أصل لها", "reviewer": REV},
]})

# ورقة إشارات المؤثّرات مراجَعة يدوياً ومحفوظة بجوار هذا الملف
import shutil as _sh
if (HERE / "sfx_cues.json").exists():
    _sh.copy(HERE / "sfx_cues.json", P / "sfx_cues.json")
