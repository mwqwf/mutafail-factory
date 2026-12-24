# -*- coding: utf-8 -*-
"""أمر جروك للدفعة الثانية، بأداة ops/research/qisar/grok.py نفسها. يُدفع بعد حضور كل الصور ومراجعتها.

    python3 ops/research/ajaib2/grok.py <مجلد ajaib2 في مستودع الصور> <مجلد العمل وفيه audio/>
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("qisar_grok", HERE.parent / "qisar" / "grok.py")
g = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(g)

g.HERE, g.SLUG = HERE, "ajaib2"
WOLF = "the wolf keeps exactly the same natural anatomy, four legs and grey coat, it is calm and hurts nobody"
BACK = "the man never turns his head or body, only the back of his turban stays visible from first to last frame"
g.P = {
 "b01a": f"tense slow push-in; the sitting wolf looks straight at the man and moves its jaw slightly two or three times as if speaking, breath steaming in the cold air, ears turning; {BACK}; " + WOLF,
 "b01b": f"energetic; the man rushes forward with long strides, robe streaming, stones and grit flying from his heels, the wolf brakes, backs away and lets go of the chase, the white sheep trots free toward the man's side, the wolf never touches the sheep; {BACK}; " + WOLF,
 "b01c": "very slow push-in to the wolf's eyes; it stays seated, blinks once and moves its jaw slightly as if speaking, fur stirring in the wind; " + WOLF,
 "b01d": f"the staff rolls a little on the ground, the man takes one startled step backward with both open hands raised, the wolf stays seated, tilts its head and moves its jaw slightly; {BACK}; " + WOLF,
 "b01e": "very slow push-in; the seated wolf lifts its head a little and its ears turn, its breath glows in the moonlight, the big moon stays still behind it; " + WOLF,
 "b01f": "slow forward aerial glide over the ridge; sun rays grow and spread across the thousands of palms, thin smoke rises from the low houses, morning mist drifts",
 "b01g": f"follow from behind; the flock trots quickly away along the path, the man walks fast behind it with his staff; {BACK}",
 "b01i": "slow push-in; the wolf looks back at the camera for a moment, then turns its head forward and walks away along the ridge with a natural gait; " + WOLF,
 "b02a": f"energetic; the man strides straight ahead into the blazing breach and his silhouette passes inside it and disappears, sparks fly out around him, small stones fall from the edge; {BACK}",
 "b02b": "slow low push-in over the plain toward the small dark hole at the foot of the wall, torches flicker on the ramparts, camp smoke drifts, clouds move",
 "b02c": "slow push-in into the dark hole; smoke curls out of it, the red glow inside pulses, a few small stones roll down",
 "b02d": "powerful push-in toward the gate; the two huge leaves swing the rest of the way open, golden light bursts out and rolls over the ground toward the camera, the tent cloth on both sides flaps in the gust, nobody comes out",
 "b02f": f"slow push-in; the man stands still at the tent entrance, the tent cloth moves in the night wind, the lamplight flickers on his cloak; {BACK}",
 "b02g": "the hand with the reed pen stops just above the blank sheet, hesitates, then slowly draws back and lays the pen down, the sheet stays completely blank, the lamp flame trembles",
 "b02h": "slow push-in; the open palm pushes back in a clear gesture of refusal and then withdraws out of the frame, a few coins slide down the heap and glint, the distant torches flicker",
 "b02i": f"slow static wide shot; the man walks steadily away from the camera and gets smaller until the blue mist swallows him; {BACK}",
 "b03a": "powerful low angle; the huge galley tips over the crest and slides down the grassy slope straight toward the camera, growing to fill the frame, its triangular sail swollen with wind, ropes taut, dust and grass flying from under the hull, the small men on both sides pull it with ropes, the hull stays on dry land",
 "b03b": "slow push-in; the hand writes a few quick strokes with the quill, the candle flame trembles, beyond the window the ships rock on the dark water, the strokes never form readable letters",
 "b03c": f"slow rising push-in past the rider toward the immense walls; his robe and the horse's mane move in the wind, sunlight spreads over the walls; {BACK}",
 "b03d": "slow glide along the giant chain; waves break over its links, the floating logs heave up and down, the galleys wait far beyond it",
 "b03e": "slow sideways glide; the long lines of men lean and pull the ropes in rhythm, the galleys slide steadily one behind another along the crest of the grassy hill, sails full, hundreds of torches flicker",
 "b03f": "low forward glide along the shining greased logs, the two hands push the nearest log into place and it rolls against the others, grease glistens, the small men in the distance keep walking away",
 "b03g": "side tracking shot; the galley slides across the grass while the whole row of oars sweeps together through the empty air above the ground, strong even rowing strokes, dust below, the oars never touch water",
 "b03h": "slow rise over the top of the wall revealing the whole harbour crowded with galleys, morning mist drifts between the triangular sails, the ships glide gently forward",
 "b03i": "slow push-in toward the open gate, the sunlight pouring through it grows brighter and spreads over the stones, the white birds fly up and away, the ships beyond rock gently, nobody appears",
}
g.RULES = g.RULES.replace("qisar/", "ajaib2/").replace(
    "أو كتابة،", "أو كتابة، أو رجل يلتفت فيظهر خده أو لحيته من الجانب، أو ذئب تشوه جسده أو زادت أرجله أو هاجم أحداً، أو سفينة ظهر على صاريها ما يشبه الصليب،")

if __name__ == "__main__":
    g.main(*sys.argv[1:3])
