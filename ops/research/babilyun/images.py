# -*- coding: utf-8 -*-
# صور الفيلم: (الوصف، الحجم، الزاوية، الضوء، الوجه المسموح، فئة اللقطة، حركة أجسام؟)
# ⛔ لا وجه لعمرو ولا الزبير ولا عبادة ولا عمر ولا أي مسلم رضي الله عنهم: من الظهر أو الظل أو اليد وحدها. الوجه الوحيد لقائد حامية الروم.
HU = "The Roman garrison commander"
FOE = "narrow scheming eyes and a thin crooked smirk, nothing noble or serene in his face"   # visual_guard: foe_not_glorified
LOOK = "a heavy clean-shaven man in a bronze scale cuirass over a dark red tunic with a plain red cloak"
AMR = "a man of medium height in a plain sand-coloured wool cloak and a white turban"
ZUB = "a tall lean warrior in a yellow turban and a dark wool tunic with a mail shirt"
D, M, C, R, T, N, F = "وثائق_وبطاقات", "مجلس_قرار", "اشتباك", "مسير_وحركة", "تضاريس", "طبيعة_وأجواء", "عمارة_وحصون"
IMG = {
 "I01": ("%s seen from behind walking alone through a colossal Roman fortress gateway between two round towers of banded brick and "
         "stone, two Roman guards in silhouette on each side" % AMR.capitalize(), "wide", "low", "golden", None, F, 1),
 "I02": ("Two thick arms hugging a heavy rough limestone block on the edge of a parapet directly above a gateway, no person visible "
         "above the shoulders", "close", "high", "day", None, F, 1),
 "I03": ("%s, %s, leaning to the ear of a Roman soldier who is seen from behind and pointing up at the gate roof, %s"
         % (HU, LOOK, FOE), "medium", "eye", "interior", HU, M, 1),
 "I04": ("%s seen from behind walking down a long dark vaulted passage toward a bright gate opening, his shadow long behind him"
         % AMR.capitalize(), "wide", "eye", "interior", None, F, 1),
 "I05": ("An Arab man in a striped cloak seen from behind passing close beside a man in a sand-coloured cloak also seen from behind, "
         "their shoulders almost touching in a torch-lit passage", "medium", "over", "interior", None, M, 1),
 "I06": ("A pair of leather sandals stopped on worn flagstones exactly at the edge where shade meets sunlight, the hem of a "
         "sand-coloured cloak above them, no person visible above the knees", "detail", "low", "day", None, F, 0),
 "I07": ("A huge limestone block balanced on a parapet lip seen from directly below against a white sky, a trickle of grit on its "
         "edge, no person visible", "medium", "low", "day", None, F, 0),
 "I08": ("A towering fortress wall of banded brick and pale stone at dusk with one thin wooden ladder standing against it, tiny under "
         "the battlements, no person visible", "wide", "low", "golden", None, T, 0),
 "I09": ("A massive Roman river fortress with round twin towers and high walls of banded brick and pale limestone rising between a "
         "broad green Nile and a wide dry trench, a small Arab column seen from behind halted before it", "wide", "over", "day", None, T, 0),
 "I10": ("Rows of black four-pointed iron spikes planted in the dust in front of a wooden trench gate, heat shimmer behind them, no "
         "person visible", "detail", "low", "day", None, T, 0),
 "I11": ("Small groups of Arab warriors seen from behind spread thinly along a long ridge of sand with many plain banners, far apart "
         "from each other", "wide", "aerial", "golden", None, R, 1),
 "I12": ("A wide dry trench seen from its lip with a brick fortress wall beyond it, Roman soldiers in silhouette on the wall shouting "
         "across with cupped hands", "wide", "low", "day", None, T, 1),
 "I13": ("%s seen from behind standing alone at the edge of a deep trench, his few men small in the distance beside him"
         % AMR.capitalize(), "wide", "over", "day", None, T, 0),
 "I14": ("A reed pen beside a folded blank papyrus being tied with a cord by two hands in wool sleeves on a camel saddle, no person "
         "visible", "detail", "high", "golden", None, D, 1),
 "I16": ("A lean desert scout in a brown cloak seen from behind pointing with his whole arm toward a long bare limestone hill, a "
         "cloaked man beside him seen from behind", "medium", "over", "golden", None, T, 1),
 "I17": ("Lines of a hill and a trench drawn with a stick in smooth sand, the stick held by a brown sleeve, no person visible",
         "detail", "high", "golden", None, "خرائط", 1),
 "I18": ("A dense column of Arab horsemen in loose robes seen from behind riding at night along the foot of a long bare limestone hill in open "
         "desert, moonlit dust around the hooves, no torches, no building anywhere in view", "wide", "over", "night", None, R, 1),
 "I19": ("Rows of men in plain robes seen from behind standing in prayer on open sand at first light, their saddled horses waiting "
         "behind them", "wide", "high", "dawn", None, N, 0),
 "I20": ("An Arab battle line seen from behind walking forward with round leather shields and spears toward a distant Roman line at "
         "sunrise", "wide", "over", "dawn", None, C, 1),
 "I21": ("Two lines of infantry meeting shield against shield in thick haze, Arab warriors seen from behind in front, Roman helmets "
         "in shadow beyond", "wide", "eye", "dawn", None, C, 1),
 "I22": ("The backs of a packed Roman infantry rank in scale armour and iron helmets seen from behind on an open sandy plain, all leaning "
         "toward a distant thin Arab line, a bare limestone hill at the left edge of the frame, no building anywhere in view", "medium", "high", "dawn", None, C, 0),
 "I23": ("A wedge of Arab horsemen seen from behind bursting out of a limestone ravine at full gallop toward the unprotected backs of "
         "a Roman line", "wide", "aerial", "dawn", None, C, 1),
 "I24": ("Roman soldiers seen from behind crowding across a narrow trench causeway toward a fortress gate, dropped oval shields on "
         "the ground", "wide", "over", "day", None, C, 1),
 "I25": ("Two enormous iron-bound cedar gates slamming together, a last blade of light between them, no person visible", "medium",
         "low", "day", None, F, 1),
 "I26": ("An empty plain at noon with long tracks of single round horseshoe-shaped hoofprints all ending at a dry trench and a gigantic "
         "silent fortress wall, no person visible", "wide", "aerial", "day", None, T, 0),
 "I27": ("%s seen from behind saddling a grey horse in a small mudbrick courtyard of a desert oasis town, date palms over the wall, a "
         "straight sword hanging from the saddle, no river and no fortress in view" % ZUB.capitalize(), "medium", "eye", "golden", None, R, 1),
 "I28": ("A tall man in a patched wool cloak seen from behind sitting on a mat opposite a man in a yellow turban who is also turned "
         "away, a palm-frond roof above", "medium", "over", "interior", None, M, 0),
 "I29": ("An open palm pushing gently away a sealed governor's ring lying on a folded cloth, a dark wool sleeve, no person visible",
         "detail", "eye", "interior", None, M, 1),
 "I30": ("A courier on a fast camel seen from behind crossing red dunes with a leather letter tube on his back", "wide", "over",
         "golden", None, R, 1),
 "I31": ("Four lone horsemen in silhouette riding side by side at the head of an endless dark column on a desert skyline", "wide",
         "low", "golden", None, R, 1),
 "I84": ("Two mounted warriors seen from behind, one in a yellow turban and one very tall in a dark cloak, looking down from a rise "
         "at a green river valley", "medium", "over", "golden", None, T, 0),
 "I85": ("Thousands of small campfires covering a dark river plain around the black block of a fortress, seen from far above, no "
         "person visible", "wide", "aerial", "night", None, T, 0),
 "I32": ("A wooden traction catapult arm swinging up at the moment of release, a team of men in robes seen from behind pulling its "
         "ropes, the fortress wall beyond", "wide", "low", "day", None, C, 1),
 "I33": ("%s seen from behind and unarmed walking across a trench causeway toward a half-open gate" % AMR.capitalize(), "wide",
         "aerial", "day", None, T, 1),
 "I34": ("%s, %s, seated on a high chair and listening with one raised eyebrow, %s, the blurred shoulder of a cloaked man seen from "
         "behind in the foreground" % (HU, LOOK, FOE), "medium", "over", "interior", HU, M, 1),
 "I35": ("%s, %s, alone beside a bronze lamp rubbing his chin slowly, %s" % (HU, LOOK, FOE), "close", "low", "interior", HU, M, 1),
 "I36": ("A Roman messenger seen from behind running up a narrow spiral stone stairway with a torch", "medium", "low", "interior",
         None, F, 1),
 "I37": ("%s seen from behind and very small passing under a dark gateway arch, the edge of a great stone block jutting over the "
         "parapet right above him" % AMR.capitalize(), "wide", "low", "day", None, F, 1),
 "I38": ("%s seen from behind stepping from deep gate shadow into blinding daylight, his cloak lifted by the wind"
         % AMR.capitalize(), "medium", "eye", "day", None, F, 1),
 "I40": ("A lone horse with an empty saddle standing on the lip of a deep dry ditch at dusk, no person visible", "wide", "eye",
         "golden", None, T, 0),
 "I39": ("%s, %s, waiting beside an empty table laid with many cups, looking toward an open doorway, %s" % (HU, LOOK, FOE), "wide",
         "eye", "interior", HU, M, 0),
 "I42": ("Two robed envoys seen from behind sitting on the ground among Arab warriors who are also turned away, sharing bread by a "
         "small campfire", "medium", "over", "night", None, M, 1),
 "I43": ("Two bareheaded Egyptian envoys with short dark hair in long pale linen tunics, unarmed, seen from behind standing before an empty "
         "cushioned seat under a striped awning, the river glittering beyond them, nobody else in view", "medium", "eye", "day", None, M, 1),
 "I44": ("A ring of men in identical plain robes seen from behind sitting on bare earth around one wooden bowl, nobody set apart",
         "wide", "high", "golden", None, N, 0),
 "I45": ("An old ruler in a rich green silk robe seen from behind standing at a ship's rail, looking across the water at a line of "
         "distant campfires and a dark mountain", "medium", "over", "night", None, T, 0),
 "I46": ("Several robed officials in silhouette rising angrily around a table on a barge, one overturned stool", "medium", "low",
         "night", None, M, 1),
 "I47": ("A very tall man in a dark cloak seen from behind standing in prayer on open sand, a saddled black horse beside him, the "
         "fortress far off", "wide", "eye", "golden", None, N, 0),
 "I48": ("A troop of Roman horsemen in silhouette with bright belts riding out of a distant fortress gate across a trench causeway",
         "wide", "low", "golden", None, R, 1),
 "I49": ("A very tall man in a dark cloak seen from behind vaulting onto a rearing black horse, sand flying from its hooves",
         "medium", "low", "golden", None, C, 1),
 "I50": ("One horseman in a dark cloak seen from behind chasing a whole troop of fleeing Roman riders across a plain", "wide", "over",
         "golden", None, C, 1),
 "I51": ("Gold-studded belts, cloaks and leather bags tumbling onto the sand among galloping hooves, no person visible", "detail",
         "low", "golden", None, C, 1),
 "I52": ("A black horse at full stretch leaping past a scattered trail of shining belts, its lone rider in a dark brown cloak and a white "
         "turban seen from behind, only fleeing Roman riders tiny in the distance ahead of him, nobody on foot", "medium", "eye", "golden", None, C, 1),
 "I53": ("Stones raining from high battlements onto open ground around a lone rider in a dark brown cloak and a white turban on a black "
         "horse, seen from behind, lifting a round leather shield", "wide", "high", "golden", None, C, 1),
 "I54": ("A very tall man seen from behind standing again in prayer on the same footprints in the sand at sunset, his black horse "
         "beside him with lowered head", "wide", "over", "golden", None, N, 0),
 "I55": ("A calm wide bend of the Nile at twilight with papyrus reeds and a single egret rising, no person visible", "wide",
         "aerial", "golden", None, T, 0),
 "I56": ("The great fortress wall black against a red evening sky, one torch alone on its highest tower, no person visible", "wide",
         "low", "golden", None, T, 0),
 "I57": ("A closed iron-bound gate with drifted sand piled against its foot and a spider web across its hinge, no person visible",
         "medium", "eye", "day", None, F, 0),
 "I86": ("A broken wooden catapult beam lying among hundreds of fallen round stones under an almost unmarked wall, no person visible",
         "wide", "eye", "day", None, T, 0),
 "I58": ("%s seen from behind sitting by a camp lamp while an old man in a grey cloak seen from behind warns him with a raised hand"
         % ZUB.capitalize(), "medium", "over", "night", None, M, 1),
 "I59": ("The back of a yellow turban and a dark mail shirt filling the frame, a fortress wall blurred ahead, wind moving the turban's "
         "loose end, a warrior seen from behind", "close", "eye", "dawn", None, N, 0),
 "I60": ("%s seen from behind kneeling on one knee on open ground, his palms raised and his straight sword laid on the earth"
         % ZUB.capitalize(), "medium", "low", "night", None, N, 0),
 "I61": ("%s seen from behind carrying a long rough wooden ladder on his shoulder through dark empty market stalls toward a high "
         "wall" % ZUB.capitalize(), "wide", "over", "night", None, R, 1),
 "I62": ("Dozens of crouching warriors seen from behind in deep shadow at the foot of a wall, all heads turned toward one man in a "
         "yellow turban", "medium", "high", "night", None, R, 1),
 "I63": ("A dizzying view straight up a brick and stone wall to its battlements and a few stars, the top rungs of a ladder barely "
         "reaching them, no person visible", "wide", "low", "night", None, T, 0),
 "I64": ("A leather sandal pressing down on the first rung of a rough wooden ladder, rope lashings creaking tight, no person visible",
         "detail", "eye", "night", None, C, 1),
 "I65": ("A straight bare blade catching moonlight in a fist beside a ladder rail, a dark wool sleeve, no person visible", "detail",
         "low", "night", None, D, 1),
 "I66": ("%s seen from directly below climbing a tall ladder against an enormous night wall, his sword in one hand"
         % ZUB.capitalize(), "wide", "low", "night", None, C, 1),
 "I87": ("The ground far below seen from high on a ladder, tiny warriors in silhouette looking up beside dark market roofs", "wide",
         "high", "night", None, T, 0),
 "I67": ("A Roman sentry in silhouette on a wall walk leaning on his spear beside a brazier, his back turned to the two rail tips of a "
         "wooden ladder that just clear the parapet, nobody else in view", "medium", "eye", "night", None, F, 1),
 "I68": ("%s in silhouette standing on the highest battlement with his straight sword raised to the night sky, the first pale light "
         "behind him" % ZUB.capitalize(), "wide", "low", "dawn", None, C, 1),
 "I93": ("%s seen from behind striding along an empty wall walk with drawn sword, torn mist and the Nile far beneath"
         % ZUB.capitalize(), "medium", "over", "dawn", None, T, 1),
 "I69": ("A sea of warriors in white and brown turbans seen from behind outside a fortress in half light, all their swords and shields thrust "
         "up at once", "wide", "over", "dawn", None, C, 1),
 "I70": ("Many hands and shoulders crowding onto one bending wooden ladder at the foot of a wall, warriors seen from behind",
         "medium", "low", "dawn", None, C, 1),
 "I71": ("%s seen from behind spreading both arms to hold back a rush of men from a ladder that bows in the middle"
         % AMR.capitalize(), "medium", "over", "dawn", None, C, 1),
 "I88": ("Three warriors seen from behind pulling themselves over a stone parapet one after another, ropes and shields on their backs",
         "medium", "eye", "dawn", None, C, 1),
 "I72": ("A handful of warriors seen from behind on a wall top looking down into a vast fortress courtyard crowded with torches",
         "wide", "over", "dawn", None, F, 0),
 "I73": ("Roman soldiers in silhouette frozen in a courtyard, helmets tilted up toward a glowing wall top, torches shaking", "medium",
         "high", "dawn", None, F, 1),
 "I74": ("%s, %s, stumbling back from a window arch with his mouth open in panic, the smirk gone, sweat on his cheeks, %s"
         % (HU, LOOK, "wide frightened eyes, nothing noble or serene in his face"), "close", "eye", "dawn", HU, M, 1),
 "I75": ("Roman soldiers seen from behind fleeing down a colonnade toward the river steps, spears and helmets left on the floor",
         "wide", "low", "dawn", None, C, 1),
 "I76": ("%s seen from behind leading a few warriors down a steep inner stairway toward the inside of a great barred gate"
         % ZUB.capitalize(), "wide", "over", "dawn", None, C, 1),
 "I77": ("A massive wooden bar being heaved off the inside of iron-bound gates by several warriors seen from behind, white light "
         "breaking through the opening crack", "medium", "low", "day", None, C, 1),
 "I78": ("A flood of warriors in silhouette pouring through open fortress gates in a blaze of morning light, long shadows running "
         "ahead of them", "wide", "high", "day", None, C, 1),
 "I79": ("An old ruler in a green silk robe seen from behind stepping down from a barge onto a stone quay with empty open hands, a "
         "cloaked man seen from behind waiting for him", "wide", "eye", "day", None, M, 1),
 "I80": ("Two hands laying a blank rolled parchment with a clay seal on a wooden table, one sleeve sand-coloured wool and the other "
         "green silk, no person visible", "close", "high", "interior", None, D, 1),
 "I90": ("Two plain worn gold coins without any design lying on an open palm, green barley fields blurred behind, no person visible",
         "detail", "high", "golden", None, D, 0),
 "I91": ("A courier on horseback seen from behind leaving a green river valley for the desert at sunrise", "wide", "over", "golden",
         None, R, 1),
 "I81": ("An old rough wooden ladder leaning in the quiet corner of a mudbrick courtyard house, a grapevine shadow across its rungs, "
         "no person visible", "medium", "eye", "golden", None, D, 0),
 "I82": ("The weathered ruin of a round Roman tower of banded brick and stone standing in soft evening light among low old walls, no "
         "person visible, no signs", "wide", "eye", "golden", None, T, 0),
 "I83": ("%s seen from behind walking alone out through an open unguarded fortress gate while a thin ladder still stands against the wall "
         "beside it, sunset over the Nile, nobody else in view" % AMR.capitalize(), "wide", "aerial", "golden", None, T, 1),
}
