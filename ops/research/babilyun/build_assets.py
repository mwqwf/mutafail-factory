# -*- coding: utf-8 -*-
# يُنفَّذ من build.py بعد بناء الكتل (يرث S وblocks وsections وjw وat وwords وSEC وRUNTIME وP وHERE).
exec((HERE / "images.py").read_text(encoding="utf-8"))
bible = {
    "look": "cinematic historical documentary still, photoreal, palette of Nile green, pale limestone and terracotta brick, "
            "soft 35mm film grain, gentle halation, high dynamic range, crisp "
            "micro-detail, native 16:9 composition",
    "motif": "a great stone block resting on the parapet above the fortress gate; and one thin wooden ladder against the same wall, "
             "standing in a quiet courtyard at the end",
    "era": "641 CE: the late Roman river fortress of Babylon in Egypt with round towers and high walls banded in brick and pale "
           "limestone, a dry trench with wooden gates, the Nile with moored wooden ships; Roman soldiers with iron helmets, scale or "
           "mail armour and oval shields; Arab warriors in simple wool and linen robes and turbans, a few mail shirts, straight "
           "swords in leather scabbards, round leather shields, horses and camels, clay oil lamps",
    "figures": "every Muslim figure seen from behind, in silhouette or at distance, faces never visible; no Muslim figure is shown "
               "as a central leader",
    "avoid": "no crosses, stars, eagles or any religious symbol on banners, shields or buildings, no inscriptions or "
             "Quranic text, no blood or gore, no bodies, no domes, no minarets, no stirrups, no curved scimitars, no "
             "gunpowder, no modern objects, no pyramids, no fantasy armour, an all-male scene",
}
jw("style_bible.json", bible)

MAPS = {
 "M01": "Route of the army from the coast of Syria through al-Farama and Bilbays to the fortress",
 "M02": "Plan of the fortress of Babylon between the Nile and the trench",
 "M03": "The road from the fortress down the western delta to Alexandria",
 "M04": "The five hundred horsemen circling behind the hill at night",
 "M05": "The ride around the trench and the men spread along it",
 "M06": "The boat bridge from the river side of the fortress to the island",
 "M07": "The market side of the wall, away from the gate, where the ladder stood",
 "M08": "The fallen fortress: ladder on the wall and the gate opened from inside",
 "M10": "The men drawn up every dawn at the mouths of the trench",
 "M11": "The second ladder on another side of the wall",
 "M09": "The open road from the fortress to Alexandria",
}
CARDS = {"C01": "comparison card: the climbers opened the gate from inside versus the garrison opened it themselves"}
# الإسقاط خطّي (طول/عرض) في إطار 1920×1080 للخرائط الجغرافية الثلاث؛ والبقية مخطّطات للحصن بمواضع بكسلية تقريبية
def _cal(l0, l1, b0, b1):
    return (1920 / (l1 - l0), -l0 * 1920 / (l1 - l0), -1080 / (b1 - b0), b1 * 1080 / (b1 - b0))
BOX = {"M01": (29.4, 36.2, 28.6, 32.425), "M03": (29.2, 32.6, 29.35, 31.2625 + .45), "M09": (28.4, 34.0, 29.1, 32.25)}
BOX["M03"] = (29.0, 33.0, 29.4, 31.65)
CAL = {k: _cal(*v) for k, v in BOX.items()}
def xy(lon, lat, m):
    ax, bx, ay, by = CAL[m]
    return [round(ax * lon + bx), round(ay * lat + by)]
# غزة 34.45/31.50، الفرما 32.55/31.04، بلبيس 31.56/30.42، حصن بابليون 31.23/30.01، الإسكندرية 29.90/31.20
GEO = {"غزة": (34.45, 31.50), "الفرما": (32.55, 31.04), "بلبيس": (31.56, 30.42), "حصن بابليون": (31.23, 30.01), "الإسكندرية": (29.90, 31.20)}
G = lambda n, m: xy(*GEO[n], m)
lab = lambda t, p, dx=0, dy=0, **k: dict({"text": t, "x": p[0] + dx, "y": p[1] + dy}, **k)
FORT, HILL, ISLE = [1000, 540], [1560, 330], [400, 560]
NOTEXT = " No labels, no symbols, no people, no flags, no borders. No text, no letters, no captions, no watermark."
GEOMAP = ("Top-down antique documentary terrain map, equirectangular, covering exactly longitude %s to %s east and latitude %s to %s "
          "north: %s. %s, soft relief shading, dark vignette." + NOTEXT)
PLAN = ("Top-down antique documentary plan, 1920x1080 frame: the wide Nile flowing from the bottom to the top along the left side "
        "(x from 200 to 620) with one long green island around pixel (400,560), and on its right bank an irregular Roman fortress of "
        "banded brick and stone with round towers around pixel (1000,540), a dry trench curving around its land side from (820,220) "
        "through (1300,540) to (820,860), and a bare limestone hill around (1560,330). %s. %s, soft relief shading, dark "
        "vignette." + NOTEXT)
