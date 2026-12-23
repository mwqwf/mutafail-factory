# -*- coding: utf-8 -*-
"""أمر جروك: مقطع واحد طويل لكل صورة (لا مقطع لكل لقطة)، ثم تُقصّ منه لقطاتها متصلة فلا يقفز المشهد إلى أوله (درس خيبر).

  python3 ops/research/hurmuzan/grok.py <مجلد الفيلم في مستودع الصور> <film_bt.json>
⛔ لا يكتب شيئاً إن غابت صورة واحدة من صوره (أمر المالك 2026-12-23: لا يُرسل قبل جاهزية كل الصور).
"""
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
END = (" One continuous take, natural real-time speed. Any dust is only a thin even haze: no dust bursts, no explosions, no sand pouring from "
       "walls. Nobody and nothing new enters, everyone keeps his exact clothes, and headwear, every Muslim keeps his back to the camera "
       "and never turns his head, no hidden face is revealed, no morphing, no shake, no cut, no text")
P = {
 "I01": "slow push-in; the crowned captive shuffles one short step on foot and glances around uneasily with bound hands, the three riders walk their horses slowly away from the camera, tails swaying",
 "I02": "slow follow behind; the crowned man in gold and the two warriors walk steadily away down the lane, robes swinging with each step, the hanging lamp sways a little",
 "I04": "slow push-in; the captive stands silent, his chest rises and falls, his eyes shift nervously to one side, his bound hands tighten, his mouth stays closed, dust drifts in the light beam",
 "I06": "very slow push-in; a drop of sweat slides down his temple, his lips tremble and part once as if to speak, his eyes dart to the side",
 "I07": "slow lateral track; the hand draws the straight sword a little further out of the scabbard and stops, a glint of sunlight runs along the blade, dust floats in the beam",
 "I08": "slow push-in past the shoulder; the tall man in the patched cloak lifts his open palm slightly in a calm gesture and holds it, his cloak edge sways, the seated men and the distant captive stay still",
 "I09": "slow push-in; the young man in the white robe walks calmly out through the bright doorway away from the camera, his long shadow slides over the mats",
 "I12": "fast then settling; the arrow is already stuck in the shield, the rider rocks back in the saddle from the blow and steadies himself, the horse tosses its head and takes a step, the rider keeps his back to the camera",
 "I13": "slow lateral track; the kneeling warrior braces the round shield over the crouching man, the shield shudders slightly, their cloaks stir in the wind, the arrows stay fixed in the shield",
 "I14": "slow push-in; flames climb and lick over the wooden gate, sparks and smoke rise into the night sky, the gate stays shut and standing, the tiny man with the torch walks slowly away",
 "I19": "slow lateral track; the ranks of armoured infantry march forward out of the gate in step with tall shields and level spears, boots striking the ground, helmets hide their faces",
 "I20": "handheld-smooth track; the warriors step back slowly under their shields away from the city, the fallen banner ripples on the ground, the horse walks on, all backs to the camera",
 "I21": "slow push-in toward the bareheaded man in the middle; the four warriors around him lean in slightly and shift their weight, sleeves and tent cloth stir in the wind",
 "I23": "energetic forward follow; the wall of warriors runs away from the camera across the field toward the distant line, banners streaming, swords held low, robes flying",
 "I24": "static camera, crisp clear air over dry firm ground; the armoured soldiers jog away from the camera toward the narrow gate at the far end, each stays sharply visible the whole time and grows smaller with distance, spears held upright, the wicker shields lie still",
 "I27": "nearly static camera; only the lamp flame and the tent ropes and cloth edges move; the pure black silhouette in the tent stays exactly where he stands, a flat black shape with no features, his spear stays lowered across the entrance in the same hand without moving, the cloaked man in front takes a slow breath and shifts his weight",
 "I28": "very slow push-in; the old man in the embroidered coat leans forward slightly and speaks with a small movement of his shoulders, the lamp flame trembles, the dark seated figure stays completely still",
 "I32": "slow push-in; the broad-shouldered man steps forward out of the line toward the lamp and presses his hand to his chest, the other men stay in place, the lamp flame flickers",
 "I33": "slow push-in; the man in white wades away from the camera deeper into the moonlit river, ripples widening around him, reeds swaying on the far bank",
 "I34": "slow lateral track; the two swimmers glide away from the camera side by side toward the great wall, small wakes behind them, the torch on the wall flickers",
 "I35": "slow push-in; the man in white moves forward away from the camera into the dark flooded arch, water swirling around him, moonlight trembling on the river",
 "I36": "very slow push-in along the water; the small distant figure under the loose white cloak moves away low through the tunnel, the hanging lamp sways, water drips from the stone, reflections tremble",
 "I37": "slow follow; the two cloaked men walk upright away from the camera through the knee-deep water, heavy cloaks dragging, light rippling over the vaults",
 "I38": "slow push-in; the man in the loose white cloak climbs the last steps out of the cistern away from the camera, water running off the heavy cloth, the lamp flickers, leaves stir",
 "I39": "slow follow; the man in brown raises one arm and points toward the stairway and the gate while the man in white stands beside him, both keep their backs to the camera",
 "I40": "slow push-in through the lattice; the crowned man lounging on the cushions lifts his cup, drinks and laughs coarsely, the three nobles seen from behind nod, lamp flames flicker",
 "I41": "very slow push-in; the wet fist tightens around the dagger handle until the knuckles whiten, the blade stays still, stripes of light shimmer over it, a drop of water falls",
 "I42": "very slow push-in; the man in white leans toward the bright doorway with the dagger held low, the companion in brown grips his arm and holds him back, light flickers in the doorway",
 "I44": "very slow push-in; the two hands slide the dagger slowly all the way into its leather sheath and rest there, drops fall from the wet sleeve",
 "I46": "slow crane up; the men on the dark river bank stand up straighter and step forward together toward the water, robes stirring, moonlight glittering on the river",
 "I48": "slow lateral track; the hands on the left lower the sheathed sword into the open hands on the right, which close around it, the lamp flame trembles",
 "I49": "energetic; the man in white lands in the river and wades forward away from the camera, dozens of men plunge in around him, spray flying in the moonlight",
 "I50": "slow high drift forward; the long line of tiny swimmers moves steadily across the dark water toward the black opening in the wall, thin wakes trailing behind them",
 "I51": "very slow push-in that stays far behind the five men; all five stand still side by side with the backs of their heads to the camera, water drips from their cloak hems, soft moonlight ripples gently on the pool, the pool surface stays smooth and natural",
 "I52": "slow crane; the warriors run away from the camera, one group toward the barred gate and one group up the stairway, the gate stays shut",
 "I53": "static camera; the warrior in white seen from behind brings his one sword down once and the guard blocks it with the shaft of his one spear, they push against each other and hold; exactly one sword and one spear in the whole scene, each keeps its shape, each man has two hands, the warrior never shows his face, no blood",
 "I54": "slow push-in; the man on the ground keeps his arm stretched out pointing the way and stays still, his heavy blanket lies flat and motionless on him, the three men run on away from the camera along the wall and grow smaller",
 "I55": "low angle hold; the dark silhouettes run in through the open gate toward the camera with raised swords and stay pure black silhouettes against the dawn sky, the open doors stay still",
 "I56": "slow push forward; the warriors press their round shields against the armoured guards and drive them back step by step under the arches, shafts of sunlight through thin smoke, no blood",
 "I57": "slow push-in; the crowned man starts up from the bench in alarm, eyes searching the ceiling, one hand reaching out, the overturned silver table rocks and settles, the lamp flickers",
 "I59": "slow push-in; the crowned archer draws the bow harder, arms trembling, eyes darting along the walls, sweat on his face, he does not release the arrow",
 "I61": "slow high push-in; the bow and the quiver come to rest on the stone steps and stay still, all the arrows stay inside the open top of the quiver, the golden rounded bottom of the quiver stays closed, the two hands in gold cuffs come together slowly beside the rope, clear air",
 "I62": "slow follow; the small caravan of camels walks away from the camera across the red desert at an even step, robes and fringes swaying, the captive sits bound",
 "I64": "slow push-in; the captive speaks with bound hands spread, his lips and hands moving, eyes restless, the dark shoulder in the foreground stays still",
 "I65": "slow push-in; the tall man in the patched cloak turns his shoulders slightly toward the young man in white, both still with their backs to the camera, dust drifting in the light",
 "I66": "slow lateral track; the young man in white explains with one open hand, the tall cloaked man listens without moving, dust in the light shaft",
 "I67": "very slow push-in; the clenched fist tightens on the sword hilt, tendons rising, the patched cloak stirs, the sword is not drawn",
 "I69": "slow push-in; the young man in white keeps his arm out as a barrier in front of the tall cloaked man, the crowned captive kneeling behind him lowers his head, robes stirring",
 "I71": "slow push-in; the seated men turn their shoulders a little toward the standing young man in white, turban ends sway, dust floats in the light shaft",
 "I73": "slow follow; the young man in white hurries out through the doorway away from the camera into the bright lane, his turban end flying",
 "I74": "slow push-in; the young man in white takes one step toward the broad warrior in the yellow turban, who straightens up from the wall, both keep their backs to the camera",
 "I75": "slow push-in; the two men walk side by side away from the camera into the dark palm-roofed hall, light flooding past them",
 "I76": "very slow push-in; the hand under the patched brown sleeve pushes the straight sword the last short way into its scabbard and rests on the hilt, dust floating in the light",
 "I77": "slow push-in; the Persian soldier stands still from behind and holds the same spear pointing down to the ground without moving it for the whole clip, the distant rider keeps his open empty hand raised, only the reeds sway and the stream flows and the horse flicks its tail",
 "I79": "slow push-in; the finger of the man in brown moves slowly along the wing of the bird drawn in the sand, the drawing stays unchanged, the lamp flame trembles",
 "I80": "slow push-in; the man in white walks calmly away from the camera out through the doorway into the sunset light, his long shadow stretching over the floor",
}


