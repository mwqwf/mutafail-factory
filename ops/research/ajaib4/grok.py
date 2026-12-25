# -*- coding: utf-8 -*-
"""أمر جروك للدفعة الرابعة، بأداة ops/research/qisar/grok.py نفسها. يُدفع بعد حضور كل الصور ومراجعتها.

    python3 ops/research/ajaib4/grok.py <مجلد ajaib4 في مستودع الصور> <مجلد العمل وفيه audio/>
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("qisar_grok", HERE.parent / "qisar" / "grok.py")
g = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(g)

g.HERE, g.SLUG = HERE, "ajaib4"
BACK = "every man never turns his head or body, only the back of the turbans stays visible from first to last frame"
HORSE = "the horse moves with a natural four-legged gait and stays healthy and unhurt"
MOUNT = "the great mountain keeps its exact shape"
g.P = {
 "d01a": f"breathtaking slow tilt and rise from the small horseman up the colossal mountain; storm clouds tear open and the shaft of sunlight sweeps across the summit, a ring of dust rolls down the slope, cloaks stir; {MOUNT}; {BACK}",
 "d01b": f"tense slow push-in; the raised hand stays high, the warriors around him come to a complete stop, dust drifts past, the black horse flicks its ears; {BACK}",
 "d01c": "slow aerial descent toward the small mosque; the beam of sunlight strengthens, palms sway, morning mist moves between the houses",
 "d01d": "very fast exhilarating aerial flight forward over the dunes and over one mountain range after another toward the horizon, clouds race above",
 "d01e": f"epic slow aerial rotation; the dark ring of the huge army tightens steadily around the small circle in the middle, dust columns rise; the men in the circle hold their shields; {BACK}",
 "d01f": "explosive; the armoured riders thunder straight toward the camera, hooves throw earth at the lens, dust swallows the sun, helmets and mail veils keep hiding every face, no one falls",
 "d01g": f"violent push; the line of men is forced backward toward the camera step by step behind their shields, arrows strike the shields, dust blasts past; {BACK}; no one falls and no wound appears",
 "d01h": "slow push-in over the seated rows toward the brilliant light in front, dust floats in the rays, robes stir slightly; nobody ever appears inside the light; " + BACK,
 "d01i": "sudden and strong; the hand clenches the wooden staff and strikes it once on the ground, dust jumps up into the ray of light",
 "d01j": "very fast low flight; the ripple of sand races ahead of the camera across the dunes toward the dark mountains, crest after crest lifting into the sunlight",
 "d01k": f"slow sideways glide behind the rows; a few seated men lean toward the man beside them, murmuring, hands open in astonishment; {BACK}",
 "d01l": f"fast tracking shot from behind; the rider gallops toward the oasis, cloak flying, golden dust streams behind; {HORSE}; {BACK}",
 "d01m": f"energetic tracking shot from behind; the horseman gallops up the slope and the warriors run with him toward the foot of the mountain, stones roll under their feet; {HORSE}; {MOUNT}; {BACK}",
 "d01n": "powerful slow crane downward behind the line of men; they lock their shields together at once and hold, while the dark army in the distance slows and stops in its own dust; " + BACK,
 "d01o": "the dark army keeps riding away into the huge golden cloud of dust until it disappears, the iron helmet in front rocks and settles, wind drags the dust",
 "d01p": "very slow push-in to the wooden staff leaning on the wall; the lamp flame trembles, moonlight dust drifts, nobody appears",
 "d01q": f"majestic slow orbit behind the horseman on the ledge; the sun rises over the desert horizon and light floods the valley, his cloak flows in the wind, the horse stands calm; {MOUNT}; {BACK}",
 "d02b": "slow forward glide straight through the middle of the herd; the camels walk and sway toward the camera on both sides, golden dust, each camel keeps four legs",
 "d02c": f"very fast low tracking shot from behind; the mare gallops at full speed, sand explodes from her hooves toward the camera, the red cloak whips; {HORSE}; {BACK}",
 "d02d": f"the horsemen with torches ride away from the camera and spread out left and right into the dark mountains, flames stream behind them; {HORSE}; {BACK}",
 "d02e": "slow steady glide forward along the empty coast road above the camel footprints toward the brilliant haze; small waves glitter, light shimmers; absolutely nobody and nothing ever appears in the light",
 "d02f": f"slow follow from behind; the man walks bent and careful away from the tent toward the waiting mare, the tip of the long spear drags a thin line in the sand; {BACK}",
 "d02g": "dust settles, the hand pushes down hard into the sand and the fingers grip it, grains slide between them, the sleeve moves in the wind; the mare far behind shakes her head and stays standing; no head and no face enters the frame",
 "d02h": f"intense; the mane and the red cloak fly in the wind, the rider leans lower and urges the mare faster toward the bright horizon, ground rushing past; {HORSE}; {BACK}",
 "d02a": "sudden and astonishing; the hard cracked ground gives way further, the mare's front sinks a little deeper, plates of dry earth tip and slide into the hole, a strong burst of golden dust shoots up around her legs and streams away in the wind, new cracks race toward the camera, she lifts and shakes her head and her mane flies; the same riderless saddled mare, her two front legs stay sunk in the ground up to the knees from first to last frame and never come out, her hind legs stay standing, no person appears; the mare is calm, unhurt, no blood",
 "d02i": "intense close view; the broken ground crumbles around her sunken front legs, she pulls once with her shoulders but the earth holds her, dust bursts up and swirls, small clods jump, slow push-in toward the hole; the same riderless saddled mare, her two front legs stay sunk in the ground up to the knees from first to last frame and never come out, her hind legs stay standing, no person appears; the mare is calm, unhurt, no blood",
 "d02j": f"awe-inspiring slow tilt up; the column of pale dust keeps pouring out of the ground and climbs higher and higher into the blue sky like smoke, the man and his mare stay still below; {BACK}",
 "d02k": "slow push-in; the small rolled leather is laid in the open palm and the fingers slowly close around it, wind stirs the sleeve, the leather stays blank",
 "d02l": f"slow push-in from behind; the rider keeps one arm stretched out, the distant horsemen turn around and ride away into the dust; {HORSE}; {BACK}",
 "d02m": "slow orbit around the still rider on the hill; the sun sinks into the sea, his cloak moves in the wind, the bare shore glows below; " + BACK,
 "d02n": f"slow follow from behind; the man walks toward the oasis leading his mare, light grows over the palms, the spear stays behind stuck in the sand; {HORSE}; {BACK}",
}
g.RULES = g.RULES.replace("qisar/", "ajaib4/").replace(
    "أو كتابة،", "أو كتابة، أو رجل يلتفت فيظهر خده من الجانب، أو شخص أو ظل أو هيئة في ضوء d01h أو في طريق d02e (⛔ مانع قاطع)، أو فرس بقوائم زائدة أو متألمة أو مجروحة، "
    "أو رجل يسقط قتيلاً، أو فرس تُخرج يديها من الأرض في d02a وd02i أو تنقلب، أو حركة ضعيفة تكاد الصورة معها تثبت،")

if __name__ == "__main__":
    g.main(*sys.argv[1:3])