MAP_BASE = {
 "M01": GEOMAP % (*BOX["M01"], "the Mediterranean coast across the top, the Nile delta fanning out on the left, the narrow Nile valley "
                  "running down from it, the empty Sinai peninsula in the middle and the two arms of the Red Sea at the bottom",
                  "Muted parchment, warm sand and Nile green tones"),
 "M02": PLAN % ("Wooden ships lie tight against the river wall of the fortress, and small wooden gates cross the trench",
                "Muted parchment, terracotta and Nile green in daylight"),
 "M03": GEOMAP % (*BOX["M03"], "the whole Nile delta with its two branches and canals, the coast and its lagoons on top, brown desert on both "
                  "sides", "Deep green fields, pale sand and sea slate tones"),
 "M04": PLAN % ("The hill is large and long, stretching from (1400,160) to (1720,620), with a dark cave mouth on its far side near (1640,470) "
                "and an open plain between it and the trench", "Night palette of indigo and cold moonlit sand"),
 "M05": PLAN % ("The view is closer, the trench is wide and clear and the ground outside it is empty sand",
                "Muted parchment, dusty ochre and olive in late light"),
 "M06": PLAN % ("The view is centred on the river: a line of moored boats forms a bridge from the river wall at (790,560) to the island at "
                "(500,560)", "Dark river teal, silver water and muted parchment"),
 "M07": PLAN % ("Outside the lower right corner of the wall near (1130,760) lies a cluster of small market stalls and lanes, far from the "
                "main gate at (1000,330)", "Night palette of deep blue and warm lamp amber"),
 "M08": PLAN % ("The main gate at (1000,330) stands open and the trench is crossed by a broad causeway in front of it",
                "Dawn palette of rose, pale gold and river green"),
 "M10": PLAN % ("Three narrow causeways cross the trench at (930,250), (1290,470) and (1130,800), with bare ground outside each",
                "First-light palette of cold grey blue and pale sand"),
 "M11": PLAN % ("The two farthest corners of the fortress, near (1130,730) and near (900,300), stand out clearly in raking light",
                "Pale dawn palette of mist grey, brick rose and river green"),
 "M09": GEOMAP % (*BOX["M09"], "the open Mediterranean on top, the green triangle of the Nile delta in the middle, the western desert on "
                  "the left and the empty land towards Sinai on the right", "Warm evening gold, faded green and deep sea blue tones"),
}
def route(name, pts, colour):
    return ("Transparent PNG layer the exact size of images/%s (1920x1080 after resizing): one bold hand-drawn campaign arrow "
            "in %s with a soft dark outline, passing through these pixel points in order %s and ending in a clear arrow head at "
            "the last point; nothing else on the layer, fully transparent elsewhere. Draw it over the map image so it follows "
            "the real places, then export the arrow alone. No text, no letters, no captions, no watermark." % (name, colour, " → ".join("(%d,%d)" % tuple(p) for p in pts)))
ROUTES = {   # الطبقة: (الخريطة، النقاط، اللون)
 "M01_march": ("M01", [G(n, "M01") for n in ("غزة", "الفرما", "بلبيس", "حصن بابليون")], "warm gold"),
 "M03_road": ("M03", [G("حصن بابليون", "M03"), xy(30.75, 30.45, "M03"), G("الإسكندرية", "M03")], "deep crimson"),
 "M04_flank": ("M04", [[1240, 860], [1600, 800], [1780, 560], [1660, 470]], "warm gold"),
 "M05_circle": ("M05", [[860, 180], [1240, 300], [1370, 540], [1240, 780], [860, 900]], "warm gold"),
 "M06_bridge": ("M06", [[790, 560], [640, 530], [500, 560]], "deep crimson"),
 "M07_ladder": ("M07", [[1370, 900], [1230, 850], [1130, 730]], "bright yellow"),
 "M08_gate": ("M08", [[1130, 730], [1010, 560], [1000, 330]], "bright yellow"),
 "M10_line": ("M10", [[1560, 760], [1430, 600], [1300, 480]], "warm gold"),
 "M11_second": ("M11", [[700, 130], [800, 200], [890, 290]], "bright yellow"),
 "M09_road": ("M09", [G("حصن بابليون", "M09"), xy(30.7, 30.5, "M09"), G("الإسكندرية", "M09")], "warm gold"),
}
def ar(name, word=None, dur=1.6, shown=False):
    e = {"file": "map/%s.png" % name, "kind": "arrow", "tail": ROUTES[name][1][0]}
    e.update({"shown": True} if shown else {"word": word, "dur": dur})
    return e
def spec(focus, layers, labels, zoom=(1.03, 1.12)):
    return {"engine": "remotion", "focus": focus, "tilt": 24, "zoom": list(zoom), "layers": layers, "labels": labels}
