# -*- coding: utf-8 -*-
"""أمر جروك لريلز «عجائب صحيحة»، بأداة ops/research/qisar/grok.py نفسها. يُدفع مرة واحدة بعد حضور كل الصور ومراجعتها.

    python3 ops/research/sahiha1/grok.py <مجلد sahiha1 في مستودع الصور> <مجلد العمل وفيه audio/>
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("qisar_grok", HERE.parent / "qisar" / "grok.py")
g = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(g)

g.HERE, g.SLUG = HERE, "sahiha1"
BACK = "every man never turns his head or body, only the back of the turbans stays visible from first to last frame"
HANDS = "no head and no face enters the frame, each hand keeps five fingers"
EMPTY = "nobody and no shape ever appears in the light"
g.P = {
 # سلمة رضي الله عنه
 "s01a": f"epic slow push-in and rise behind the lone man on the peak; his cloak whips in the wind, clouds race across the blazing sky, the tiny horsemen far below back away; {BACK}",
 "s01b": f"slow push-in over the seated men toward the lonely peak; the pointing arm stays up, the men lean back in alarm, dust crosses the ground, the resting horses flick their ears; {BACK}",
 "s01c": f"powerful; the man fills his chest and calls, his shoulders rise, his cloak snaps in the wind, dust sweeps over the valley far below; {BACK}",
 "s01d": f"very fast low tracking shot from behind; the man sprints barefoot at full speed, dust explodes from every step toward the camera, his cloak streams; the horsemen ahead stay far and small; {BACK}",
 "s01e": f"fast tracking shot from behind; the horsemen gallop and drive the camels before them, huge golden dust; every animal keeps four legs and runs healthy; {BACK}",
 "s01f": f"the man leans in and pushes the big boulder with both hands until it tips over the edge and drops out of the frame, dust and pebbles pour down the empty cliff; the horsemen far away ride off, nobody is hit; {BACK}",
 "s01g": "the freed camels turn calmly and spread out, one shakes its neck, golden dust settles, the far horsemen shrink into the haze; every camel keeps four legs",
 "s01h": "fast low forward glide along the trail of abandoned spears and cloaks, wind lifts the edges of the cloaks and drags dust across the ground, nobody appears",
 "s01i": f"tense slow crane up behind the four men as they climb step by step toward the still figure on the summit, stones slide under their feet; {BACK}",
 "s01j": f"heroic slow orbit behind the man on the summit; his raised arm sweeps down and points firmly at the valley, cloak and clouds stream in the wind, the four small men below take one step back; {BACK}",
 "s01k": f"the four men hurry down the slope away from the camera, robes flying, stones and dust sliding with them; {BACK}",
 "s01l": "the riderless she-camel walks forward calmly along the golden road toward the palms, the herd follows in line, dust glows in the sunset; no person and no rider ever appears; every camel keeps four legs",
 # جرة الذهب
 "s02a": f"the blue sleeves push the heavy jar forward, the red-sleeved hands push it back firmly with open palms, gold pieces spill and fall glittering to the ground; {HANDS}",
 "s02b": f"the man lifts the hoe and drives it into the ground once, then again, dust bursts up in the golden light; {BACK}",
 "s02c": "slow push-in; loose earth crumbles away around the jar, more gold pieces slide out and roll, golden light grows brighter over the soil; nobody appears",
 "s02d": f"slow orbit behind the kneeling man; he stays frozen, his hands sink slowly to his knees, the golden glow flickers over his robe, wind moves the dust; {BACK}",
 "s02e": f"slow follow from behind; the man walks steadily up the path with the heavy jar on his shoulder, gold glints, the doorway light grows; {BACK}",
 "s02f": f"the man shakes his raised open palm in firm refusal, his robe sways, golden light trembles over the cracked wall; {BACK}",
 "s02g": f"slow push-in between the two standing men toward the glowing jar, dust floats in the beam of light, the seated elder raises one hand slightly to ask for silence; {BACK}",
 "s02h": f"the hands open outward in surprise at the same moment, golden light pulses up from the jar and dust sparkles; {HANDS}",
 "s02i": "warm slow glide forward over the mats of food, all the small flames flicker, light smoke drifts, nobody appears",
 "s02j": f"slow follow from behind as the two men walk together toward the light, arms around each other's shoulders; {BACK}",
 # حذيفة رضي الله عنه
 "s03a": "extreme suspense, slow push-in along the arrow toward the distant fire; the drawn bow trembles very slightly, the far flames flicker, the seated man stays still; the arrow is never released; the archer's face never enters the frame",
 "s03b": f"slow; the bow is lowered to the ground and the fingers relax and let the arrow lie down, firelight trembles, dust blows past; {HANDS}",
 "s03c": f"slow push-in from behind; the man straightens his shoulders and takes one step forward toward the distant fires, his cloak moves in the wind; {BACK}",
 "s03d": "violent storm; sand and mist rush sideways, the tent bends hard and its ropes strain, clouds race across the moon; nobody appears",
 "s03e": f"slow follow from behind; the man walks calmly forward, the warm glow on the ground travels with his steps while freezing wind drives sand and snow across everything else; {BACK}",
 "s03f": "chaotic wind; the copper pots roll and tumble, a river of sparks streams sideways, the torn tent flaps and flies away; the camels stay lying safe; nobody appears",
 "s03g": f"slow push-in behind the seated commander; flames leap and bend in the wind on both sides of him, sparks fly past, he rubs his cloak closer; {BACK}",
 "s03h": f"the hand slowly draws the string back, the bow bends and creaks, firelight slides along the arrow; the arrow is never released; {HANDS}",
 "s03i": f"the man slowly lowers the bow to his side and eases the string, his shoulders drop as he breathes out, the arrow never flies; {BACK}",
 "s03j": f"the man shivers and pulls the cloak tight around his shoulders, white breath drifts, frost glitters on the ground; {BACK}",
 "s03k": "tender slow push-in; the striped cloak rises and falls gently with calm sleeping breath, golden morning light spreads over it and the frost melts; nobody uncovers, no head and no face appears",
 # ضيف الظلام
 "s04a": f"the fingers come down and pinch the flame, it shrinks and shivers and the room falls into darkness with one thread of smoke; {HANDS}",
 "s04b": "the glowing wick dies, a curl of white smoke rises and twists through the blue moonlight, slow push-in, nobody appears",
 "s04c": f"slow push-in from behind; the exhausted man sways and takes one heavy step toward the light, his cloak stirs; {EMPTY}; {BACK}",
 "s04e": f"slow push-in; the standing man lifts his arm even higher, a few seated men shift, dust floats in the golden light; {EMPTY}; {BACK}",
 "s04f": "slow push-in on the small plate of food, the lamp flame trembles and shadows sway on the empty shelves, nobody appears",
 "s04h": f"the guest lifts the bread to his mouth and eats, the host raises his empty hand to his mouth and lowers it again pretending to eat, moonlight dust drifts; {BACK}",
 "s04j": f"slow follow from behind; the man walks forward along the lane toward the low mosque, sunrise light grows, long shadows move; {BACK}",
 "s04k": "majestic; the stars wheel slowly over the sleeping village, the light of the single small house grows warmer and wider, slow descent toward it, nobody appears",
 # ثمامة رضي الله عنه
 "s05a": f"the hands open and turn as the last loop of rope slides off the wrists and falls, dust jumps where it lands, sunlight flares through the gate; {HANDS}",
 "s05b": f"fast tracking shot from behind; the chief and his riders gallop away across the plain, green cloak flying, golden dust; every horse keeps four legs and a natural gait; {BACK}",
 "s05c": f"slow push-in; the tied man stands straight and proud, his shoulders rise with one deep breath, his robe stirs, sunlight shifts across the pillar; {BACK}",
 "s05d": f"slow push-in from behind; the white-gold light grows stronger, dust floats, the edge of the robe stirs; {EMPTY}; {BACK}",
 "s05e": f"slow heroic orbit behind the tied man; the rope tightens as he squares his shoulders, dust sparkles in the sun; {BACK}",
 "s05g": f"decisive; the hand pulls the knot and the rope springs loose and drops from the pillar, the sun flares; {HANDS}",
 "s05h": f"slow follow from behind; the free man walks out through the gate toward the palms with long steps, his green cloak moves; {BACK}",
 "s05i": f"clear water keeps pouring hard over the forearms and hands as they rub together, bright drops explode in the sunlight; {HANDS}",
 "s05j": f"steady follow from behind; the man in white walks fast and straight toward the low mosque, cloak flowing, palms sway; {BACK}",
 "s05k": f"slow push-in from behind; the raised index finger stays high, the white light swells, the men on both sides stir in amazement; {EMPTY}; {BACK}",
 # قدح اللبن
 "s06a": f"close; the hands pull the cloth tight around the stone and tie the knot, the wool tightens with a sharp breath; {HANDS}",
 "s06b": "slow push-in to the single bowl; one ripple crosses the milk, dust drifts down the beam of light, nobody appears",
 "s06c": f"slow glide forward toward the crowded shade; a few men shift their cloaks closer in the wind, palms sway; {BACK}",
 "s06d": f"slow push-in from behind; the man sways slightly with weakness and takes one slow step along the lane; {BACK}",
 "s06e": f"slow push-in down the middle of the room toward the lonely bowl, the seated men lean toward it slightly, dust drifts in the beam; {BACK}",
 "s06f": f"suspense; the hands carry the full bowl forward very carefully, the milk trembles at the rim without spilling, the blurred crowd passes beneath; {HANDS}",
 "s06g": f"the bowl passes from one man's hand to the other's and is lifted gently, the milk sways; {HANDS}",
 "s06h": f"the bowl travels from hand to hand down the row, its white glow moving away from the camera; {BACK}",
 "s06i": f"astonishing slow push-in straight down; the milk in the bowl swells gently and rises to the rim, its glow spreads over the open palms around it; {HANDS}",
 "s06j": f"slow descent from above; the seated man slowly reaches one hand toward the bowl, the golden light warms the mat; {EMPTY}; {BACK}",
 "s06k": f"the man tilts the bowl higher and drinks deeply, his shoulders relax, warm light moves over his robe; {BACK}",
}
g.RULES = g.RULES.replace("qisar/", "sahiha1/").replace(
    "أو كتابة،", "أو كتابة، أو شخص أو ظل أو هيئة في ضوء s04c وs04e وs05d وs05k وs06j أو راكب على ناقة s01l (⛔ مانع قاطع)، أو سهم ينطلق في s03، "
    "أو حجر أو سهم يصيب أحداً، أو حيوان بقوائم زائدة أو يسقط أو يتألم، أو حركة ضعيفة تكاد الصورة معها تثبت،")

if __name__ == "__main__":
    g.main(*sys.argv[1:3])
