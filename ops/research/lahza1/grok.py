# -*- coding: utf-8 -*-
"""أمر جروك لريلز «لحظات لا تُصدَّق»، بأداة ops/research/qisar/grok.py نفسها. يُدفع مرة واحدة بعد حضور كل الصور ومراجعتها.

    python3 ops/research/lahza1/grok.py <مجلد lahza1 في مستودع الصور> <مجلد العمل وفيه audio/>
"""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("qisar_grok", HERE.parent / "qisar" / "grok.py")
g = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(g)

g.HERE, g.SLUG = HERE, "lahza1"
BACK = "every man never turns his head or body, only the back of the turbans stays visible from first to last frame"
HANDS = "no head and no face enters the frame, each hand keeps five fingers"
EMPTY = "nobody, no shape and no shadow ever appears in the light"
NONE = "nobody appears"
ANIMAL = "the animal keeps four healthy legs and a natural shape"
g.P = {
 # أصحاب الغار
 "u01a": f"violent; the gigantic boulder slams down across the cave mouth, dust, stones and rain burst outward, the last sliver of daylight closes, the three men stay deep inside and are not hit; {BACK}",
 "u01b": f"the three men push hard against the boulder, shoulders straining, feet sliding, dust falls from the roof, the boulder does not move at all; {BACK}",
 "u01c": f"slow push-in; the man lifts his open palms a little higher, dust floats through the single ray of light, shoulders rise with breath; {BACK}",
 "u01d": f"very slow push-in; the milk trembles faintly in the bowl, the small lamp flame flickers, the hands stay patient and still; {HANDS}",
 "u01e": f"slow push-in from behind; dawn light spreads over the mountains, his robe stirs in the cold wind, his shoulders sink with tiredness but the bowl stays level; {BACK}",
 "u01f": f"the giant boulder grinds sideways a finger-width and stops, the thin blade of daylight brightens across the cave floor, dust pours down through it; the slit stays far too narrow for a man; {NONE}",
 "u01g": f"the man walks away fast into the blue night without looking back, robe flying, the gold coins glint on the path; {BACK}",
 "u01h": "the forearm strains and pushes through the narrow gap, the fingers grasp at the sunlight, then sink back a little, dust falls; the gap never widens; no head, no body and no face enters the frame, the hand keeps five fingers",
 "u01i": f"slow push-in to the forgotten coins; the small figure walks farther away along the road, dry grass bends in the wind; {BACK}",
 "u01j": f"majestic slow crane up behind the two men; his arm sweeps slowly across the whole valley, herds move calmly, golden dust drifts; every animal keeps four legs; {BACK}",
 "u01k": f"triumphant follow from behind; the three men walk out into the blinding sunlight with long steps and open their arms, clouds part; {BACK}",
 # عاصم بن ثابت رضي الله عنه
 "u02a": f"the climbing men stop at once and throw up their arms, one steps back, the living dark cloud swells and rises over the crest ahead; nobody is stung; {BACK}",
 "u02b": f"epic slow push-in; the enormous swarm swirls and pulses like a living dome over the bare rock, thousands of wings sparkle; {NONE}",
 "u02c": f"slow crane up; the ring of archers on the plain tightens by a few steps, the ten men on the hill stay back to back, dust and long shadows move; no arrow is released; {BACK}",
 "u02d": f"slow push-in; the man raises his open palm a little higher while the hidden hand behind his back closes around the bowstring, cloak stirring; {BACK}, each hand keeps five fingers",
 "u02e": f"heroic slow orbit behind the man on the rock; he lifts both palms higher, the cloak snaps in the wind, clouds race; {BACK}",
 "u02f": f"slow push-in; the dark blue cloak lifts and falls in the wind, the ray of sun widens over the rock, clouds move; {NONE}",
 "u02g": f"the bowstring pulls tight around the two wrists, the hands clench into fists and strain, dust falls; no injury; {HANDS}",
 "u02h": f"fast tracking shot from behind; the three riders gallop along the moonlit road, cloaks streaming, dust flying; every horse keeps four legs; {BACK}",
 "u02i": f"the immense cloud of wasps pours over the ridge and streams down through the golden light toward the hilltop like living smoke; {NONE}",
 "u02j": f"the four men run away down the slope, stones sliding under their feet, the humming cloud hovers above the hilltop and does not follow; nobody is stung or falls; {BACK}",
 "u02k": f"very slow rise toward the starry sky; the last few wasps drift like sparks through the soft warm light on the stones; {NONE}",
 # الجمل الباكي
 "u03a": "intimate; the camel blinks slowly, the clear tear swells and rolls down the soft fur, the reflected light trembles in the eye; the animal stays calm and unhurt; nobody appears",
 "u03b": f"slow push-in; the lonely camel lowers its head further and breathes out heavily, dust drifts across its long shadow; {ANIMAL}; {NONE}",
 "u03d": f"the camel lifts its head and stretches its neck toward the warm light, its ears turn forward, its mouth opens in one long soft moan, dust sparkles; {ANIMAL}; {EMPTY}",
 "u03e": f"tender slow push-in; the camel closes its eyes, its breathing slows and its head sinks peacefully in the golden light, palm shadows sway; {ANIMAL}; {EMPTY}",
 "u03f": f"the man hurries forward between the palms with one hand raised, dust jumps under his sandals, the camel ahead turns one ear; {BACK}; {ANIMAL}",
 "u03g": f"very slow push-in; the man lowers his head deeper, his shoulders sink, the camel stands quietly before him and breathes; {BACK}; {ANIMAL}",
 "u03i": f"the free camel walks lightly along the orchard path toward the trough and lowers its head to eat the green fodder, sunlight flares behind it; {ANIMAL}; {NONE}",
 "u03j": f"slow crane up behind the man toward the immense stars; he raises both palms higher, his robe moves in the night wind; {BACK}",
 # أسيد بن حضير رضي الله عنه
 "u04a": f"explosive; the dark horse rears and tosses its mane, stamps back down and pulls at the long rope, straw and dust fly through the moonlight; {ANIMAL}, it never falls; {NONE}",
 "u04b": f"total stillness; the horse stands frozen with ears straight up, only its breath steams and its mane stirs, the soft light on its face grows; {ANIMAL}; {NONE}",
 "u04c": f"slow push-in from behind; the seated man sways very gently as he recites, the lamp flame flickers, stars glimmer; {BACK}",
 "u04e": f"low close shot; the front hooves stamp and turn, the rope snaps tight, sand sprays through the cold light; {ANIMAL}; {NONE}",
 "u04f": f"the man rushes up and catches the rope of the restless horse, his robe flies, the lamp flame bends; the horse is not hurt; {BACK}; {ANIMAL}",
 "u04g": f"awe; slow rise behind the still man as the golden light on his shoulders and the courtyard slowly brightens and ripples; the light source is never shown; {EMPTY}; {BACK}",
 "u04h": f"the many round pools of golden light drift slowly across the sand and climb the walls, growing brighter then sliding upward and away, the horse stays calm; {EMPTY}; {ANIMAL}",
 "u04i": f"slow rise; the faint golden glow climbs higher among the stars and fades, palms sway below; {EMPTY}",
 "u04k": f"very slow push-in from behind; the stars twinkle in the window, the lamp flame trembles, gentle golden light warms his shoulders; {EMPTY}; {BACK}",
 # الوشاح الأحمر
 "u05a": f"tense slow push-in; the men lean in and jab their pointing arms forward and down, dust rises over their shoulders, the wall of backs never opens and the spot they point at is never seen; {BACK}",
 "u05b": f"the red sash falls twisting straight toward the camera and grows larger, the big bird beats its wings and wheels away above, sun flare; {NONE}",
 "u05d": f"the wind lifts the end of the red sash and drags it a little over the sand, the tent rope trembles; {NONE}",
 "u05e": f"frantic; the men pull rugs aside and turn over bags and baskets, one rug flies through the air, dust fills the light; {BACK}",
 "u05g": f"the big bird swoops low over the turbans with wings spread and climbs again, the men throw up their arms and duck, dust swirls; the bird touches nobody; {BACK}",
 "u05h": f"the bird flies with strong slow wing beats, the red sash streams and flutters from its talons, the desert slides far below; the bird keeps two wings; {NONE}",
 "u05i": "the red sash drops the last hand's width and lands on the sand with a puff of dust, the sandalled feet around it step back in shock; only feet and robe hems visible, no face enters",
 "u05k": f"majestic; the bird circles higher in the golden sky, light rays move through the clouds, the oasis palms sway below; {NONE}",
 "u05l": f"slow heroic push-in from behind; the crowd walks away into the haze, the shaft of sunlight widens over the lone man, his robe moves in the wind; {BACK}",
 # أبو مسلم الخولاني رحمه الله
 "u06a": f"epic slow push-in; the towering flames roar and whirl on every side, sparks stream upward, the man in white stands calm and still in the untouched space at the heart of the fire and only the edge of his clean robe stirs, no flame ever touches him, he is completely unharmed; {BACK}",
 "u06b": f"slow menacing push-in; torch flames whip, smoke slides across the floor, the huge man on the platform lifts one hand slowly; {BACK}",
 "u06c": f"slow push-in; the man in white stands straight and still, the torches flicker, the seated ruler in the shadow leans forward heavily; the ruler's head stays in total black shadow; {BACK}",
 "u06d": "very slow push-in; the shoulders rise with one deep steady breath, the tied hand closes into a firm fist, torchlight trembles on the cloth; no head turns and no face enters, the hand keeps five fingers",
 "u06e": f"the men throw bundles of wood and step back shielding themselves with their sleeves, the gigantic fire roars higher, sparks fill the sky; nobody is in the fire; {BACK}",
 "u06f": f"the adviser leans closer and jabs his hand toward the glow outside, the huge man in the cloak stiffens, torches flicker; {BACK}",
 "u06g": f"steady follow from behind; the lone rider moves across the golden desert toward the far oasis, long shadow gliding on the sand; the camel keeps four legs; {BACK}",
 "u06h": f"the very tall man walks with long steps toward the stranger beside the pillar, his cloak swinging, dust floats in the sun rays; {BACK}",
 "u06i": f"slow push-in; the traveller lowers his head a little more, his hand grips his robe, the patched sleeve before him moves closer; {BACK}, each hand keeps five fingers",
 "u06j": f"deeply moving slow orbit; the tall man pulls the man in white tighter into the embrace, his shoulders shake once, golden dust floats; no face is ever visible; {BACK}",
 "u06k": f"slow push-in to the small green plant; its leaves stir in the soft wind, light ash lifts and drifts away, sunlight grows; {NONE}",
 # من يمنعك مني
 "u07a": "extreme suspense; the hand slowly draws the steel blade out of the hanging scabbard, sun flashes along the edge, the acacia branch trembles; no head and no face enters the frame, the hand keeps five fingers",
 "u07b": "the arm raises the sword a little higher and holds it, the blade glints, branches sway, sun flares; the sword never swings down; no head and no face enters the frame, the hand keeps five fingers",
 "u07d": f"the hanging sword swings gently on its strap, dappled sunlight slides over the scabbard, leaves tremble; {NONE}",
 "u07e": f"slow rise over the wide valley; heat haze shimmers, branches sway, the distant resting men barely move in their sleep; {BACK}",
 "u07f": f"tense slow follow from behind; the crouching man creeps forward step by step between the thorn bushes toward the big tree, dust under his feet; nobody is under the tree; {BACK}",
 "u07g": f"majestic stillness; the golden sunlight streaming through the leaves grows stronger, a few leaves float slowly down; {EMPTY}",
 "u07h": "slow motion; the hand springs open and trembles, the sword falls out of it through the sunlit dust and strikes the sand; nobody is hit, no head and no face enters the frame, the hand keeps five fingers",
 "u07i": f"very slow push-in to the sword lying still on the sand, dust settles, leaf shadows move, golden light glides along the blade; {EMPTY}",
 "u07j": f"the kneeling man's open palms sink and tremble, his shoulders bend, the warm light ahead glows; {EMPTY}; {BACK}",
 "u07k": f"steady follow from behind; the man walks away free with light steps along the sunny valley, his striped robe swinging; {BACK}",
 "u07l": f"slow push-in from behind; the man stretches his arm back toward the far valley, the listening men lean toward one another in amazement, campfire light flickers; {BACK}",
}
g.RULES = g.RULES.replace("qisar/", "lahza1/").replace(
    "أو كتابة،", "أو كتابة، أو شخص أو ظل أو هيئة في ضوء u03d وu03e وu04g وu04h وu04i وu04k وu07g وu07i وu07j أو تحت شجرة u07f (⛔ مانع قاطع)، "
    "أو شخص ظاهر في وسط دائرة u05a، أو رجل تمسه النار أو تلسعه الزنابير، أو سهم ينطلق في u02، أو سيف يهوي على أحد في u07، "
    "أو حيوان بقوائم زائدة أو يسقط أو يتألم، أو حركة ضعيفة تكاد الصورة معها تثبت،")