_g1 = lambda n, dx, dy, **k: lab("الشام" if n == "غزة" else n, G(n, "M01"), dx, dy, **k)
# كل خريطة للحصن بإطار غير أختها: قرب من الموضع المقصود، فلا يرى المشاهد اللوح نفسه مرتين
MAP_SPEC = {
 "M01": spec(G("الفرما", "M01"), [ar("M01_march", "خرج", 2.4)], [_g1("غزة", 40, 90), lab("مصر", G("بلبيس", "M01"), -260, 60, word="مصر")]),
 "M01b": spec(G("الفرما", "M01"), [ar("M01_march", shown=True)], [_g1("غزة", 40, 90, shown=True)]),
 "M01c": spec(G("بلبيس", "M01"), [ar("M01_march", shown=True)], [_g1("الفرما", 0, 90, word="الفرما"), _g1("بلبيس", 170, 40, word="بلبيس")]),
 "M02": spec(FORT, [], [lab("النيل", [400, 300], word="النيل"), lab("الخندق", [1390, 540], word="والخندق"), lab("حصن بابليون", FORT, 0, -30)], (1.05, 1.2)),
 "M03": spec(G("حصن بابليون", "M03"), [ar("M03_road", "طريق", 2.0)],
             [lab("حصن بابليون", G("حصن بابليون", "M03"), 230, -110), lab("الإسكندرية", G("الإسكندرية", "M03"), 0, 80, word="الإسكندرية")]),
 "M04": spec([1400, 520], [ar("M04_flank", "ساروا", 2.0)], [lab("الجبل", [1500, 330], word="الجبل"), lab("الحصن", FORT)], (1.28, 1.4)),
 "M04b": spec([1580, 470], [ar("M04_flank", shown=True)], [lab("المغار", [1500, 520], word="مغارا")], (1.55, 1.7)),
 "M05": spec(FORT, [ar("M05_circle", "وطاف", 2.4)], [lab("الخندق", [1500, 540], word="بالخندق"), lab("الحصن", FORT)]),
 "M05b": spec([1300, 540], [ar("M05_circle", shown=True)], [lab("الخندق", [1500, 540], shown=True), lab("الحصن", FORT, shown=True)], (1.38, 1.5)),
 "M06": spec([640, 560], [ar("M06_bridge", "جسر", 1.6)], [lab("الجسر", [650, 640], word="جسر"), lab("الجزيرة", [400, 440], word="جزيرة")], (1.48, 1.62)),
 "M06b": spec(ISLE, [ar("M06_bridge", shown=True)], [lab("الجزيرة", [400, 440], shown=True)], (1.62, 1.74)),
 "M06c": spec([620, 560], [ar("M06_bridge", shown=True)], [lab("النيل", [560, 660], word="النيل"), lab("الجزيرة", [400, 440], shown=True)], (1.34, 1.2)),
 "M10": spec([1330, 560], [ar("M10_line", "فيصف", 1.6)], [lab("أفواه الخندق", [1440, 400], word="أفواه"), lab("الحصن", FORT)], (1.5, 1.64)),
 "M10b": spec([1290, 470], [ar("M10_line", shown=True)], [lab("أفواه الخندق", [1440, 400], shown=True), lab("الحصن", FORT, shown=True)], (1.64, 1.74)),
 "M11": spec([1010, 530], [ar("M11_second", "ونصب", 1.4)], [lab("السلم الأول", [1310, 600]), lab("السلم الثاني", [700, 270], word="ثان")], (1.26, 1.36)),
 "M07": spec([1230, 640], [ar("M07_ladder", "ناحية", 1.6)], [lab("السوق", [1400, 630], word="السوق"), lab("الباب", [1000, 270], word="الباب")], (1.28, 1.38)),
 "M08": spec([1150, 620], [ar("M08_gate", "سلم", 1.8)], [lab("السلم", [1310, 690], word="سلم"), lab("الباب", [1000, 270])], (1.18, 1.3)),
 "M09": spec(G("حصن بابليون", "M09"), [ar("M09_road", "الطريق", 2.2)],
             [lab("حصن بابليون", G("حصن بابليون", "M09"), 230, 20), lab("الإسكندرية", G("الإسكندرية", "M09"), 0, 80, word="الإسكندرية")]),
}
ASSET_ITEMS = [{"file": "images/%s.jpg" % k, "size": [3344, 1882], "prompt": v} for k, v in MAP_BASE.items()] + [
 {"file": "map/%s.png" % k, "size": [1920, 1080], "prompt": route(m + ".jpg", pts, col)} for k, (m, pts, col) in ROUTES.items()]
import re as _re
bare = lambda t: _re.sub("[\u064b-\u0652\u0670\u0640]", "", t)
CARD_PANEL = ("PNG with a REAL transparent background (alpha channel), no checkerboard: a dark charcoal, slightly translucent "
              "rounded panel with a thin gold border. Write the Arabic text EXACTLY as given, letter by letter, correctly joined, "
              "right-to-left, without diacritics, adding no other words, letters, logos or watermark; crisp and fully legible")
CMP_TEXT = {"C01": (["فتحه من تسلقوا السور من الداخل", "فتحه أهل الحصن بأيديهم"], "الأشهر")}
for k, (rows, best) in CMP_TEXT.items():
    ASSET_ITEMS.append({"file": "cards/cmp_%s.png" % k, "size": [1536, 768], "prompt": CARD_PANEL + (
        ". Inside, %d stacked right-aligned rows of bold white Kufi text, each row on its own darker strip: %s%s" % (
            len(rows), "، ".join("«%s»" % bare(r) for r in rows),
            (". A small gold tag «%s» beside the first row" % best) if best else ""))})
ASSET_ITEMS.append({"file": "images/C01.jpg", "size": [3344, 1882], "prompt": (
    "The heavy wooden bar of a fortress gate lying on worn flagstones beside a half-open iron-bound gate leaf, one blade of morning "
    "light across it, deep shadows, seen from above. No people. No text, no letters, no captions, no watermark.")})

sl = []
for k, (subj, size, angle, light, face, _cls, _body) in IMG.items():
    e = {"id": k, "subject": subj, "size": size, "angle": angle, "light": light}
    if face:
        e["permitted_visible_subject"] = face
    sl.append(e)
jw("shotlist.json", sl)

sys.path.insert(0, str(HERE.parents[2] / "tools"))
from image_prompts import REVIEW_KEYS, bible as _bible, compose, lint  # noqa: E402

BB = _bible(str(P))
MUST_NOT_ALL = ["any woman or female figure", "any prophet in any form", "crosses, icons, domes, minarets, stirrups, "
                "curved scimitars or gunpowder", "any text, letters, numbers, logos or watermarks", "blood, gore or bodies",
                "modern objects", "extra fingers, fused hands or broken weapons"]
queue, bad = [], []
# درس الدفعة الأولى (2026-12-28): عبارة العصر المشتركة وضعت الحصن في المدينة والصحراء، واللون الأصفر في اللوحة العامة ألبس عمامة الزبير
# رضي الله عنه لغيره قبل وصوله. فالحصن لا يُذكر إلا حيث يذكره المشهد، والأصفر لا يُذكر إلا في وصفه هو.
ERA_OPEN = ("641 CE; Arab men in simple wool and linen robes and turbans, a few mail shirts, straight swords in leather scabbards, round "
            "leather shields, horses and camels, clay oil lamps; Roman soldiers, where named, with iron helmets, scale or mail armour and "
            "oval shields")
