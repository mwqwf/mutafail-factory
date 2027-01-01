# -*- coding: utf-8 -*-
"""أمر جروك: مقطع واحد لكل صورة، ثم تُقصّ منه لقطاتها متصلة (tools/cut_image_clips.py) فلا يقفز المشهد إلى أوله.

  python3 ops/research/babilyun/grok.py <مجلد الفيلم في مستودع الصور>
⛔ لا يكتب شيئاً إن غابت صورة واحدة من صوره (أمر المالك 2026-12-23: أمر واحد كامل بعد جاهزية كل الصور).
الذيل بلا ذكر الغبار: ذكره ولو نفياً يستدعيه (درس الهرمزان).
"""
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
END = (" One continuous take, natural real-time speed, clear air. Nobody and nothing new enters, everyone keeps his exact clothes and headwear, every man "
       "seen from behind keeps his back to the camera and never turns his head, no hidden face is revealed, buildings stay solid and unchanged, no "
       "morphing, no shake, no cut, no text")
P = {
 "I01": "slow push-in at walking pace; the cloaked man in the white turban walks steadily away from the camera toward the open gate, his cloak swaying with each step, the four guards stand still, the hanging lamp sways a little",
 "I02": "very slow push-in; the two arms tighten around the heavy stone block and inch it a finger's width closer to the edge, muscles straining, the crowd below shifts slightly, the lamp flame flickers",
 "I03": "slow push-in; the commander leans closer to the soldier's ear, his lips moving in a low whisper, a sly smile growing, the soldier holds his arm still pointing at the gate roof",
 "I04": "slow follow; the cloaked man walks away from the camera down the vaulted passage toward the bright opening, his long shadow sliding over the flagstones, the lamp flame flickers",
 "I05": "very slow push-in; the two men walk side by side away from the camera, the one in the striped cloak leans his turban slightly toward the other and straightens again, torch flames flicker",
 "I06": "static low camera; the sandalled foot stops, its heel settles on the stone, the hem of the cloak swings once and comes to rest, the lamp flame flickers, the men in the distance walk slowly away",
 "I07": "very slow push-in from below; the huge block tilts forward by a hair and settles back on the parapet, a thin trickle of grit falls from its edge, light clouds slide behind it",
 "I08": "slow crane up along the wall toward the thin ladder; palm leaves stir, cloaks of the men seen from behind move in the wind, the ladder stands still, the lamp flame flickers",
 "I09": "slow crane up; the six men stand still seen from behind, their cloaks and turban ends stirring in the wind, the river water glitters, the fortress stays motionless",
 "I11": "slow drift along the ridge; the plain banners ripple in the wind, the small groups stand in place with cloaks stirring, clouds move slowly over the low sun",
 "I12": "slow push-in; the soldiers on the wall cup their hands and call out across the trench, one waves an arm, everything else stays still",
 "I14": "very slow push-in; the two hands pull the cord tight around the folded papyrus and finish the knot, the reed pen lies still beside it",
 "I16": "slow lateral track; the scout keeps his arm out and moves his pointing hand slowly along the line of the hill, the man beside him nods slightly, cloaks stirring",
 "I17": "slow top-down push-in; the hand draws the stick slowly to the right, extending the line in the smooth sand, the lines already drawn stay unchanged",
 "I18": "slow follow; the dense column of horsemen rides away from the camera along the foot of the hill in the moonlight at a steady walk, tails and cloaks swaying",
 "I20": "slow forward follow; the battle line walks away from the camera in step toward the distant enemy line, spears swaying, shields held at the side, cloaks swinging",
 "I21": "slow lateral track; the two lines push shield against shield, the men in front brace their legs and lean harder, spears waver above them, no one falls, no blood",
 "I23": "slow high drift forward; the wedge of horsemen gallops away from the camera out of the ravine toward the backs of the distant line, cloaks and manes flying",
 "I24": "handheld-smooth follow; the armoured soldiers run away from the camera along the causeway toward the open gate, red cloaks flying, the fallen shields lie still on the ground",
 "I25": "static low camera; the two enormous gate leaves swing the last short way and close against each other, the blade of light between them narrows and goes out, the walls stay still",
 "I27": "slow push-in; the tall man seen from behind draws the saddle strap tight and rests his hand on the saddle, the grey horse shifts its weight and flicks its tail, the end of his turban stirs",
 "I29": "very slow push-in; the open palm slowly pushes away and the hand withdraws a little from the ring, the ring stays still on the cloth, the light shifts faintly",
 "I30": "slow follow; the lone rider on the camel moves away from the camera over the red dunes at an even swinging pace, his cloak streaming behind him",
 "I31": "slow follow; the four horsemen ride side by side away from the camera at a walk, tails swaying, cloaks stirring, the endless column moves slowly far off to the left",
 "I32": "static camera; the team hauls the ropes down hard, the long wooden arm swings up and the stone flies off toward the fortress, the arm rocks to rest, the wall stays undamaged",
 "I33": "slow follow from above; the unarmed cloaked man walks away from the camera along the causeway toward the half-open gate, his cloak swaying, the two guards stand still",
 "I34": "slow push-in past the shoulder; the commander listens with his chin in his hand, one eyebrow rising, a crooked smile spreading, the turbaned man in front stays still with his back to the camera, the lamp flickers",
 "I35": "very slow push-in; the commander rubs his chin slowly, his narrow eyes slide to the side and he smirks, the lamp flame trembles",
 "I36": "slow upward follow; the soldier runs up the spiral stairs away from the camera, the red cloak swinging, the torch flame streaming",
 "I37": "static low camera; the small cloaked man walks calmly away beneath the arch, the great block above him rocks slightly on the parapet and stays there, a little grit falls",
 "I38": "slow follow; the man in the sand-coloured cloak strides out of the dark gateway into the sunlight away from the camera, the cloak lifted by the wind, the men and horses ahead shift in place",
 "I42": "slow push-in; hands pass a piece of bread across the small fire, flames flicker and light the cloaks, all the men stay seated with their backs to the camera",
 "I43": "slow push-in; the two bareheaded envoys seen from behind speak to the empty seat before them with small movements of their open hands, the striped awning stirs, the river glitters",
 "I46": "slow push-in; the robed officials seen from behind argue, arms rising and falling over the table, the lamp flame trembles, the overturned stool lies still, moonlight moves on the water",
 "I48": "slow high push-in; the small troop of horsemen rides away from the gate along the causeway toward the plain, a light haze behind them, the river glitters, lamp flames flicker",
 "I49": "energetic; the rider in the dark cloak settles into the saddle as the black horse rears once, comes down and springs forward, the cloak sweeping, the others stay in place",
 "I50": "fast forward follow; the lone rider in the dark cloak gallops away from the camera after the fleeing troop, which keeps running ahead in the distance",
 "I51": "static ground-level camera; hooves pound past between the bags, belts and cloaks lying on the sand, a belt rolls over and settles, no person visible",
 "I52": "fast lateral track beside the horse; the black horse gallops past the scattered belts without slowing, its rider in the dark brown cloak leans forward and looks only ahead",
 "I53": "slow high push-in; stones fall from the wall and strike the ground around the rider, one bounces off his raised round shield, the horse sidesteps, he stays in the saddle",
 "I58": "very slow push-in; the old man in the grey cloak moves his raised hand slowly in warning, the man in the yellow turban listens without moving, the lamp flame trembles, the black horse flicks its tail",
 "I61": "slow follow; the man in the yellow turban walks away from the camera down the empty market lane carrying the long ladder on his shoulder, the lamp flame flickers",
 "I62": "slow push-in; the crouching warriors lean in toward the man in the yellow turban, who raises one hand slightly and lowers it, all with their backs to the camera, moonlight on the water",
 "I64": "very slow push-in; the leather sandal presses down on the rung, the rope lashing tightens and creaks, the wood bends a little under the weight",
 "I65": "very slow push-in; the fist tightens on the hilt and lifts the straight blade a little, moonlight slides along the steel",
 "I66": "slow upward follow; the warrior in the yellow turban climbs two rungs up the ladder away from the camera, the bare straight sword held in his right hand, his robe swaying, the men below look up",
 "I67": "very slow push-in; the sentry leans on his spear with his back turned to the ladder and shifts his weight, the brazier flames move, the two ladder tips tremble slightly",
 "I68": "slow low push-in; the dark silhouette on the highest battlement raises the straight sword to the sky and holds it there, robe and turban end streaming in the wind, the light on the horizon grows",
 "I93": "slow follow; the warrior in the yellow turban strides along the wall walk away from the camera with his sword held low, robe swaying, mist drifting past the towers",
 "I69": "slow crane up; the whole crowd seen from behind thrusts swords and shields up again and again in one rhythm, turban ends swaying",
 "I70": "static low camera; hands grip the rungs and shoulders push upward, the wooden ladder bends and trembles under the weight, all backs to the camera",
 "I71": "slow push-in; the man in the sand-coloured cloak holds both arms wide and the men in front of him stop and step back, the ladder behind sways",
 "I88": "slow lateral track; the three warriors haul themselves over the parapet one after another onto the wall walk, backs to the camera, shields shifting on their backs",
 "I73": "slow push-in; the soldiers seen from behind lift their helmeted heads higher toward the wall top and take half a step back, torch flames shaking",
 "I74": "handheld-smooth push-in; the commander stumbles back a step, hands thrust out, eyes wide and darting upward, mouth trembling, sweat on his cheeks",
 "I75": "slow follow; the soldiers run away from the camera down the colonnade toward the river steps, cloaks flying, the dropped spears and helmets lie still",
 "I76": "slow follow; the man in the yellow turban leads the warriors down the steep stairway away from the camera toward the barred gate, robes swaying, lamp flames flickering, the gate stays shut",
 "I77": "slow push-in; the warriors seen from behind heave the massive wooden bar upward together off its brackets, the crack of white light between the gates widens a little",
 "I78": "slow high push-in; the flood of warriors streams forward away from the camera through the open gates into the bright morning light, long shadows running over the ground",
 "I79": "slow push-in; the old man in the green robe steps down from the barge onto the stone quay with his empty hands open, the cloaked man waiting for him stays still, all backs to the camera, the water ripples",
 "I80": "very slow push-in; the two hands slowly lay the sealed parchment flat on the table and draw back a little, the light beam shifts",
 "I91": "slow follow; the lone rider moves away from the camera along the track toward the desert at an easy canter, his cloak lifting, palm leaves stirring, the river glittering",
 "I83": "slow pull-back; the cloaked man in the white turban walks calmly away through the open gate toward the sunset over the river, the ladder stands still against the wall",
}
RULES = ("الصورة في images/، فإن غابت عنها فهي في raw/ بالاسم نفسه. حرّك كل صورة بأمرها حرفياً، بالمدة المكتوبة في seconds (إن لم تتح الأداة 10 ثوانٍ فأطول ما "
         "تتيحه)، 16:9 بأعلى دقة متاحة (1080p)، بلا صوت. احفظ المقطع باسمه في babilyun/clips_src/ وادفع إلى main كل 4 مقاطع. لا تلمس أي ملف آخر ولا أي مجلد آخر. "
         "افحص 10 إطارات من كل مقطع بعينك وأعِد ما فيه: وجه ظاهر لمسلم أو صحابي، أو التفات رأس أحدهم إلى الكاميرا، أو امرأة، أو شخص أو حيوان جديد، أو تبدّل "
         "لباس أو عمامة، أو سقوط الصخرة عن السور، أو انفجار رمل، أو دم، أو تشوّه يد أو سلاح أو فرس، أو ارتعاش أو كتابة أو صليب. وجه قائد حامية الروم وحده يظهر، ماكراً لا وقوراً. "
         "محاولتان لكل مقطع على الأكثر، ثم اذكره في التقرير. إن رفضت الأداة أمراً فخفّف لفظه وأعد. حين لا يبقى ناقص غيّر status إلى done، "
         "وفي كل الأحوال اكتب babilyun/_grok_report.txt (ما أُنجز وما أُعيد ولماذا وما تعذّر).")


