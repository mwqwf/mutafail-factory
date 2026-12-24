# -*- coding: utf-8 -*-
# صور الفيلم: (الوصف، الحجم، الزاوية، الضوء، الوجه المسموح، فئة اللقطة، حركة أجسام؟)
# ⛔ لا وجه لعمر ولا أنس ولا الزبير ولا أي مسلم رضي الله عنهم: من الظهر أو الظل أو اليد وحدها. الوجه الوحيد للهرمزان وهو أسير قبل إسلامه.
HU = "Hormuzan, the captive Persian governor"
FOE = "pale sweating skin, restless wide eyes and a sly uneasy look, nothing noble or serene in his face"   # visual_guard: foe_not_glorified
LOOK = "a heavy middle-aged man with a curled black beard, a small gold crown set with red stones and a stiff gold brocade robe"
D, M, C, R, T, N = "وثائق_وبطاقات", "مجلس_قرار", "اشتباك", "مسير_وحركة", "تضاريس", "طبيعة_وأجواء"
IMG = {
 "I01": ("%s, %s, hands bound in front of him, led on foot into a mudbrick oasis town at sunrise, %s, escort riders seen from behind"
         % (HU, LOOK, FOE), "medium", "low", "golden", HU, R, 1),
 "I02": ("A narrow mudbrick lane with plain low houses and palm-trunk doors, a man in a gold brocade robe seen from behind walking "
         "between two warriors seen from behind, turning his head in search of a palace that is not there", "wide", "over", "day", None, R, 1),
 "I03": ("A man in a plain patched wool cloak asleep on bare ground beside a palm-trunk pillar, seen from behind, his head covered by "
         "the rough hood of the cloak, shafts of light through a palm-frond roof, nobody guarding him", "wide", "high", "interior", None, M, 0),
 "I04": ("%s, %s, standing silent with lowered chin in a dim palm-roofed hall, %s, bound hands before his belt"
         % (HU, LOOK, FOE), "medium", "eye", "interior", HU, M, 0),
 "I05": ("The hem of a stiff brown and gold brocade robe with winged-bird medallions, exactly the robe of I06, over plain Persian boots, "
         "and the long shadow of a tall standing man falling across the sandy floor toward them, no person visible above the knees",
         "detail", "high", "interior", None, M, 0),
 "I06": ("%s seen very close, cracked lips just parted to speak, a bead of sweat under the edge of his gold crown, %s"
         % (HU, FOE), "close", "eye", "interior", HU, M, 1),
 "I07": ("A straight plain sword half drawn from a worn leather scabbard, sunlight running along the blade, only a hand and a wool "
         "sleeve in the frame, no person visible", "detail", "low", "interior", None, D, 1),
 "I08": ("A tall man in a patched wool cloak seen from behind, one open palm lifted in the gesture of speak, a crowned captive small "
         "and blurred at distance in front of him, seated men in silhouette", "medium", "over", "interior", None, M, 1),
 "I09": ("A lone young man in a travel-stained white robe seen from behind standing in a sunlit doorway, a sheathed sword on his "
         "belt, his shadow stretching into the dark hall", "wide", "eye", "interior", None, M, 0),
 "I10": ("A great walled Persian city of pale baked brick on a rocky bank above a wide green river, tall towers and a citadel "
         "over it, no person visible", "wide", "aerial", "golden", None, T, 0),
 "I11": ("A parchment treaty torn in two on a carved cedar table, a cracked clay seal beside it, no person visible, no readable "
         "writing", "detail", "high", "interior", None, D, 0),
 "I12": ("A mounted Arab commander seen from behind at the moment an arrow strikes his round shield and throws him back in the "
         "saddle, high brick walls beyond", "medium", "low", "day", None, C, 1),
 "I13": ("A warrior seen from behind crouching over a fallen man, holding a round leather shield above him as arrows stick in it, "
         "both faces hidden", "medium", "high", "day", None, C, 1),
 "I14": ("A massive wooden city gate burning in the night, flames climbing between its iron bands, a single warrior in silhouette "
         "with a torch walking away from it", "wide", "low", "night", None, C, 1),
 "I15": ("A blackened charred gateway bricked up from inside at dawn, thin smoke, the huge wall above it still whole, no person "
         "visible", "wide", "low", "dawn", None, T, 0),
 "I16": ("An army camp of goat-hair tents on a river plain before a distant walled city, small groups of warriors seen from behind, "
         "no central or leading figure", "wide", "aerial", "day", None, R, 0),
 "I17": ("A lean man in two worn dusty cloths sitting alone at the edge of the camp seen from behind, uncombed hair in the wind, "
         "other warriors at distance passing without noticing him", "medium", "eye", "golden", None, N, 0),
 "I18": ("Two brothers in arms seen from behind sitting side by side on a river bank at dusk, their two plain swords laid on the "
         "ground between them", "wide", "eye", "golden", None, N, 0),
 "I19": ("Ranks of armoured Persian infantry with tall wicker shields pouring out of a city gate, seen from the side at distance, "
         "spears lowered, faces in shadow", "wide", "low", "day", None, C, 1),
 "I20": ("A broken Arab battle line stepping back through haze, warriors seen from behind, shields raised, a fallen plain banner "
         "in the foreground", "wide", "over", "day", None, C, 1),
 "I21": ("Several warriors seen from behind turning toward one man in worn cloths who stands still among them, his back to the "
         "viewer", "medium", "eye", "day", None, C, 1),
 "I22": ("A man in worn dusty cloths seen from behind on open ground, both hands raised to a stormy sky with one break of light, "
         "a straight sword planted in the ground beside him", "wide", "low", "day", None, C, 0),
 "I23": ("A wall of Arab warriors seen from behind charging as one across a dry field toward a Persian line, plain banners "
         "streaming", "wide", "over", "day", None, C, 1),
 "I24": ("Persian soldiers seen from behind at distance scrambling down into a long defensive ditch and running for a narrow gate, "
         "dropped wicker shields", "wide", "aerial", "day", None, C, 1),
 "I25": ("A straight sword lying alone on trampled ground beside a folded worn cloth at sunset, no person visible", "detail", "low",
         "golden", None, D, 0),
 "I26": ("A kneeling young man in a white robe seen from behind, holding a plain sword flat across his palms, the walled city dark "
         "at distance under the last light", "medium", "over", "golden", None, N, 0),
 "I27": ("A cloaked man seen from behind slipping between tents at night toward a lamp-lit tent, a guard in silhouette lowering "
         "his spear to stop him", "medium", "over", "night", None, M, 1),
 "I28": ("An older Persian townsman in a dark embroidered coat seen from behind, kneeling on a mat in a lamp-lit tent before a "
         "seated commander who is only a silhouette", "medium", "over", "night", None, M, 1),
 "I29": ("Two hands facing each other across a low table with an oil lamp, one in an embroidered Persian cuff and one in a plain "
         "wool sleeve, no person visible", "close", "eye", "night", None, M, 1),
 "I30": ("Warriors standing around a tent at night seen from behind, all listening, lamplight leaking through the open flap, "
         "stars above", "wide", "eye", "night", None, M, 0),
 "I31": ("A dark river running under the foot of a high brick wall at night, a low black opening where the water goes in, no person "
         "visible", "wide", "low", "night", None, T, 0),
 "I32": ("A broad-shouldered warrior seen from behind stepping out of a line of standing men toward a lamp, his hand on his own "
         "chest", "medium", "over", "night", None, M, 1),
 "I33": ("A man in white clothes with a short dagger tied at his belt seen from behind, wading waist deep into a moonlit river, "
         "ripples spreading", "wide", "over", "night", None, R, 1),
 "I34": ("Two swimmers seen from behind at distance, one in white and one in dark clothes, crossing black water toward a tall "
         "brick wall with a single torch on it", "wide", "high", "night", None, R, 1),
 "I35": ("A swimmer in white seen from behind entering a half-flooded brick arch at the foot of a wall, moonlight on the water "
         "behind him, blackness ahead", "medium", "over", "night", None, R, 1),
 "I36": ("A very low flooded brick tunnel, far inside it the small dark silhouette of a man under a loose heavy white cloak seen "
         "from behind crawling low through the water toward one faint lamp", "wide", "low", "night", None, R, 1),
 "I37": ("A tall vaulted brick water channel, two men in silhouette walking upright through knee-deep water, light rippling on "
         "the walls", "wide", "eye", "night", None, R, 1),
 "I38": ("A man in wet white clothes seen from behind rising out of a stone cistern into a sleeping brick courtyard inside a "
         "Persian city, a bright moon above the roofs", "wide", "low", "night", None, R, 1),
 "I39": ("Two men in plain robes and turbans seen from behind at distance in the shadow of a narrow brick street, one in white "
         "and one in brown, the battlements and the stairway of a great gate ahead of them", "wide", "eye", "night", None, R, 1),
 "I40": ("%s, %s, lounging on cushions among his nobles in a bright lamp-lit hall, a silver cup in his hand, laughing coarsely, %s, "
         "seen through a carved wooden lattice" % (HU, LOOK, FOE), "wide", "high", "interior", HU, M, 1),
 "I41": ("A wet hand closing around the handle of a short dagger in the dark, stripes of lamplight falling through a lattice across "
         "the blade, no person visible", "detail", "eye", "night", None, D, 1),
 "I42": ("A man in white seen from behind pressed against a dark wall one step from a bright doorway, dagger held low, a companion "
         "in silhouette gripping his arm", "medium", "over", "night", None, C, 1),
 "I44": ("A dagger sliding back into its plain sheath in the dark, water dripping from the sleeve, no person visible", "detail",
         "low", "night", None, D, 1),
 "I45": ("A bareheaded man with short dark hair in plain loose white clothes seen from behind walking away along a dark canal between "
         "brick houses, the bright windows of a feast far behind him across the water", "wide", "eye", "night", None, R, 0),
 "I46": ("Hundreds of lightly dressed warriors seen from behind standing up together on a dark river bank at nightfall, one "
         "torch", "wide", "over", "night", None, R, 1),
 "I47": ("Mail shirts, helmets and round shields left in a long heap on the river sand by torchlight, bare footprints leading to "
         "the water, no person visible", "wide", "high", "night", None, D, 0),
 "I48": ("Two hands passing a plain straight sword in its scabbard to two open hands by lamplight, wool sleeves only, no person "
         "visible", "close", "eye", "night", None, D, 1),
 "I49": ("A warrior in white seen from behind leaping from a bank into a dark river, dozens of men in silhouette leaping after "
         "him, spray lit by the moon", "wide", "low", "night", None, C, 1),
 "I50": ("A long line of swimmers' heads seen from above at distance crossing moonlit water toward a black opening in a city wall, "
         "wakes trailing like birds on a lake", "wide", "aerial", "night", None, R, 1),
 "I51": ("A small group of soaked warriors in silhouette standing in a stone cistern court, one man in white seen from behind "
         "looking back at the empty dark water", "wide", "high", "night", None, C, 1),
 "I52": ("Warriors in silhouette splitting at a dark brick crossroads, some running toward a barred gate and some up a wall "
         "stairway", "wide", "aerial", "night", None, C, 1),
 "I53": ("A warrior in white seen from behind on top of a city wall raising a sword against an armoured Persian guard who thrusts "
         "down with a short spear, stars behind them", "medium", "low", "night", None, C, 1),
 "I54": ("A man lying in shadow at the foot of battlements under a saddle blanket, one arm lifted and pointing the others onward, "
         "warriors seen from behind running past", "wide", "eye", "night", None, C, 1),
 "I55": ("A huge city gate swinging open from inside at first light, a flood of warriors in silhouette pouring through with raised "
         "swords", "wide", "low", "dawn", None, C, 1),
 "I56": ("Close fighting in a brick street at sunrise, warriors seen from behind pressing Persian guards back under arches, shafts "
         "of sun through smoke", "wide", "over", "dawn", None, C, 1),
 "I57": ("%s, %s, starting up from a bench beside an overturned silver table and staring at the ceiling, %s"
         % (HU, LOOK, FOE), "medium", "low", "dawn", HU, M, 1),
 "I58": ("A round brick citadel ringed by warriors seen from behind at distance, archers' slits dark, dust in hard daylight",
         "wide", "aerial", "day", None, C, 0),
 "I59": ("%s, %s, on a citadel roof drawing a tall Persian bow at the viewer's left, a full quiver beside him, %s"
         % (HU, LOOK, FOE), "medium", "low", "day", HU, C, 1),
 "I60": ("Warriors seen from behind looking up at a citadel parapet, round shields held over their heads, two spent arrows in the "
         "ground before them", "medium", "low", "day", None, C, 0),
 "I61": ("A tall Persian bow and a quiver of arrows falling onto stone steps, two hands in gold brocade cuffs held out toward a "
         "rope, no person visible above the arms", "detail", "high", "day", None, D, 1),
 "I62": ("A small camel caravan crossing a red desert, a crowned captive in a gold robe on one camel and a young rider in white "
         "right behind him, both seen from behind", "wide", "over", "golden", None, R, 1),
 "I63": ("A crowned captive in a gold robe seen from behind, standing small in the middle of a palm-roofed hall, a ring of seated "
         "men in silhouette around him", "wide", "high", "interior", None, M, 0),
 "I64": ("%s, %s, speaking with bound hands spread, %s, a dark blurred shoulder of a listener in the foreground"
         % (HU, LOOK, FOE), "medium", "over", "interior", HU, M, 1),
 "I65": ("A tall man in a patched wool cloak in silhouette against a bright doorway, turning toward a young man in white who is "
         "seen from behind", "medium", "eye", "interior", None, M, 1),
 "I66": ("A young man in a white robe seen from behind, one hand held out as he explains, a tall cloaked man in silhouette "
         "listening beside a palm-trunk pillar", "medium", "low", "interior", None, M, 1),
 "I67": ("A clenched fist tightening around the hilt of a plain sword against a patched wool cloak, no person visible", "detail",
         "eye", "interior", None, M, 1),
 "I68": ("A young man in a white robe seen from behind alone in a shaft of light, head bowed, the hall around him sunk in "
         "darkness", "wide", "high", "interior", None, M, 0),
 "I69": ("A young man in white seen from behind stepping between a tall cloaked man in silhouette and a kneeling crowned captive "
         "in a gold robe, one arm out as a barrier", "wide", "eye", "interior", None, M, 1),
 "I70": ("The soft shadows of two upright men in plain robes and turbans side by side on a mudbrick wall, broad blurred shapes without "
         "any profile, no crown, dust in the light, no person visible", "medium", "eye", "interior", None, M, 1),
 "I71": ("Rows of seated men in plain robes seen from behind, all turning toward a standing young man in white at distance",
         "wide", "over", "interior", None, M, 1),
 "I72": ("A leather whip handle and a plain sword on a woven palm mat, a man's shadow falling over both, no person visible",
         "detail", "high", "interior", None, D, 0),
 "I73": ("A young man in white seen from behind hurrying out through a palm-trunk doorway into blinding noon light and an empty "
         "lane", "medium", "over", "day", None, R, 1),
 "I74": ("A tall broad warrior in a yellow turban seen from behind at the corner of a sunlit mudbrick lane, a young man in white "
         "facing him with his back to the viewer in shadow", "medium", "eye", "day", None, M, 1),
 "I75": ("Two men seen from behind, one in a yellow turban and one in white, entering a dark palm-roofed hall together, light "
         "flooding in around them", "wide", "low", "interior", None, M, 1),
 "I76": ("A plain straight sword resting almost fully in its worn scabbard, held by one hand under a rough patched brown wool sleeve, "
         "the same cloak as in I67, dust floating in one shaft of light, no person visible", "detail", "eye", "interior", None, D, 1),
 "I77": ("A Persian soldier seen from behind lowering his spear in a reed field while an Arab rider at distance raises an open "
         "empty hand", "wide", "eye", "golden", None, C, 1),
 "I78": ("A gold crown lying on a woven palm mat beside a folded plain white robe, soft morning light, no person visible", "detail",
         "high", "interior", None, D, 0),
 "I79": ("Two men in plain robes seen from behind sitting together over a drawing in the sand at dusk, one of them pointing, an oil "
         "lamp between them", "medium", "over", "golden", None, M, 1),
 "I81": ("A simple drawing of a bird with spread wings traced by a finger in smooth sand, warm low light, no person visible",
         "detail", "high", "golden", None, D, 0),
 "I80": ("An open palm-trunk doorway at sunset seen from inside a dark simple hall, bright empty light on the floor, a man in a "
         "plain white robe seen from behind walking free into it", "wide", "eye", "golden", None, N, 1),
 "I82": ("A hand under a brown wool sleeve resting firmly on the wrist of another hand under a white linen sleeve that holds a short "
         "dagger lowered, dark brick behind, no person visible", "close", "eye", "night", None, M, 1),
 "I83": ("An abandoned Persian throne hall of tall brick arches at dawn, an empty gilded throne under dust, a torn plain curtain, "
         "light through a broken wall, no person visible", "wide", "low", "dawn", None, N, 1),
 "I84": ("A Persian spear and a plain Arab straight sword in its scabbard laid down side by side on a reed bank beside quiet water, "
         "no person visible", "detail", "high", "golden", None, D, 1),
}