AT_FORT = _re.compile(r"fortress|gate|battlement|parapet|trench|wall|ladder|catapult|barge|quay|garrison commander|sentry", _re.I)
for e in sl:
    face = e.get("permitted_visible_subject")
    here = AT_FORT.search(_re.sub(r"no (river|building)[^,]*|over the wall", "", e["subject"]))
    pr = compose(e if here else dict(e, era=ERA_OPEN), BB)
    if "yellow turban" not in e["subject"]:
        pr = pr.replace(BB["figures"], BB["figures"] + "; turbans only in white, brown or grey")
    bad += ["%s: %s" % (e["id"], x) for x in lint(pr, visible_subject=face or "")]
    queue.append({
        "file": "images/%s.jpg" % e["id"], "prompt": pr, "size": [3344, 1882],
        "accept": {
            "must_show": e["subject"].split(",")[0],
            "must_not": (["any face other than %s; every other figure from behind or in silhouette" % face] if face
                         else ["any visible human face; every figure from behind, in silhouette or at distance"]) + MUST_NOT_ALL,
            "review": list(REVIEW_KEYS), "max_attempts": 3, "min_sharpness": 120,
            "quality": "generate at the tool's native 16:9 size (1672x941) and save it unscaled at the item's deliver path "
                       "(raw/<name>); do not upscale: the factory upscales it 2x with RealESRGAN_x2plus; no clipped "
                       "highlights over 1% and no crushed shadows over 3%; key action inside the central 90% (TV safe area); "
                       "same palette, lens and grain as style_bible.json",
            "on_fail": "regenerate up to 3 times, then change the shot size or angle; never accept a weaker image"},
    })
if bad:
    raise SystemExit("أوامر صور لا تجتاز lint:\n" + "\n".join(bad))
jw("queue_items.json", queue)
routed = {k: {"kind": "battle_map", "tool": "tools/battlemap.py", "must_show": v} for k, v in MAPS.items()}
routed.update({k: {"kind": "comparison_card", "tool": "tools/cards.py", "must_show": v} for k, v in CARDS.items()})
jw("routed_assets.json", routed)

MOVES = ["dolly_in", "pan_right", "dolly_out", "pan_left", "tilt_up", "orbit_left"]
base = lambda i: i if i in IMG or i in MAPS or i in CARDS else i.rstrip("bcde")
EMOTION = {"الصخرة فوق الباب": "tension", "حصن بين نهر وخندق": "awe", "قد رأينا ما صنعت": "tension", "من وراء الجبل": "action",
           "رجل مقام الألف": "journey", "تحت الصخرة": "tension", "أسارى في أيدينا": "revelation", "فارس لا يلتفت": "action",
           "أهب نفسي لله": "tension", "السلم": "action", "الباب من الداخل": "action", "ما بقي بعد السلم": "reflection"}
CAMERA = {"dolly_in": "a slow, steady push-in", "dolly_out": "a slow pull-back", "crane_up": "a gentle crane up",
          "truck_l": "a slow lateral track to the left", "truck_r": "a slow lateral track to the right",
          "reveal": "a slow reveal drifting past the foreground", "push_tilt": "a push-in with a slight upward tilt"}
PACE = {"action": "brisk and energetic", "tension": "taut and deliberate", "awe": "grand and unhurried",
        "reflection": "quiet and slow", "revelation": "slow and suspenseful", "journey": "steady",
        "aftermath": "heavy and still", "grief": "very slow"}
# عناصر حركة لا تصنع انفجار رمل ولا تراباً من الجدران (درس خيبر 2026-12-22)
ELEMENTS = [("torch", "torch flames flickering"), ("burning", "flames climbing slowly"), ("lamp", "the lamp flame trembling"),
            ("smoke", "thin smoke drifting"), ("banner", "banners stirring in the wind"), ("cloth", "cloth moving in the wind"),
            ("cloak", "the cloak edge swaying"), ("robe", "robe folds shifting"), ("tent", "tent fabric breathing in the wind"),
            ("river", "the river flowing"), ("water", "water rippling and catching the light"), ("horse", "horses shifting and breathing"),
            ("camel", "camels walking at an even step"), ("sky", "clouds sliding across the sky"), ("sunlight", "light shifting faintly")]
def motion_prompt(subject, move, emotion):
    low = subject.lower()
    acts = []
    for k, v in ELEMENTS:
        if k in low and v not in acts:
            acts.append(v)
    scene = subject.split(",")[0].strip().rstrip(".")
    return ("%s on %s, %s pace; %s. Steady camera, no shake, no morphing, no new people or animals appearing, every figure "
            "keeps its back or silhouette to the camera with no face revealed, no text"
            % (CAMERA.get(move, "a slow, steady push-in"), scene[0].lower() + scene[1:], PACE.get(emotion, "steady"),
               ", ".join(acts[:3]) or "subtle natural motion in the light and air"))


# لقطات بلا عنصر حي كبير ⇒ حركة العمق ولو في الدقيقة الأولى
STILL = set()
shots, tg = [], 0.0
for s in S:
    for x in s["blocks"]:
        img = base(x["img"])
        sh = {"id": "S%03d" % (len(shots) + 1), "file": img, "emotion": EMOTION[s["title"]]}
        if x["hold"]:
            sh.update(blocks=[], hold=x["hold"])
        else:
            sh["blocks"] = [x["id"]]
        if img.startswith("M"):
            sh.update(kind="map", file=img + ".jpg", map=MAP_SPEC[x["img"]], emotion="map")
        elif img.startswith("C"):
            sh["kind"] = "compare"
        elif (IMG[img][6] or tg < 60.0) and img not in STILL:      # حركة أجسام أو الدقيقة الأولى ⇒ مقطع حيّ من جروك؛ والساكن لحركة العمق البرمجية
            sh.update(kind="live", clip=sh["id"])
        else:
            sh["kind"] = "kb3d"
        shots.append(sh)
        tg += x["hold"] or words(x["text"]) * SEC
_order = [x["file"] for x in shots]
for i, f in enumerate(_order):
    assert f not in _order[:i] or _order[i - 1] == f, "صورة تعود بعد أن قطعها غيرها: " + f
