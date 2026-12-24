# -*- coding: utf-8 -*-
"""أمر جروك للدفعة الثالثة، بأداة ops/research/qisar/grok.py نفسها. يُدفع بعد حضور كل الصور ومراجعتها.

    python3 ops/research/ajaib3/grok.py <مجلد ajaib3 في مستودع الصور> <مجلد العمل وفيه audio/>
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("qisar_grok", HERE.parent / "qisar" / "grok.py")
g = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(g)

g.HERE, g.SLUG = HERE, "ajaib3"
BACK = "every man never turns his head or body, only the back of the turbans stays visible from first to last frame"
GIANT = "the chained figure stays a dark shapeless mass seen from behind, never turns and never stands up, no face"
BEAST = "the beast keeps its four legs under the long hair, no face, no eyes and no mouth ever appear, it attacks nobody"
WHALE = "the whale lies completely still, its skin stays whole and clean"
TOWER = "the towers keep their exact shape"
g.P = {
 "c01a": f"powerful pull-back from the row of seated men that keeps revealing how enormous the bone hollow around them is, sunbeams sweep through it, sea waves break beyond, robes stir in the wind; {BACK}",
 "c01b": f"slow rising aerial glide; the long column keeps walking slowly along the shore, waves wash up beside it, heat shimmers; {BACK}",
 "c01c": "very slow push-in to the single date in the palm; the fingers slowly close a little around it, wind stirs the sleeve, the date stays one single date",
 "c01d": "slow forward glide over the wet sand; a big wave bursts against the huge dark shape, mist tears open and more of its size is revealed, the tiny figures stay still",
 "c01e": f"majestic slow sideways glide along the whole length of the giant whale behind the standing men, waves burst against its tail, spray flies, sun rays flare; {WHALE}; {BACK}",
 "c01f": "slow sideways glide past the cooking fires; flames dance, steam rises from the pots, sparks drift up past the huge dark ribs, stars shine",
 "c01g": "epic low push-in; the tall camel walks steadily all the way under the gigantic rib arch and out on the other side with a natural four-legged gait, the sun flares behind the bone, the rib stays fixed in the sand",
 "c01h": "slow forward aerial glide; the small caravan keeps walking toward the oasis, palms sway, morning light spreads",
 "c01i": "energetic; the great wave rises, curls and breaks straight at the camera until white foam fills the frame, the huge whale shadow glides across inside the green water",
 "c02a": f"menacing slow push-in; the massive back heaves with one heavy breath, the chains snap taut and tremble, small stones jump on the floor, the shaft of light flickers; {GIANT}",
 "c02b": "violent sea; the small ship climbs the face of the giant wave, tips over its crest and plunges down, lightning flashes behind the clouds, foam flies at the camera, the single triangular sail strains",
 "c02c": f"slow follow from behind; the men keep walking up the black sand with their torches, flames stream in the wind, red clouds race, the ship rocks on the dark water; {BACK}",
 "c02d": f"very slow push-in; the shaggy beast takes two heavy steps out of the mist toward the camera, its long hair swings and drags, red light glows behind; {BEAST}",
 "c02e": f"tense; the four men stumble backward toward the camera with their torches, flames whip, the beast stays on all four legs and its long hair ripples as if it is speaking; {BEAST}; {BACK}",
 "c02f": "slow climbing push-in along the stony path toward the dark doorway, the red glow inside pulses, clouds race past the moon, nobody appears",
 "c02g": f"slow sideways glide from behind the huge chained figure toward the tiny men with torches; flames flicker, the giant shadow on the wall trembles, the chains pull tight; {GIANT}; {BACK}",
 "c02h": "smooth aerial glide low over the blue water toward the hills, sunlight glitters on small waves, the birds fly ahead",
 "c02i": "slow low glide over the cracked mud toward the last strip of water, which slowly shrinks and dries, wind drags dry reeds, the old boat stays still",
 "c02j": "slow push-in; the wall of white light grows brighter and ripples like a curtain, rays sweep over the rocks, the palms behind sway, no figure ever appears in the light",
 "c03a": "breathtaking slow aerial descent toward the sunlit oasis; the ring of black cloud slowly rotates around it, curtains of heavy rain fall all around, lightning flickers inside the storm wall, the town in the centre stays dry and golden",
 "c03b": "slow glide; heat shimmers over the cracked earth, the loose rope sways above the dry well, the three goats stand and flick their ears",
 "c03c": f"slow push-in; the standing man takes two steps forward between the seated rows toward the bright light and stops, his robe settles, light rays drift; the seated men stay still; {BACK}",
 "c03d": "slow rotation looking straight up; the palm fronds sway against the empty blue sky, the sun flares, no cloud ever appears",
 "c03e": "time-lapse; the small round cloud climbs from behind the hill and grows steadily into the blue sky, its edge shining, palms sway below",
 "c03f": "explosive time-lapse; the cloud bursts outward and covers the whole sky, light turns dark, then heavy rain crashes down and big drops splash up from the dry ground close to the camera",
 "c03g": "low forward glide along the flooded lane; rain pours, brown water rushes toward the camera, palms bend in the wind, lightning flashes light the houses",
 "c03h": f"slow push-in; the soaked man stands in the doorway, water runs from his robe, rain hammers down in front of him and streams off the palm roof; {BACK}",
 "c03i": "slow tilt up; the blade of golden light widens and tears the black clouds apart to both sides, the rain thins, blue sky opens in the middle",
 "c03j": f"follow from behind; the men walk forward along the wet lane into the sunlight, puddles ripple under their steps, the dark wall of rain stands far away; {BACK}",
 "c03k": "slow push-in; raindrops roll down the open palms and fall, the sun behind grows brighter and flares between the fingers",
 "c04a": "explosive; the clay pot finishes shattering against the giant tower, shards and dark oily drops fly toward the camera, the liquid splashes wide and runs down the wet hides, the great wheels creak forward, nothing burns",
 "c04b": f"epic slow aerial push-in; the three towers roll heavily forward on their wheels toward the walls, the ground trembles, tiny people push far below; {TOWER}",
 "c04c": "slow crane-up along the front of the tower; burning arrows strike the wet hides, hiss and die out one after another, thick smoke rolls up, the hides never catch fire",
 "c04d": f"slow push-in; the enormous shadow slides forward over the defenders and swallows them in darkness, their cloaks stir, they stand frozen; {BACK}",
 "c04e": f"slow push-in; the craftsman pours powder into a clay pot and a small green and orange flame leaps up in front of him, light dances over the copper vessels; {BACK}",
 "c04f": "energetic; the catapult arm whips up and hurls the clay pot far away over the wall, the frame bucks, ropes lash, the arm swings back and settles",
 "c04g": "extreme close glide; the dark liquid creeps through the grain of the wood and sinks in, heavy drops swell and fall between the planks, the wet surface gleams",
 "c04h": "tracking shot; the blazing pot races across the night sky ahead of the camera with a long tail of sparks and drops toward the huge dark tower",
 "c04i": f"spectacular; fire roars up from the wheels to the top of all three towers one after another, burning hides peel away, huge waves of sparks fly past the camera, the light on the ground turns bright orange; {TOWER}",
 "c04j": "slow push-in; the open palm firmly pushes the wooden chest away until it slides back, the coins glint, the lamplight flickers",
 "c04k": f"slow static wide shot; the man walks steadily away along the sea wall toward the sun and gets smaller, his robe swaying, waves break below; {BACK}",
}
g.RULES = g.RULES.replace("qisar/", "ajaib3/").replace(
    "أو كتابة،", "أو كتابة، أو رجل يلتفت فيظهر خده أو لحيته من الجانب، أو المقيّد في c02 يظهر له وجه أو عين أو ملامح، أو الدابة يظهر لها وجه أو تصير كهيئة إنسان، "
    "أو هيئة شخص في ضوء c02j أو صدر المسجد c03c، أو جرح في الحوت، أو إنسان في النار أو قربها، أو سفينة أو برج فيه ما يشبه الصليب، أو حركة ضعيفة تكاد الصورة معها تثبت،")

if __name__ == "__main__":
    g.main(*sys.argv[1:3])
