# -*- coding: utf-8 -*-
"""أمر جروك لريلز ajaib، بأداة ops/research/qisar/grok.py نفسها. يُدفع بعد حضور كل الصور ومراجعتها.

    python3 ops/research/ajaib/grok.py <مجلد ajaib في مستودع الصور> <مجلد العمل وفيه audio/>
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("qisar_grok", HERE.parent / "qisar" / "grok.py")
g = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(g)

g.HERE, g.SLUG = HERE, "ajaib"
LION = "the lion keeps exactly the same natural anatomy, dark mane and four legs, it is calm and hurts nobody"
g.P = {
 "a01a": "energetic; the huge wave rolls over and crashes around the man as he drives his raised arm forward into the swim stroke and pushes on toward the lights, spray flying, moonlight flashing on the water",
 "a01b": "very slow forward aerial drift; the besieging ships rock on the swell and close slowly around the harbour, hundreds of camp fires flicker, thin smoke rises; the dark foreground stays empty and black",
 "a01c": "slow push-in; the two hands pull the leather belt tight in one firm movement and press the pouches flat, the torch behind flickers, water glints",
 "a01d": "the swimmer kicks and glides forward beneath the dark ship hull with smooth natural strokes, bubbles stream upward, the shafts of moonlight sway",
 "a01e": "the white pigeon beats its wings strongly and flies up and away over the sea toward the city, the hand stays resting on the stone",
 "a01f": "slow follow; the man wades forward away from the camera, the water rises from his waist to his shoulders, ripples spread and the lantern reflections break",
 "a01h": "slow push-in; the men stand still, their cloaks stirring in the wind, one large wave rolls in and spreads over the sand toward their feet; the wave carries nothing and nothing appears on the sand",
 "a01i": "very slow push-in; thin sea foam slides over the wet sand around the belt and pulls back, the gold coins glint, the belt, pouches, coins and wax roll stay in place and unchanged",
 "a02a": "slow push-in; the thin old man shakes his raised pointing finger twice in firm warning, the big man in the red robe takes one small step back, both keep their backs to the camera, lamp flames flicker",
 "a02b": "the coins keep pouring from the tilted chest into the cloth sack, the sack grows heavier in the hands that hold it, lamplight flickers",
 "a02e": "slow push-in; the heavy gate at the end of the alley finishes closing, dust rolls forward, the old man presses his hand on the ground and slowly pushes himself up on one knee",
 "a02f": "slow upward follow; the old man climbs the steps one after another holding the small lamp steady in front of him, his robe swaying, the lamp flame trembling, the moon and the city stay still",
 "a02g": "energetic; the mounted guards ride forward away from the camera along the street with natural horse gait, torches flare, smoke and dust drift",
 "a02h": "very slow push-in toward the old man's back; he lowers his head a little and his robe trembles slightly, the hanging lamps sway gently, the dais in the dark stays empty",
 "a02i": "slow push-in; the two gate leaves swing the last part wide open, warm light spreads over the paving stones, a little dust floats in the light, nobody comes out",
 "a03a": "tense slow push-in; the huge lion steps slowly out of the reeds and takes two steps forward, its mane moving in the wind, the kneeling man leans back slightly in fear; " + LION,
 "a03c": "energetic; the man clings to the long plank as the wave lifts him and drops him, water crashes over the timber, foam and spray everywhere, his grip never loosens",
 "a03d": "very slow push-in; the reeds part slightly in the wind, the two amber eyes in the darkness blink once and move a little closer but the animal stays hidden in shadow, small waves lap the shore",
 "a03e": "the lion walks straight toward the camera with slow heavy natural steps, shoulders rolling, mane moving in the wind, eyes fixed ahead, mouth closed; " + LION,
 "a03f": "very slow push-in; the man holds his open hand still, the lion stops in its place, blinks and its tense shoulders relax, the reeds sway; " + LION,
 "a03g": "very slow push-in; the resting lion lowers its great head the last little way onto its paws, closes its eyes softly and breathes slowly; " + LION,
 "a03h": "slow side follow; the man and the lion walk forward together between the trees, the lion's shoulder leaning gently against the man's side and guiding him; " + LION,
 "a03i": "slow push-in; the lion sits beside the standing man and its tail moves once on the dust, the man's robe stirs in the wind, both look down the road away from the camera; " + LION,
 "a03j": "the lion turns its head slowly toward the camera, opens its mouth slightly in one soft low rumble, then closes it, its mane moving in the evening wind; " + LION,
}
g.RULES = g.RULES.replace("qisar/", "ajaib/").replace(
    "أو كتابة،", "أو كتابة، أو أسد تشوه جسده أو زادت أرجله أو هاجم أحداً، أو جثة أو غريق على الشاطئ،")

if __name__ == "__main__":
    g.main(*sys.argv[1:3])