_used = {f.split(".")[0] for f in _order}
assert not set(IMG) - _used, "صور بلا لقطة: %s" % sorted(set(IMG) - _used)
jw("shots.json", shots)
# الحركة من شعور الفصل (tools/motion_plan.py apply)، ثم أمر تحريك جروك لكل لقطة حيّة من وصف صورتها نفسها لا قالب واحد
import subprocess as _sp
_sp.run([sys.executable, str(Path(__file__).resolve().parents[3] / "tools/motion_plan.py") if "__file__" in dir() else "tools/motion_plan.py", "apply", str(P)], check=True, capture_output=True)
shots = json.loads((P / "shots.json").read_text(encoding="utf-8"))
sys.path.insert(0, str(HERE.parents[2] / "tools")); import motion_plan as _mp
for i, sh in enumerate(shots):   # لا حركة واحدة في لقطتين متجاورتين (الخريطة حركتها ثابتة، فيتنحّى جارها)
    if sh.get("kind") == "kb3d":
        near = {shots[j].get("move3d") for j in (i - 1, i + 1) if 0 <= j < len(shots)}
        if sh.get("move3d") in near:
            alt = [m for m in _mp.EMOTIONS[sh["emotion"]][0] if m not in near]
            if alt:
                sh["move3d"] = alt[0]
_END = (" One continuous take, natural real-time speed. Any dust is only a thin even haze: no dust bursts, no explosions, no sand pouring from walls. "
        "Nobody and nothing new enters, everyone keeps his clothes, no morphing, no shake")
VIDEO = {}
seen_live = {}
for sh in shots:
    if sh.get("kind") == "live":
        allowed = _mp.EMOTIONS[sh["emotion"]][0]
        nth = seen_live[sh["file"]] = seen_live.get(sh["file"], -1) + 1   # الصورة المكرّرة تُحرَّك بحركةٍ أخرى في كل ظهور
        cam = allowed[(int(sh["id"][1:]) + nth) % len(allowed)]
        sh["video_prompt"] = (VIDEO[sh["id"]] + _END) if sh["id"] in VIDEO else motion_prompt(IMG[sh["file"]][0], cam, sh.get("emotion"))
jw("shots.json", shots)

dur = lambda sh: sum(words(b_["text"]) for b_ in blocks if b_["id"] in sh["blocks"]) * SEC or sh.get("hold", 0)
tot = sum(dur(x) for x in shots)
live = sum(dur(x) for x in shots if x["kind"] == "live")
print("التحريك: حيّ بجروك %.0f٪ من الزمن · %d مقطعاً" % (100 * live / tot, sum(x["kind"] == "live" for x in shots)))

# ── العناوين والمصغرات ─────────────────────────────────────────
TITLES = [
 {"id": "a", "title": "عمرو بن العاص رضي الله عنه تحت صخرة بابليون", "thumb_text": "انظر فوقك",
  "complement_reason": "العنوان يسمي البطل والصخرة، والمصغرة تحذره منها وهو يمشي تحتها"},
 {"id": "b", "title": "سلم الزبير رضي الله عنه يسقط حصن بابليون", "thumb_text": "درجة واحدة",
  "complement_reason": "العنوان يحمل الأداة ونتيجتها، والمصغرة تعرض المتسلق قبل القمة بدرجة"},
 {"id": "c", "title": "خمسمئة فارس خلف جبل حصن بابليون", "thumb_text": "الخطر خلفهم",
  "complement_reason": "العنوان يصف القوة المخفية، والمصغرة تعرض ظهور الروم والخيل تنقض عليها"},
]
THUMBS = [
 {"id": "a", "file": "thumb-a.jpg", "text": ["انظر فوقك"], "source_asset": "images/I37.jpg",
  "concept": "رجل بعباءة رملية من ظهره يخرج من باب حصن شاهق مضاء بالنهار، وفوقه مباشرة جندي رومي بخوذة يصرخ ووجهه غاضب ويدفع كتلة حجر ضخمة إلى حافة الشرفة",
  "evidence": ["خطر واحد يفهم في ثانية", "مواجهة بين اثنين: من فوق ومن تحت", "نهار ساطع بعد مصغرتين داكنتين"]},
 {"id": "b", "file": "thumb-b.jpg", "text": ["درجة واحدة"], "source_asset": "images/I66.jpg",
  "concept": "محارب بعمامة صفراء من ظهره على سلم خشبي يمد يده إلى شرفة سور هائل وسيفه في يده الأخرى، وحارس رومي بخوذة يلتفت نحوه بفزع",
  "evidence": ["فعل واحد واضح", "العمامة الصفراء بؤرة اللون", "مواجهة وشيكة"]},
 {"id": "c", "file": "thumb-c.jpg", "text": ["الخطر خلفهم"], "source_asset": "images/I23.jpg",
  "concept": "وجه قائد رومي بخوذة يلتفت مذعورا في المقدمة، وخلفه سيل خيل ينحدر من وراء تل حجري في ضوء الشروق",
  "evidence": ["وجه خصم منفعل (ذات السلاسل وجرجة والخندق)", "سبب الذعر ظاهر خلفه"]},
]
TAIL = ("Keep it photoreal, matching the attached film still. Arabic letters must be correct, connected and right-to-left, "
        "bold white with a thick black outline, very large and readable on a phone screen. No other text, no logo, no episode "
        "number, no badge, no border. No woman, no blood, no crosses or religious symbols, and no Muslim face: every Muslim "
        "figure from behind. Output 1920x1080, 16:9, JPG under 2 MB.")
CHATGPT = {
 "a": "Using the attached film still images/I37.jpg, make a YouTube thumbnail, 1920x1080, 16:9. Bright daylight, low angle at the foot of a "
      "colossal Roman fortress gate of banded brick and stone. In the lower centre a man in a plain sand-coloured cloak and white turban, "
      "seen from behind, walks out under the arch. Directly above him on the parapet a Roman soldier in an iron helmet, face visible, angry "
      "and shouting, pushes a huge limestone block over the edge. Put this exact Arabic text on one line at the upper left: "
      "«انظر فوقك». " + TAIL,
 "b": "Using the attached film still images/I66.jpg, make a YouTube thumbnail, 1920x1080, 16:9. High on a gigantic fortress wall at "
      "night a lean warrior in a bright yellow turban and mail shirt, seen from behind, reaches the last rung of a rough ladder with a "
      "straight sword in one hand; above him one Roman sentry in an iron helmet turns, face visible and shocked, torch in hand. Strong "
      "amber against deep blue. Put this exact Arabic text on one line at the upper left: «درجة واحدة». " + TAIL,
 "c": "Using the attached film still images/I23.jpg, make a YouTube thumbnail, 1920x1080, 16:9. Close foreground on the right: a "
      "clean-shaven Roman officer in an iron helmet twisting round, face visible, eyes wide with panic. Behind him at sunrise a flood "
      "of Arab horsemen, tiny and in silhouette, pours down from behind a limestone hill. Put this exact Arabic text on one line at the "
      "upper left: «الخطر خلفهم». " + TAIL,
}
for t_ in THUMBS:
    t_["chatgpt_prompt"] = CHATGPT[t_["id"]]
    ASSET_ITEMS.append({"file": "thumbs/%s" % t_["file"], "size": [1920, 1080], "prompt": CHATGPT[t_["id"]]})