def main(media):
    rd = lambda n: json.load(open(os.path.join(HERE, n), encoding="utf-8"))
    bt, eng = rd("voice_bt.json"), {r["id"]: r["engine"] for r in rd("motion_classes.json")["shots"]}
    need, ids = collections.OrderedDict(), {}
    for s in rd("shots.json"):
        if eng[s["id"]] == "grok":
            i = s["file"].split(".")[0]
            need[i] = need.get(i, 0) + sum(bt[b][1] - bt[b][0] + .3 for b in s["blocks"]) + float(s.get("hold") or 0)
            ids.setdefault(i, []).append(s["id"])
    if set(need) != set(P):
        raise SystemExit("⛔ أوامر لا تطابق الصور: %s" % sorted(set(need) ^ set(P)))
    miss = [i for i in need if not any(os.path.exists(os.path.join(media, d, i + ".jpg")) for d in ("images", "raw"))]
    if miss:
        raise SystemExit("⛔ لا أمر لجروك: صور غائبة: " + " ".join(miss))
    # إبطاء حتى 15٪ لا يُرى، فلا تُدفع عشر ثوانٍ بلا حاجة
    items = [{"clip": "clips_src/%s.mp4" % i, "image": "images/%s.jpg" % i, "seconds": 6 if t + .5 <= 6.9 else 10, "shots": ids[i],
              "prompt": P[i] + "." + END} for i, t in need.items()]
    job = {"status": "pending", "film": "babilyun", "tool": "Grok GenerateVideo", "count": len(items),
           "note": "أمر واحد كامل لفيلم حصن بابليون. المقطع الواحد للصورة كلها، ثم يقصّه المصنع لقطات متصلة.", "rules": RULES, "items": items}
    with open(os.path.join(media, "grok_job.json"), "w", encoding="utf-8") as f:
        json.dump(job, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("✅ أمر جروك: %d مقطعاً (%d بعشر ثوانٍ)" % (len(items), sum(i["seconds"] == 10 for i in items)))


if __name__ == "__main__":
    main(sys.argv[1])