# صور طُلب من كوديكس إعادتها: تُحرَّك آخراً، ولا يبدأ جروك بأي منها قبل وصول بديلها (المالك طلب الأمر 2026-12-26 قبل وصولها)
REDO = ["u01b", "u01f", "u01h", "u03a", "u05a", "u06a", "u06c", "u06i", "u07d", "u07k"]


def late(media):
    p = Path(media) / "grok_job.json"
    job = json.loads(p.read_text(encoding="utf-8"))
    job["items"].sort(key=lambda i: Path(i["clip"]).stem in REDO)
    job["rules"] = job["rules"].replace("كل الصور جاهزة ومقبولة في raw/.", (
        "الصور الستون الأولى في القائمة جاهزة ومقبولة في raw/، فابدأ بها. والعشر الأخيرة (" + "، ".join(REDO) + ") يعيد كوديكس صنعها الآن وستصل إلى raw/ على main: "
        "اسحب main بعد كل دفعة، وحرّك كل واحدة منها حين يظهر ملفها. إن فرغت من الستين ولم تصل، فانتظر وأعد السحب كل دقيقتين حتى نصف ساعة. "
        "⛔ لا تصنع صورة غائبة بنفسك، ولا تستخرجها من تاريخ المستودع. وإن بقي منها شيء فاترك status على pending واكتبه في التقرير."))
    p.write_text(json.dumps(job, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    g.main(*sys.argv[1:3])
    late(sys.argv[1])