jw("titles.json", {"hero": "عمرو بن العاص", "pairs": TITLES})
jw("thumbs.json", {"thumbs": THUMBS})

GRADES_TXT = (
        "درجة كل خبر:\n"
        "١. خبر الصخرة فوق الباب وحيلة عمرو رضي الله عنه في الخروج: [أ] ص 84، حدّث به شيخ من أهل مصر لم يُسمَّ. ضعيف مشهور.\n"
        "٢. صعود الزبير رضي الله عنه على سور الحصن وتكبيره وطلب الصلح بعده: [أ] ص 85 و[ب] ص 211 و[ج] 4/ 108، نقله ثلاثة من أوائل المؤرخين. ثابت في كتب الفتوح.\n"
        "٣. فتح الباب من الداخل: [أ] ص 85. وأما أن أهل الحصن هم الذين فتحوه حين أحسوا به: [ج] 4/ 109 من رواية سيف بن عمر، وهي أضعف.\n"
        "٤. عدد الجيش عند خروجه، وعرض ولاية مصر على الزبير رضي الله عنه: [ب] ص 210. محتمل.\n"
        "٥. قتال الفرما وبلبيس، والخندق وحسك الحديد، وتفريق الرجال، وخيل اللخمي وراء الجبل، والمدد والأربعة الذين كل منهم مقام الألف: [أ] ص 80 إلى 84. محتمل.\n"
        "٦. رسائل المقوقس وقول رسله، وخبر عبادة بن الصامت رضي الله عنه وفرسه: [أ] ص 84 إلى 88. محتمل.\n"
        "٧. «إنما جئنا للطعن والطاعون»: [ب] ص 211 بسند منقطع. ضعيف مشهور.\n"
        "٨. بقاء الحصار سبعة أشهر: [أ] ص 86 عن الليث بن سعد رحمه الله. وبقاء السلم في دار الزبير رضي الله عنه: [أ] في خبر الخطط. محتمل.\n"
        "٩. الأمان على الأنفس والأموال والكنائس: [ج] 4/ 109، والديناران: [أ] ص 92. محتمل.\n"
        "وفي بعض هذه الحوادث خلاف في ترتيبها وتاريخها بين كتب الفتوح، ومواضع الخرائط داخل الحصن تقريبية.\n\n")
DESC = ("بين عمرو بن العاص رضي الله عنه وباب حصن بابليون خطوات، وفوق الباب رجل يحمل صخرة وينتظر مروره.\n"
        "على هذه الخريطة ترى النيل والخندق والجبل الذي اختفت وراءه الخيل، ثم الجانب الذي وضع عنده الزبير بن العوام رضي الله عنه سلمه.\n\n"
        "{CHAPTERS}\n\n" + GRADES_TXT +
        "المصادر:\n"
        "[أ] فتوح مصر والمغرب، لابن عبد الحكم رحمه الله، ص 80 إلى 93، وأخبار الخطط.\n"
        "[ب] فتوح البلدان، للبلاذري رحمه الله، ص 210 إلى 212.\n"
        "[ج] تاريخ الرسل والملوك، للطبري رحمه الله، 4/ 108 و109.\n\n"
        "روابط: https://shamela.ws/book/12221 · https://shamela.ws/book/9783\n\n"
        "رُسمت مشاهد الفيلم وخرائطه بأدوات الذكاء الاصطناعي، وهي تصوير تقريبي لا صور حقيقية، وقد حُجبت وجوه الصحابة رضي الله عنهم في كل مشهد.\n\n"
        "#حصن_بابليون #فتح_مصر #الفتوحات_الإسلامية")
AH, BL, TB = "فتوح مصر والمغرب", "فتوح البلدان", "تاريخ الرسل والملوك"
UB, UT = "https://shamela.ws/book/12221", "https://shamela.ws/book/9783"
UA = "https://github.com/OpenITI/0275AH"
def _c(text, book, page, grade, note="", vol="1"):
    return {"text": text, "book": book, "volume": vol, "page": page, "url": {AH: UA, BL: UB, TB: UT}[book], "grade": grade, "note": note}