# الجولة الثانية (2026-12-23): ذكر الغبار في الذيل نفسه كان يستدعيه، فالمُعاد له ذيل بلا ذكره
REDO = ("I24", "I27", "I51", "I53", "I54", "I61", "I77")
END2 = (" One continuous take, natural real-time speed, perfectly clear clean air. Nobody and nothing new enters, everyone keeps his exact clothes and headwear, "
        "every man keeps his back to the camera and never turns his head, no hidden face is revealed, no morphing, no shake, no cut, no text")


def main(media, bt_path):
    rd = lambda p: json.load(open(p, encoding="utf-8"))
    bt = rd(bt_path)
    eng = {r["id"]: r["engine"] for r in rd(os.path.join(HERE, "motion_classes.json"))["shots"]}
    need, ids = collections.OrderedDict(), {}
    for s in rd(os.path.join(HERE, "shots.json")):
        if eng[s["id"]] == "grok":
            t = sum(bt[b][1] - bt[b][0] + .3 for b in s["blocks"]) + float(s.get("hold") or 0)
            need[s["file"]] = need.get(s["file"], 0) + t
            ids.setdefault(s["file"], []).append(s["id"])
    assert set(need) == set(P), "أوامر لا تطابق الصور: %s" % sorted(set(need) ^ set(P))
    # المكبّرة في images/ أو الأصل في raw/: مخرج جروك 1080 فلا ينتظر التكبير
    miss = [i for i in need if not any(os.path.exists(os.path.join(media, d, i + ".jpg")) for d in ("images", "raw"))]
    if miss:
        raise SystemExit("⛔ لا أمر لجروك: صور غائبة: " + " ".join(miss))
    # إبطاء حتى 15٪ لا يُرى، فلا تُدفع عشر ثوانٍ بلا حاجة
    items = [{"clip": "clips_src/%s.mp4" % i, "image": "images/%s.jpg" % i, "seconds": 6 if t + .5 <= 6.9 else 10, "shots": ids[i],
              "prompt": P[i] + "." + (END2 if i in REDO else END)} for i, t in need.items()]
    job = {"status": "pending", "film": "hurmuzan", "tool": "Grok GenerateVideo (مدفوع)", "count": len(items),
           "note": "أمر واحد كامل لفيلم الهرمزان. الصور كلها جاهزة: خذ الصورة من images/، وإن لم تكن فيها فمن raw/ بالاسم نفسه. المقطع الواحد للصورة كلها، ثم يقصّه المصنع لقطات متصلة.",
           "rules": RULES, "items": items}
    with open(os.path.join(media, "grok_job.json"), "w", encoding="utf-8") as f:
        json.dump(job, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("✅ أمر جروك: %d مقطعاً (%d بعشر ثوانٍ)" % (len(items), sum(i["seconds"] == 10 for i in items)))


RULES = ("الصورة في images/، فإن غابت عنها فهي في raw/ بالاسم نفسه (تُنقل أثناء عملك لا غير). حرّك كل صورة بأمرها حرفياً، بالمدة المكتوبة في seconds (إن لم تتح الأداة 10 ثوانٍ فاجعلها أطول ما تتيحه)، 16:9 بأعلى دقة متاحة "
         "(1080p)، بلا صوت. احفظ المقطع باسمه في hurmuzan/clips_src/ وادفع إلى main كل 4 مقاطع. لا تلمس أي ملف آخر ولا أي مجلد آخر. "
         "افحص 10 إطارات من كل مقطع بعينك وأعِد ما فيه: وجه ظاهر لمسلم أو صحابي، أو التفات رأس أحدهم إلى الكاميرا، أو امرأة، أو شخص أو حيوان "
         "جديد، أو تبدّل لباس أو عمامة أو تاج، أو انفجار رمل، أو باب مغلق ينفتح، أو دم، أو تشوّه يد أو سلاح أو ارتعاش أو كتابة أو صليب. "
         "وجه الهرمزان وحده يظهر، قلقاً لا وقوراً. محاولتان لكل مقطع على الأكثر، ثم اذكره في التقرير. إن رفضت الأداة أمراً فخفّف لفظه وأعد. "
         "حين لا يبقى ناقص غيّر status إلى done، وفي كل الأحوال اكتب hurmuzan/_grok_report.txt (ما أُنجز وما أُعيد ولماذا وما تعذّر).")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