CLAIMS = {
 "K1": _c("دخول عمرو الحصن، والرجل صاحب الصخرة، والتحذير، ورجوعه وقوله أريد أن آتيك بنفر من أصحابي", AH, "84", "ضعيف مشهور", "عن شيخ من أهل مصر لم يسم"),
 "K2": _c("إني أهب نفسي لله، والسلم من ناحية السوق، والتكبير، وهرب أهل الحصن وفتح الباب وسؤال الصلح", AH, "85", "ثابت", "أصل الصعود عند البلاذري ص 211 والطبري 4/108"),
 "K3": _c("خروج عمرو من الشام إلى مصر في ثلاثة آلاف وخمسمئة", BL, "210", "محتمل"),
 "K4": _c("قتال الفرما نحو شهر وبلبيس نحو شهر، وطلب المدد", AH, "80–81", "محتمل"),
 "K5": _c("الخندق وأبوابه وحسك الحديد، وتفريق عمرو أصحابه، وقد رأينا ما صنعت، وطواف الزبير بالخندق", AH, "83–84", "محتمل"),
 "K6": _c("اللخمي وخمسمئة فارس وراء الجبل حتى دخلوا مغار بني وائل قبل الصبح، وانهزام الروم إلى الحصن", AH, "81", "محتمل"),
 "K7": _c("هل لك في ولاية مصر، قال لا حاجة لي فيها ولكني أخرج مجاهدا وللمسلمين معاونا", BL, "210", "محتمل"),
 "K8": _c("قد أمددتك بأربعة آلاف رجل على كل ألف رجل منهم مقام الألف، ولا يغلب اثنا عشر ألفا من قلة", AH, "82–83", "محتمل"),
 "K9": _c("القتال صباحا ومساء ووضع المنجنيق", AH, "82–84", "محتمل"),
 "K10": _c("الجسر والجزيرة وخروج المقوقس وقطع الجسر", AH, "86", "محتمل"),
 "K11": _c("رسائل المقوقس وحبس الرسل يومين وليلتين، ووصفهم حال المسلمين، ولو استقبلوا الجبال لأزالوها", AH, "87–91", "محتمل"),
 "K12": _c("عبادة بن الصامت يصلي وفرسه عنده وحمله على الروم حتى دخلوا الحصن ورجوعه إلى الصلاة", AH, "84–85", "محتمل", "عن عيسى بن حماد"),
 "K13": _c("حصار سبعة أشهر", AH, "86", "محتمل", "عن الليث بن سعد"),
 "K14": _c("إنما جئنا للطعن والطاعون", BL, "211", "ضعيف مشهور", "هشام بن عروة، منقطع"),
 "K15": _c("الزبير أول من علا الحصن وسيفه مجرد، وإجازة عمر ما صنع عمرو", BL, "211–212", "محتمل"),
 "K16": _c("كتاب الأمان على الأنفس والأموال والكنائس، وفتح أهل الحصن الباب حين أحسوا بالزبير", TB, "108–109", "محتمل", "سيف بن عمر", "4"),
 "K17": _c("بقاء السلم في دار الزبير بمصر", AH, "أخبار الخطط", "محتمل"),
 "K18": _c("صعود محمد بن مسلمة معه، وسلم ثان من ناحية أخرى", AH, "86", "محتمل"),
 "K19": _c("ديناران على كل رجل ولا شيء على الشيخ الفاني ولا الصغير", AH, "92–93", "محتمل"),
}
jw("claims.json", CLAIMS)
publish = {"slug": "babilyun", "genre": "battle", "hero": "عمرو بن العاص", "topic": "حصن بابليون وفتح مصر", "theatre": "حصن بابليون بمصر",
           "publicNow": False, "reels_required": 0, "voice_tempo": 1.0,   # الصوت كما سُجّل، بلا مدّ (أمر المالك 2026-12-29)
           "thumbs": [{"bg": "I37", "l1": "انظر فوقك"}, {"bg": "I66", "l1": "درجة واحدة"}, {"bg": "I23", "l1": "الخطر خلفهم"}],
           "film": {"title": TITLES[0]["title"], "title_b": TITLES[1]["title"], "title_c": TITLES[2]["title"], "description": DESC,
                    "tags": ["حصن بابليون", "عمرو بن العاص", "الزبير بن العوام", "فتح مصر", "عبادة بن الصامت", "المقوقس", "بابليون",
                             "قصة فتح مصر", "معارك الإسلام", "الفتوحات الإسلامية"]},
           "series": "معارك كبرى في تاريخ الإسلام", "playlistId": "PLflcHRNK3nKM",
           "publishAt": "2027-01-04T17:00:00Z"}   # اقتراح: بعد ستة أيام كاملة من الهرمزان وقبل تجميد 7 يناير. الرفع خاص أولاً والعلن قرار المالك
jw("publish.json", publish)

HOLDS = 0 if MEASURED else sum(x["hold"] or 0 for s in S for x in s["blocks"])
CTA_PCT = round(100 * at("فاشترك وفعل الجرس") / RUNTIME, 1)
BRIDGE_PCT = round(100 * at("فشاهد أيضا فيلمنا عن علي") / RUNTIME, 1)
mixs = {}
for x in shots:
    f = x["file"].split(".")[0]
    k = "خرائط" if f[0] == "M" else D if f[0] == "C" else IMG[f][5]
    mixs[k] = mixs.get(k, 0) + dur(x)
mix = {k: round(100 * v / tot) for k, v in mixs.items() if v}
mix[max(mix, key=mix.get)] += 100 - sum(mix.values())
plan = json.loads((P / "film_plan.json").read_text(encoding="utf-8"))
plan.update(duration_min=round((RUNTIME + HOLDS) / 60, 1), cta_position_pct=CTA_PCT, bridge_position_pct=BRIDGE_PCT, shot_mix=mix, hero="عمرو بن العاص",
            title=TITLES[0]["title"], titles=[x["title"] for x in TITLES[1:]], thumbnail_concept=THUMBS[0]["concept"],
            description_opening=DESC.split("\n")[0])
jw("film_plan.json", plan)
print("CTA %.1f · جسر %.1f · %.1f د · %s" % (CTA_PCT, BRIDGE_PCT, plan["duration_min"], mix))

cards = [
 ("رجع إلى صاحب الحصن وقد وضعت الصخرة فوق الباب", AH, "1", "84", "ضعيف مشهور", "فمشى عمرو تحت الباب"),
 ("إنما جئنا للطعن والطاعون", BL, "1", "211", "ضعيف مشهور", "إنما جئنا للطعن والطاعون"),
 ("صعد الزبير على السلم وكبر فأجابه المسلمون", AH, "1", "85", "ثابت", "وتحامل الناس على السلم"),
]
for i, (claim, book, vol, page, grade, voice) in enumerate(cards):
    ref = ("%s %s/%s" % (bare(book), vol, page)) if page[0].isdigit() else bare(book)
    ASSET_ITEMS.append({"file": "cards/c%d.png" % (i + 1), "size": [1536, 512], "prompt": CARD_PANEL + (
        ". Inside, right-aligned: first line in cream Naskh «%s»; second line in bold gold Kufi «%s»; on the left a small "
        "pill tag in %s with white text «%s»" % (bare(claim), ref, "dark green" if grade == "ثابت" else "muted amber", grade))})
jw("asset_items.json", ASSET_ITEMS)
fp = {"runtime_s": RUNTIME, "kind": "battle",
      "source_cards": [{"at_s": at(v), "dur_s": 3, "claim": c, "book": bk, "volume": vo, "page": pg, "grade": g,
                        "voice": v, "asset": "cards/c%d.png" % (i + 1)} for i, (c, bk, vo, pg, g, v) in enumerate(cards)],
      "weak_reports_kept": ["رجع إلى صاحب الحصن وقد وضعت الصخرة فوق الباب", "إنما جئنا للطعن والطاعون"],
      "early_visual": [{"at_s": at("قبل ذلك بأشهر"), "dur_s": 5, "kind": "خريطة"}, {"at_s": at("سفن النيل"), "dur_s": 4, "kind": "خريطة"}],
      "comparisons": [{"at_s": at("أما أنهم فتحوا الباب"), "dur_s": 6, "reports": CMP_TEXT["C01"][0], "preferred": "الأشهر",
                       "why": "رواية ابن عبد الحكم أشهر، والأخرى من طريق سيف بن عمر", "asset": "cards/cmp_C01.png"}],
      "myth_segment": None,
      "maps": [{"at_s": at(v), "dur_s": 5, "battle": "حصن بابليون", "movement": m, "asset": "images/%s.jpg" % k} for k, v, m in (
          ("M01", "قبل ذلك بأشهر", "مسير الجيش من الشام إلى الحصن"), ("M02", "سفن النيل", "الحصن بين النيل والخندق"),
          ("M03", "وخلف هذا الحصن", "طريق الإسكندرية"), ("M04", "ساروا من وراء الجبل", "التفاف الخيل وراء الجبل"),
          ("M05", "فما لبث أن ركب", "الطواف بالخندق"), ("M06", "وراء الحصن جسر", "الجسر إلى الجزيرة"),
          ("M07", "من ناحية السوق", "موضع السلم"), ("M08", "سبعة أشهر أمام السور", "السلم ثم الباب من الداخل"),
          ("M09", "وانفتح الطريق", "الطريق إلى الإسكندرية"))]}
jw("fingerprint.json", fp)

if (HERE / "cues.py").exists():
    exec((HERE / "cues.py").read_text(encoding="utf-8"))
jw("rights.json", {
    "music": "none",
    "images": [{"file": "images/*", "license": "generated-by-us", "tool": "كوديكس بأمر من المصنع"}],
    "clips": [{"file": "clips/*", "license": "generated-by-us", "tool": "تحريك جروك المدفوع وحركة العمق البرمجية"}],
    "maps": [{"file": k, "license": "generated-by-us", "tool": v["tool"]} for k, v in routed.items()],
    "voices": [{"file": "audio/*", "license": "generated-by-us", "tool": "gemini-3.8-flash-tts بصوت Charon"}],
    "sfx": [{"file": "assets/sfx/*", "license": "cc0", "source": "https://freesound.org",
             "note": "كل ملف برابطه في assets/sfx/LICENSES.md، والمركّب بأداة المصنع"}],
    "fonts": [],
})
_LANG = ("Language: clear classical Arabic (fusha), every case ending exactly as voweled.\n"
         "Read ONLY the transcript below. Do not read these notes aloud.")
_HEAD = "# AUDIO PROFILE: an Arabic historical documentary narrator with a deep, mature, commanding voice.\n"
STYLES = {
    "gate": _HEAD + "## THE SCENE: a general walks alone through his enemy's gate while a man above it holds a rock over his head.\n"
             "### DIRECTOR'S NOTES\nStyle: deep, grave and restrained; quiet menace, never theatrical.\n"
             "Pace: measured and unhurried, with a real pause at every ellipsis and before each reply.\n" + _LANG,
    "siege": _HEAD + "## THE SCENE: a small army before a vast river fortress, month after month.\n"
             "### DIRECTOR'S NOTES\nStyle: deep, grave and epic, controlled power that rises with the charge, never shouting.\n"
             "Pace: measured, tightening slightly in the fighting, with pauses before each turn.\n" + _LANG,
    "climb": _HEAD + "## THE SCENE: one man climbs a ladder in the dark, his sword drawn, an army holding its breath below.\n"
               "### DIRECTOR'S NOTES\nStyle: low, grave and close, then full and majestic when he reaches the top, no whispering.\n"
               "Pace: slow and suspended on the ladder, long pauses at every ellipsis.\n" + _LANG,
}
_ST = {"الصخرة فوق الباب": "gate", "تحت الصخرة": "gate", "أسارى في أيدينا": "gate", "أهب نفسي لله": "climb", "السلم": "climb"}
_bs = {x["id"]: _ST.get(s["title"], "siege") for s in S for x in s["blocks"] if not x["hold"]}
jw("casting.json", {
    "series": "babilyun",
    "narrator": {"voice": "Charon", "style": "siege", "styles": STYLES,
                 "reason": "الصوت الرسمي المقفول للقناة (ops/locks.json). مهيب ثقيل عند الباب، مكتوم على السلم، يعلو عند التكبير بلا صراخ."},
    "characters": {}, "blocks": {}, "block_styles": _bs,
    "samples": {"status": "agent-chosen", "notes": "لا متكلم مستقل: كل الأقوال يرويها الراوي بصيغة الحكاية، ولا يُمثَّل صوت صحابي، ولا صوت امرأة."},
})
for _c in (["md"], ["apply"]):
    _r = _sp.run([sys.executable, str(HERE.parents[2] / "tools" / "casting.py"), _c[0], str(P)], capture_output=True, text=True)
    print(_r.stdout.strip() or _r.stderr.strip())
    if _r.returncode:
        raise SystemExit("⛔ casting " + _c[0])
