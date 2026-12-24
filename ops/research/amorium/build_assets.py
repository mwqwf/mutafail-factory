# -*- coding: utf-8 -*-
# يُنفَّذ من build.py بعد بناء الكتل (يرث S وblocks وsections وjw وat وwords وSEC وRUNTIME وP وHERE).
# الصور: دليل أسلوب واحد، وأوامر بعد lint، وشروط قبول لكل صورة. التحريك: ثلاثة أرباع الزمن على الأقل حيّ بجروك.

THEO = "the Byzantine emperor Theophilos"
YATIS = "the Byzantine commander Aetios of Amorium"
bible = {
    "look": "cinematic historical documentary still, photoreal, palette of cold slate stone, ash grey and smoke blue with one "
            "restrained accent of ember orange from fire and lamps, soft 35mm film grain, gentle halation, high dynamic range, "
            "crisp micro-detail, native 16:9 composition",
    "motif": "the same section of Amorium's wall between two towers: a smooth new stone face over loose rubble fill; it opens "
             "as an intact wall and closes as a breach",
    "era": "9th-century Abbasid frontier and Byzantine Anatolia (838 CE): massive ashlar city walls with square and round "
           "towers and crenellations, a wide dry moat, timber mangonels (traction trebuchets) worked by rope crews, "
           "wheeled timber siege sheds, Abbasid cavalry in lamellar and mail with conical helmets and turbans, straight "
           "swords, round shields, Byzantine soldiers in scale armour with round shields and plain banners, frontier "
           "fortress towns of stone and mudbrick, Samarra palace courtyards of fired brick and stucco, oil lamps, "
           "leather water skins, bound codices with blank closed covers",
    "figures": "every Muslim figure seen from behind, in silhouette or at distance, faces never visible",
    "avoid": "no crosses or icons on banners, shields or buildings, no religious inscriptions or Quranic text, no blood "
             "or gore, no domes, no minarets, no stirrups, no curved scimitars, no gunpowder, no modern objects, no "
             "fantasy armour, an all-male scene",
}
jw("style_bible.json", bible)

# المعرّف: (الموضوع، الحجم، الزاوية، الضوء، الوجه المأذون)
IMG = {
 "I01": ("A frontier fortress town at night with its timber gate smashed open, smoke drifting over an empty street, "
         "embers glowing, no person visible", "wide", "low", "night", None),
 "I02": ("Many footprints and hoofprints pressed into wet mud leading away from a smashed town gate toward distant "
         "Byzantine horsemen seen at distance under rain", "wide", "high", "dawn", None),
 "I03": ("An empty carved throne-like seat on a raised dais in a dim brick palace hall of Samarra, an oil lamp "
         "flickering, a heavy curtain moving, no person visible", "medium", "eye", "interior", None),
 "I04": ("Torches flaring along a long palace colonnade at night, guards seen from behind running toward the gates, "
         "cloaks flying", "wide", "eye", "night", None),
 "I05": ("A vast Abbasid army seen at distance marching across a high Anatolian plateau toward a walled city on the "
         "horizon, banners and dust", "wide", "aerial", "golden", None),
 "I06": ("An old storyteller seen from behind under a lantern in a crowded market courtyard, listeners seen from "
         "behind, sparks of a brazier", "medium", "over", "night", None),
 "I07": ("A tall stack of closed leather-bound codices on a scholar's low table, one lamp, dust floating, no writing "
         "visible", "detail", "eye", "interior", None),
 "I08": ("A vertical cut through earth showing distinct layered strata, a trowel and brush resting on the top layer, a "
         "single beam of light", "detail", "high", "interior", None),
 "I09": ("A narrow stone stairway descending into darkness beneath a library floor, an oil lamp on the first step",
         "medium", "high", "interior", None),
 "I10": ("A large closed codex with worn leather covers and brass corners on a reading stand, lamp light, no writing "
         "visible", "detail", "eye", "interior", None),
 "I11": ("A smashed frontier town gate at dusk, a torn silk tassel snagged on a splintered beam, smoke beyond, no "
         "person visible", "detail", "eye", "golden", None),
 "I12": ("Two closed codices side by side on a desk, one older and darker, the other newer, an oil lamp between them, "
         "no writing visible", "detail", "eye", "interior", None),
 "I13": ("%s in gilded scale armour on a white horse at the head of a Byzantine column descending a mountain pass, "
         "plain red banners, no symbols" % THEO, "medium", "low", "day", THEO),
 "I14": ("A rebel's mountain stronghold on a crag in snowy Azerbaijani mountains, a horseman seen at distance riding "
         "out with a sealed leather message case", "wide", "low", "dawn", None),
 "I15": ("An almost empty palace gate of Samarra at dusk, only two guards seen from behind, long shadows", "wide", "eye",
         "golden", None),
 "I17": ("Byzantine cavalry seen at distance riding out of a burning frontier town, dark smoke filling the sky, no "
         "bodies", "wide", "high", "golden", None),
 "I18": ("Byzantine horsemen seen at distance driving bound captives seen from behind, all men, along a stony "
         "riverbank road away from a smoking fortress", "wide", "high", "day", None),
 "I19": ("A long line of captives seen from behind at distance walking into mountain mist, Byzantine riders flanking "
         "them", "wide", "eye", "dawn", None),
 "I20": ("A magnifying lens of polished rock crystal resting on a closed codex, lamp light refracting through it, no "
         "writing visible", "detail", "eye", "interior", None),
 "I21": ("A horse already saddled in a palace courtyard at night, a leather travel bag and an iron hobble tied behind "
         "the saddle, a rider seen from behind mounting", "medium", "over", "night", None),
 "I22": ("A grand audience hall with rows of turbaned witnesses seen from behind, a judge's low desk with a blank deed "
         "and seal, lamps", "wide", "over", "interior", None),
 "I23": ("A vast army camp of tents pitched along the west bank of the Tigris at dawn, horses watering, soldiers seen at "
         "distance", "wide", "high", "dawn", None),
 "I26": ("A single codex lying open-faced down under a shaft of light in a dusty archive, no writing visible", "detail",
         "high", "interior", None),
 "I27": ("An empty doorway of a burned house in a frontier town, ash on the threshold, a wind-blown cloth caught on "
         "the door frame, no person visible", "medium", "eye", "dawn", None),
 "I28": ("A messenger seen from behind kneeling before a curtained dais in a lamplit palace hall, the curtain closed",
         "medium", "over", "interior", None),
 "I29": ("Two lamps on a shelf, one bright and one nearly out, between them a row of closed codices growing newer from "
         "left to right, no writing visible", "detail", "eye", "interior", None),
 "I30": ("The stone stairway descending deeper underground, the lamp light now faint on worn steps", "medium", "high",
         "interior", None),
 "I31": ("An old unrolled blank parchment with a dry reed pen beside it, morning light, no writing visible", "detail",
         "eye", "dawn", None),
 "I32": ("A rider seen from behind galloping through the gate of Samarra at night carrying a torch, guards seen from "
         "behind raising the alarm", "wide", "low", "night", None),
 "I33": ("A brass balance scale on a desk with two closed codices, one on each pan, perfectly level, lamp light",
         "detail", "eye", "interior", None),
 "I34": ("The walls of Amorium seen for the first time across a high plateau, square towers stretching to both sides, "
         "storm clouds above", "wide", "eye", "day", None),
 "I35": ("Close on the massive ashlar wall and tower of Amorium, crenellations, Byzantine guards seen at distance "
         "on the walkway", "medium", "low", "day", None),
 "I36": ("Long caravans of mules and camels seen at distance carrying leather water tanks, skins, timber beams and "
         "weapons through a mountain pass", "wide", "high", "golden", None),
 "I37": ("A commander seen from behind on horseback riding slowly along the moat of Amorium, his officers seen from "
         "behind pointing at towers", "wide", "over", "day", None),
 "I38": ("The wide dry moat and towering walls of Amorium at dusk, a single crow on a crenel", "wide", "low", "golden",
         None),
 "I39": ("A thin bearded man seen from behind in worn captive's clothes walking toward a large command tent, guards "
         "seen from behind escorting him", "medium", "over", "day", None),
 "I40": ("Close on one section of Amorium's wall where the new stone facing is slightly lighter than the old stones "
         "around it", "detail", "eye", "day", None),
 "I41": ("A violent flash flood torrent smashing into the base of a stone city wall at night, the wall section "
         "collapsing into the water", "wide", "low", "night", None),
 "I42": ("A Byzantine provincial governor seen from behind at a window looking at a collapsed gap in the city wall, "
         "unmoved, a sealed imperial letter on the sill", "medium", "over", "day", None),
 "I43": ("Masons seen from behind laying smooth dressed stones one by one on the outer surface of a wall gap, scaffolding",
         "medium", "over", "day", None),
 "I44": ("Cutaway view of a wall section: a smooth new stone facing in front, loose rubble and earth fill behind it, "
         "crenellations restored on top", "medium", "eye", "day", None),
 "I45": ("A large command tent pitched directly in front of one wall section, crews seen from behind raising timber "
         "mangonels toward it", "wide", "over", "day", None),
 "I46": ("Huge timber beams hung side by side on ropes down the outer surface of the wall, padded with saddle blankets, a "
         "stone ball shattering against them", "medium", "low", "day", None),
 "I47": ("A long crack splitting across the smooth stone facing of the wall, dust bursting from the joints", "detail",
         "low", "day", None),
 "I48": ("A sealed letter being slipped into a leather pouch by a gloved hand in a dark tower room lit by one lamp",
         "detail", "eye", "night", None),
 "I49": ("Two men seen from behind climbing out of the dry moat at night, caught by Abbasid sentries seen from behind "
         "with torches", "medium", "over", "night", None),
 "I50": ("A heavy city gate seen from inside at night, bars about to be lifted, armed horsemen seen from behind waiting "
         "in the dark", "medium", "over", "night", None),
 "I51": ("Abbasid horsemen seen from behind sitting armed on their horses in the dark all night, breath visible, ranks "
         "facing the wall", "wide", "over", "night", None),
 "I52": ("A sleeping army camp at night suddenly lit by a huge cloud of dust rising from the dark city wall, soldiers "
         "seen from behind turning", "wide", "eye", "night", None),
 "I53": ("Horsemen seen from behind snatching up weapons and mounting in a torchlit camp, horses rearing", "medium",
         "low", "night", None),
 "I54": ("A rider seen from behind galloping between tents carrying a torch, soldiers seen from behind lowering their "
         "spears", "medium", "over", "night", None),
 "I55": ("Dawn reveals a wide breach between two towers of the wall, rubble fill spilled out from behind the fallen "
         "stone face", "wide", "low", "dawn", None),
 "I56": ("The wide dry moat in front of the breach, deep and steep, the army seen from behind waiting on the near edge",
         "wide", "over", "dawn", None),
 "I57": ("Large flocks of sheep driven along with an army on the march across a plateau, soldiers seen at distance",
         "wide", "high", "golden", None),
 "I58": ("Soldiers seen from behind around campfires filling sheepskins with earth and tying them shut, rows of filled "
         "skins", "medium", "over", "golden", None),
 "I59": ("Earth-filled sheepskins being thrown down into the dry moat by men seen from behind under the wall", "wide",
         "high", "day", None),
 "I60": ("Stones falling from the wall onto a mound of sheepskins in the moat, men seen from behind shovelling earth on "
         "top to level it", "medium", "high", "day", None),
 "I61": ("A large wheeled timber siege shed stuck halfway across the moat, tilted on the uneven skins, stones bouncing "
         "off its roof", "wide", "low", "day", None),
 "I62": ("The breach in the wall seen straight on, rubble ramp leading up into the city, smoke behind", "wide", "low",
         "day", None),
 "I63": ("Abbasid soldiers seen from behind storming up the rubble ramp of the breach with shields raised, arrows "
         "flying", "wide", "over", "day", None),
 "I64": ("A row of great mangonels side by side hurling stones at the breach, rope crews seen from behind pulling",
         "wide", "eye", "day", None),
 "I65": ("Byzantine defenders seen at distance falling back from the widening breach, dust and smoke", "wide", "high",
         "day", None),
 "I66": ("A Byzantine officer in scale armour shouting from the breach toward towers where his comrades stand without "
         "moving, seen from below", "medium", "low", "day", None),
 "I67": ("Abbasid cavalry seen from behind pouring through the breach into the streets of Amorium, banners", "wide",
         "over", "golden", None),
 "I68": ("A tall isolated tower of Amorium rising above the smoke, a few Byzantine soldiers at its top", "wide", "low",
         "golden", None),
 "I69": ("%s in a helmet standing among his last guards at the top of a tower, grim and exhausted" % YATIS, "medium", "low",
         "golden", YATIS),
 "I70": ("A long wooden siege ladder placed against the tower, a rider seen from behind on horseback watching from below",
         "wide", "low", "golden", None),
 "I71": ("%s lifting his sword belt off his neck and handing the sword down, defeated" % YATIS, "medium", "low",
         "golden", YATIS),
 "I72": ("Smoke rising over the captured city of Amorium at sunset, Abbasid banners on the walls seen at distance",
         "wide", "aerial", "golden", None),
 "I73": ("The stone stairway ends at a single small wooden chest in lamplight, deep underground", "medium", "high",
         "interior", None),
 "I74": ("A poet seen from behind standing in a lamplit Abbasid hall before a seated crowd seen from behind, one arm "
         "raised as he recites", "wide", "over", "interior", None),
 "I75": ("A reed pen and an ink pot on a blank folded paper sheet in candle light, no writing visible", "detail", "eye",
         "interior", None),
 "I76": ("The ruined gate of the frontier town of Zibatra at dawn, a cold wind lifting ash, no person visible", "wide",
         "eye", "dawn", None),
 "I77": ("A wide empty frontier valley with a ruined fortress town at its center, a single hawk circling", "wide",
         "aerial", "dawn", None),
 "I78": ("A straight sword lying on top of a closed codex on a dark wooden table, a beam of light along its blade",
         "detail", "eye", "interior", None),
 "I79": ("An astrolabe and star charts left on a rooftop observatory at night under a sky full of stars, no person "
         "visible", "medium", "low", "night", None),
 "I81": ("An empty raised seat in the dim palace hall with dust in the air, the curtain now torn open, morning light",
         "medium", "eye", "dawn", None),
 "I82": ("A long army column seen at distance crossing a mountain pass in early autumn, the walled city far ahead",
         "wide", "aerial", "golden", None),
 "I84": ("A group of Byzantine prisoners seen from behind sitting on the ground by a salt flat at dawn, old healed scars on "
         "their bare forearms, Abbasid guards seen at distance", "medium", "over", "dawn", None),
 "I85": ("An Abbasid officer seen from behind questioning a Byzantine prisoner seen from behind beside a campfire",
         "medium", "over", "dawn", None),
 "I86": ("A large Byzantine army camp on the bank of a broad river in Anatolia, tents and plain red banners, soldiers seen "
         "at distance waiting", "wide", "high", "day", None),
 "I87": ("A huge dust cloud rising behind distant hills as an unseen army approaches, a Byzantine scout seen from behind "
         "on a ridge", "wide", "eye", "golden", None),
 "I88": ("Byzantine heavy cavalry seen from behind charging at dawn into enemy infantry ranks in a misty valley",
         "wide", "low", "dawn", None),
 "I89": ("Abbasid horse archers and lancers seen from behind wheeling back into a chaotic cavalry melee at noon, dust "
         "everywhere", "wide", "eye", "day", None),
 "I90": ("An abandoned Byzantine river camp, collapsed tents and scattered baggage, no person visible, evening",
         "wide", "high", "golden", None),
 "I91": ("%s sealing urgent dispatches by lamp light in a small field tent, exhausted and grim" % THEO, "medium", "eye",
         "night", THEO),
 "I92": ("The empty walled town of Ankara on its hill at dawn, open gates, deserted streets, no person visible", "wide",
         "aerial", "dawn", None),
 "I83": ("The breach in Amorium's wall in evening light, the fallen smooth facing stones on the ground and the rubble fill "
         "exposed behind", "wide", "eye", "golden", None),
}
MAPS = {
 "M01": "Byzantine raid route from Cappadocia across the frontier to Zibatra and Malatya, the frontier line highlighted",
 "M02": "Abbasid route from Samarra west of the Tigris to Tarsus, the passes, Ankara and Amorium, arrows revealed in order",
}
CARDS = {
 "C01": "excavation timeline card: four strata labelled by century (about 400, 200, under 100 years after, same year), "
        "the second stratum lighting up",
 "C02": "excavation timeline card: all four strata with a short verdict label on each",
}

# ── الخرائط الحيّة: الإحداثيات في إطار 1920×1080 (battlemap) بإسقاطٍ مستطيل: خط الطول 28–45 شرقاً، والعرض 33–41 شمالاً
# ⭐ معايرة كلّ خريطةٍ بمعالمها (2026-12-19): كوديكس لم يرسم القاعدتين بالإسقاط المطلوب (طول 28–45، عرض 33–41)، ولكلٍّ
#    تأطيرٌ مختلف، فرسم الأسهم على النقاط النظرية فوقعت في غير مواضعها (غارة زبطرة على ساحل البحر الأسود، وأنقرة عند سينوب).
#    ⇒ المواضع تُحسب لكلّ قاعدة بانحدارٍ خطّيٍّ على معالمها الظاهرة (بحيرة طوز، بحيرة وان، خليج الإسكندرونة، رأس سينوب،
#    البوسفور، قبرص)، والبواقي نحو 20 نقطة في إطار 1920×1080.
CAL = {"M01": (91.49, -2256.21, -130.04, 5578.22), "M02": (96.71, -2487.42, -117.92, 5021.01)}
def xy(lon, lat, m="M02"):
    ax, bx, ay, by = CAL[m]
    return [round(ax * lon + bx), round(ay * lat + by)]
GEO = {"عمورية": (31.30, 39.02), "أنقرة": (32.85, 39.93), "طرسوس": (34.90, 36.92), "الدروب": (34.77, 37.28),
       "سامراء": (43.87, 34.20), "الرقة": (39.00, 35.95), "قيسارية": (35.49, 38.72), "زبطرة": (38.00, 38.40),
       "ملطية": (38.31, 38.35)}
P1 = {k: xy(*v, m="M01") for k, v in GEO.items()}
P2 = {k: xy(*v, m="M02") for k, v in GEO.items()}
PLACES = P2
MAP_BASE = ("Top-down antique documentary terrain map, equirectangular, covering exactly longitude 28 to 45 east and latitude "
            "33 to 41 north: Anatolia, the Taurus mountains, the north-east corner of the Mediterranean in the south-west, the "
            "Euphrates and Tigris rivers in the south-east. Muted parchment, ochre and slate tones, soft relief shading, dark "
            "vignette at the edges. No text, no letters, no labels, no symbols, no city icons, no borders, no people, no flags. No text, no letters, no captions, no watermark.")
def route(name, pts, colour):
    return ("Transparent PNG layer the exact size of images/%s (1920x1080 after resizing): one bold hand-drawn campaign arrow "
            "in %s with a soft dark outline, passing through these pixel points in order %s and ending in a clear arrow head at "
            "the last point; nothing else on the layer, fully transparent elsewhere. Draw it over the map image so it follows "
            "the real places, then export the arrow alone. No text, no letters, no captions, no watermark." % (name, colour, " → ".join("(%d,%d)" % tuple(p) for p in pts)))
MAP_SPEC = {
 "M01": {"engine": "remotion", "focus": P1["زبطرة"], "tilt": 24, "zoom": [1.05, 1.22],
         "layers": [{"file": "map/M01_frontier.png", "kind": "line"},
                    {"file": "map/M01_raid.png", "kind": "arrow", "tail": P1["قيسارية"], "word": "فزحف", "dur": 1.8}],
         "labels": [{"text": "زبطرة", "x": P1["زبطرة"][0] - 40, "y": P1["زبطرة"][1] - 60, "word": "زبطرة"},
                    {"text": "ملطية", "x": P1["ملطية"][0] + 90, "y": P1["ملطية"][1] + 40}]},
 "M02": {"engine": "remotion", "focus": PLACES["عمورية"], "tilt": 24, "zoom": [1.05, 1.18],
         "layers": [{"file": "map/M02_a1.png", "kind": "arrow", "tail": PLACES["سامراء"], "word": "ولم", "dur": 1.2},
                    {"file": "map/M02_a2.png", "kind": "arrow", "tail": PLACES["طرسوس"], "word": "ينزل", "dur": 1.2},
                    {"file": "map/M02_a3.png", "kind": "arrow", "tail": PLACES["أنقرة"], "word": "عمورية", "dur": 1.2}],
         "labels": [{"text": n, "x": PLACES[n][0], "y": PLACES[n][1] - 50} for n in ("سامراء", "طرسوس", "أنقرة", "عمورية")]},
}
ASSET_ITEMS = [
 {"file": "images/M01.jpg", "size": [3344, 1882], "prompt": MAP_BASE},
 {"file": "images/M02.jpg", "size": [3344, 1882], "prompt": MAP_BASE},
 {"file": "map/M01_frontier.png", "size": [1920, 1080], "prompt": route("M01.jpg", [xy(34.6, 36.9, "M01"), xy(36.2, 37.5, "M01"), xy(37.4, 38.0, "M01"), xy(38.6, 38.8, "M01")], "a thin dashed pale gold line (the frontier), not an arrow, no head")},
 {"file": "map/M01_raid.png", "size": [1920, 1080], "prompt": route("M01.jpg", [P1["قيسارية"], P1["زبطرة"]], "deep crimson")},
 {"file": "map/M02_a1.png", "size": [1920, 1080], "prompt": route("M02.jpg", [PLACES["سامراء"], PLACES["الرقة"], PLACES["طرسوس"]], "warm gold")},
 {"file": "map/M02_a2.png", "size": [1920, 1080], "prompt": route("M02.jpg", [PLACES["طرسوس"], PLACES["الدروب"], PLACES["أنقرة"]], "warm gold")},
 {"file": "map/M02_a3.png", "size": [1920, 1080], "prompt": route("M02.jpg", [PLACES["أنقرة"], PLACES["عمورية"]], "warm gold")},
]
import re as _re
bare = lambda t: _re.sub("[\u064b-\u0652\u0670\u0640]", "", t)
CARD_PANEL = ("PNG with a REAL transparent background (alpha channel), no checkerboard: a dark charcoal, slightly translucent "
              "rounded panel with a thin gold border. Write the Arabic text EXACTLY as given, letter by letter, correctly joined, "
              "right-to-left, without diacritics, adding no other words, letters, logos or watermark; crisp and fully legible")
CMP_TEXT = {
 "C01": (["امرأة هاشمية أسيرة، يجيبها على سريره", "امرأة من السبي، بلغه قولها"], "الأقدم"),
 "C02": (["الصيحة: محتملة", "الجواب من السرير والخروج من الساعة: مرجوح", "النفير والحملة والفتح: ثابت"], None),
}
for k, (rows, best) in CMP_TEXT.items():
    ASSET_ITEMS.append({"file": "cards/cmp_%s.png" % k, "size": [1536, 768], "prompt": CARD_PANEL + (
        ". Inside, %d stacked right-aligned rows of bold white Kufi text, each row on its own darker strip: %s%s" % (
            len(rows), "، ".join("«%s»" % bare(r) for r in rows),
            (". A small gold tag «%s» beside the second row" % best) if best else ""))})
for k, lit in (("C01", True), ("C02", False)):
    ASSET_ITEMS.append({"file": "images/%s.jpg" % k, "size": [3344, 1882], "prompt": (
        "A dark cinematic cross-section of four stacked earth strata, like an archaeological excavation wall, seen straight "
        "on, warm torch light, each stratum a different soil colour and texture. %s No people, no tools, no bones. "
        "No text, no letters, no captions, no watermark." % (
            "The second stratum from the top glows softly in gold, the others dim." if lit else "All four strata evenly lit."))})

sl = []
for k, (subj, size, angle, light, face) in IMG.items():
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
for e in sl:
    face = e.get("permitted_visible_subject")
    pr = compose(e, BB)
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

CLIP_REJECTED = {"S055", "S098"}   # yarmouk-media/amorium/clips_rejected/reasons.json
# اللقطات: لقطة لكل كتلة. الحيّ (جروك) افتراضي لكل صورة؛ kb3d («مدار») للتفاصيل الساكنة التي يجيدها التحريك البرمجي.
MOVES = ["dolly_in", "pan_right", "dolly_out", "pan_left", "tilt_up", "orbit_left"]
base = lambda i: i if i in IMG or i in MAPS or i in CARDS else i.rstrip("bc")
VP = ("slow cinematic camera move with natural motion: smoke, dust, banners, cloth, fire and horses moving; steady camera, "
      "no shake, no morphing, faces unchanged, no new people appearing")
EMOTION = {"الصيحة": "tension", "الأسيرة الهاشمية": "revelation", "سطر واحد بعدها": "reflection",
           "امرأة من السبي": "revelation", "أقل من قرن": "journey", "شهادة من الجانب الآخر": "revelation",
           "الوجه الأملس": "tension", "الوجبة": "action", "جلود الغنم": "action", "النزول من البرج": "aftermath",
           "صوت زبطري": "awe"}
CAMERA = {"dolly_in": "a slow, steady push-in", "dolly_out": "a slow pull-back", "crane_up": "a gentle crane up",
          "truck_l": "a slow lateral track to the left", "truck_r": "a slow lateral track to the right",
          "reveal": "a slow reveal drifting past the foreground", "push_tilt": "a push-in with a slight upward tilt"}
PACE = {"action": "brisk and energetic", "tension": "taut and deliberate", "awe": "grand and unhurried",
        "reflection": "quiet and slow", "revelation": "slow and suspenseful", "journey": "steady",
        "aftermath": "heavy and still", "grief": "very slow"}
ELEMENTS = [("smoke", "smoke drifting and curling"), ("ember", "embers rising and glowing"), ("fire", "flames flickering"),
            ("torch", "torch flames flickering"), ("lamp", "the lamp flame trembling"), ("candle", "the candle flame trembling"),
            ("rain", "rain falling and running down the surfaces"), ("mud", "water rippling in the mud"),
            ("dust", "dust swirling in the light"), ("sand", "sand drifting in the wind"), ("banner", "banners stirring in the wind"),
            ("cloth", "cloth moving in the wind"), ("tent", "tent fabric breathing in the wind"), ("river", "the river flowing"),
            ("water", "water moving gently"), ("horse", "horses shifting and breathing"), ("cloud", "clouds sliding across the sky"),
            ("rope", "ropes swaying"), ("page", "a page edge lifting slightly"), ("ink", "ink glistening"),
            ("stone", "fine grit trickling from the stones"), ("wall", "dust sifting from the wall"), ("mist", "mist rolling"),
            ("night", "starlight and shadows shifting faintly"), ("gate", "the broken gate creaking slightly")]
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

STRONG = ("smoke", "ember", "fire", "flame", "torch", "rain", "horse", "rider", "banner", "cloth", "tent", "river", "water",
          "dust", "sand", "mist", "cloud", "march", "crowd", "soldier", "wind", "lamp", "candle", "storm", "collapse")
moving = lambda subj: any(k in subj.lower() for k in STRONG)
shots, seen, tg = [], {}, 0.0
for s in S:
    for x in s["blocks"]:
        img = base(x["img"])
        seen[img] = seen.get(img, 0) + 1
        sh = {"id": "S%03d" % (len(shots) + 1), "file": img, "emotion": EMOTION[s["title"]]}
        if x["hold"]:
            sh.update(blocks=[], hold=x["hold"])
        else:
            sh["blocks"] = [x["id"]]
        if img.startswith("M"):
            sh.update(kind="map", file=img + ".jpg", map=MAP_SPEC[img], emotion="map")
        elif img.startswith("C"):
            sh["kind"] = "compare"
        elif sh["id"] in CLIP_REJECTED:
            sh["kind"] = "kb3d"   # رُفض مقطع جروك بالعين (جانب وجه مسلم، 2026-12-20) ⇒ حركة عمق لا لقطة حيّة بلا مقطع
        elif IMG[img][1] == "detail" and seen[img] == 1 and tg >= 60.0:
            sh["kind"] = "kb3d"   # تفصيلة ساكنة: حركة عمق برمجية تكفيها
        elif tg >= 30.0 and EMOTION[s["title"]] != "action" and not moving(IMG[img][0]):
            sh["kind"] = "kb3d"   # أمر المالك 2026-12-19: ما يحرّكه «مدار» بكفاءة (عمارة ساكنة، وثيقة، تفصيلة بلا عنصرٍ متحرّك) لا يُدفع فيه
        else:
            sh.update(kind="live", clip=sh["id"])
        shots.append(sh)
        tg += x["hold"] or words(x["text"]) * 0.46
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
seen_live = {}
for sh in shots:
    if sh.get("kind") == "live":
        allowed = _mp.EMOTIONS[sh["emotion"]][0]
        nth = seen_live[sh["file"]] = seen_live.get(sh["file"], -1) + 1   # الصورة المكرّرة تُحرَّك بحركةٍ أخرى في كل ظهور
        cam = allowed[(int(sh["id"][1:]) + nth) % len(allowed)]
        sh["video_prompt"] = motion_prompt(IMG[sh["file"]][0], cam, sh.get("emotion"))
jw("shots.json", shots)

dur = lambda sh: sum(words(b_["text"]) for b_ in blocks if b_["id"] in sh["blocks"]) * SEC or sh.get("hold", 0)
tot = sum(dur(x) for x in shots)
live = sum(dur(x) for x in shots if x["kind"] == "live")
print("التحريك: حيّ بجروك %.0f٪ من الزمن · %d مقطعاً" % (100 * live / tot, sum(x["kind"] == "live" for x in shots)))

# ── العناوين والمصغرات ─────────────────────────────────────────
TITLES = [
 {"id": "a", "title": "في عمورية تتبعنا صيحة وا معتصماه أربعة قرون",
  "thumb_text": "من نادى؟",
  "complement_reason": "العنوان يسأل عن الصيحة والمصادر، والمصغرة تعرض بوابة زبطرة المحطمة الخالية بسؤال واحد"},
 {"id": "b", "title": "سور عمورية بوجه مزيف وحشو فتحه المعتصم",
  "thumb_text": "ما خلف الحجر",
  "complement_reason": "العنوان يحكي السقوط، والمصغرة تكشف سر السور: وجه حجري أملس وحشو خلفه"},
 {"id": "c", "title": "وا معتصماه من أسيرة بلا اسم إلى هاشمية",
  "thumb_text": "من أشعلها؟",
  "complement_reason": "العنوان يعد بالتتبع عبر الكتب، والمصغرة تقابل الكتاب الأحدث بالخراب الأقدم"},
]
THUMBS = [
 {"id": "a", "file": "thumb-a.jpg", "text": ["من نادى؟"], "source_asset": "images/I01.jpg",
  "concept": "بوابة حصن ثغري محطمة ليلاً، شارع خالٍ ودخان وجمر برتقالي، ونصّ السؤال كبيراً أبيض",
  "evidence": ["سؤال فضول في الواجهة (ذات السلاسل)", "مشهد واحد واضح بفعل واحد", "كلمتان"]},
 {"id": "b", "file": "thumb-b.jpg", "text": ["ما خلف", "الحجر"], "source_asset": "images/I44.jpg",
  "concept": "مقطع في سور عمورية: وجه حجري أملس في الأمام وحشو تراب وحجارة مكشوف خلفه، وحجر منجنيق يرتطم به، نهار ساطع عالي التباين",
  "evidence": ["سرّ بصري لا يُرى في أي فيلم سابق", "إضاءة نهارية عالية التباين", "ثلاث كلمات تكمل العنوان ولا تكرره"]},
 {"id": "c", "file": "thumb-c.jpg", "text": ["من أشعلها؟"], "source_asset": "images/I13.jpg",
  "concept": "توفيل ملك الروم بوجه ظاهر على فرس أبيض يقود جيشه نزولاً من ممر جبلي، رايات حمراء بلا رموز، ضوء جبلي حاد",
  "evidence": ["وجه خصم بشري مسمّى (هرمز: المصغرة بوجه الخصم فازت)", "سؤال عن الفاعل يقابل وجهه", "اختبار لون أحمر دافئ مقابل الليل في أ"]},
]
TAIL = ("Keep it photoreal, matching the attached film still. Arabic letters must be correct, connected and right-to-left, "
        "bold white with a thick black outline, very large and readable on a phone screen. No other text, no logo, no episode "
        "number, no badge, no border. No woman, no blood, no crosses, and no Muslim face. Output 1920x1080, 16:9, JPG under 2 MB.")
CHATGPT = {
 "a": "Using the attached film still images/I01.jpg, make a YouTube thumbnail, 1920x1080, 16:9. A smashed timber gate of a "
      "frontier fortress town at night, empty street, smoke and glowing orange embers, strong contrast between the black "
      "night and the ember light. Put this exact Arabic text on one line in the right third: «من نادى؟». " + TAIL,
 "b": "Using the attached film still images/I44.jpg, make a YouTube thumbnail, 1920x1080, 16:9. A cutaway of a massive "
      "medieval city wall: a smooth new stone facing in front cracking open, loose rubble and earth fill pouring out from "
      "behind it, a mangonel stone striking it in a burst of dust. Hard bright daylight, high contrast. Put this exact Arabic "
      "text on two lines in the upper right: line 1 «ما خلف», line 2 «الحجر». " + TAIL,
 "c": "Using the attached film still images/I13.jpg, make a YouTube thumbnail, 1920x1080, 16:9. The Byzantine emperor "
      "Theophilos in gilded scale armour on a white horse, face visible and stern, leading his army down a mountain pass, "
      "plain red banners with no symbols. Sharp mountain light. Put this exact Arabic text on one line at the top left: "
      "«من أشعلها؟». " + TAIL,
}
for t_ in THUMBS:
    t_["chatgpt_prompt"] = CHATGPT[t_["id"]]
jw("titles.json", {"pairs": TITLES})
jw("thumbs.json", {"thumbs": THUMBS})

SH = "https://shamela.ws/book/"
DESC = ("«وا معتصماه»: صيحة أسيرة أجابها الخليفة المعتصم من سريره فخرج جيشه إلى عمورية. هكذا تُحكى القصة اليوم.\n"
        "فتتبعنا هذه الجملة في كتب التاريخ من الأحدث إلى الأقدم، حتى قصيدة قيلت في سنة الفتح نفسها، ورأينا كيف سقط سور عمورية فعلاً.\n\n"
        "{CHAPTERS}\n\n"
        "المصادر:\n"
        "[أ] تاريخ الرسل والملوك، لابن جرير الطبري رحمه الله (ت 310هـ)، الجزء 9.\n"
        "[ب] تجارب الأمم، لمسكويه (ت 421هـ)، الجزء 4.\n"
        "[ج] الكامل في التاريخ، لابن الأثير رحمه الله (ت 630هـ)، تحقيق تدمري، الجزء 6.\n"
        "[د] تاريخ ابن خلدون رحمه الله (ت 808هـ)، الجزء 3.\n"
        "[هـ] ديوان أبي تمام بشرح التبريزي، قصيدة «السيف أصدق أنباء من الكتب» (قيلت سنة 223هـ).\n"
        "[و] تاريخ الإسلام، للذهبي رحمه الله، تحقيق بشار، الجزء 5.\n\n"
        "درجة كل خبر:\n"
        "١. غارة توفيل على زبطرة وملطية، ورسالة بابك إليه: [أ] 9/ 55–56، و[ج] 6/ 37–38. ثابت.\n"
        "٢. بلوغ النفير سامراء وصياح المعتصم في قصره، والتعبئة قبل المسير، والوقف بشهادة 328 رجلاً، والعسكر غربي دجلة في جمادى الأولى: [أ] 9/ 56. ثابت.\n"
        "٣. امرأة من السبي قالت «وا معتصماه» فبلغه ذلك فقال «لبيك لبيك»: [ب] 4/ 221، بعد الحادثة بنحو قرنين، وهو أقدم موضع وجدناه للصيحة. محتمل.\n"
        "٤. امرأة هاشمية أسيرة، وجوابه وهو جالس على سريره، ونهوضه من ساعته، ثم «فلم يمكنه المسير إلا بعد التعبئة»: [ج] 6/ 38. الصيحة محتملة، والجواب من السرير والخروج من الساعة مرجوحان بنص الصفحة نفسها.\n"
        "٥. الرواية نفسها بألفاظها: [د] 3/ 327.\n"
        "٦. «أي بلاد الروم أمنع وأحصن؟» وجهاز الحملة: [أ] 9/ 57، و[ج] 6/ 38–39. ثابت.\n"
        "٧. شهادة أسرى الروم عن وقعة الملك مع الأفشين، وأنقرة الخالية، واجتماع الجيوش: [أ] 9/ 59–63. ثابت.\n"
        "٨. قسمة الأبراج، والأسير الذي دلّ على الموضع، والسيل، والوجه المبني بالحجارة والحشو خلفه: [أ] 9/ 63. ثابت.\n"
        "٩. الخشب المعلق على السور، وانصداعه، ورسالة ياطس ورسولاه: [أ] 9/ 64. ثابت.\n"
        "١٠. الوجبة ليلاً وسقوط السور بين برجين، والغنم وإهابها المملوء تراباً في الخندق، والدبابة العالقة: [أ] 9/ 65؛ والنزول على عمورية في رمضان: [أ] 9/ 70. ثابت.\n"
        "١١. القتال على الثلمة، وقائدها بلا مدد، ودخول المدينة، ونزول ياطس من برجه: [أ] 9/ 66–68. ثابت.\n"
        "١٢. «لبيت صوتاً زبطرياً» و«السيف أصدق أنباء من الكتب»: [هـ]. ثابت.\n"
        "١٣. المنجمون الذين أنذروا بالهزيمة: [و] 5/ 694، وأبيات القصيدة نفسها. محتمل.\n\n"
        "صفحات الشاملة: [أ] " + SH + "9783/5063 · [ج] " + SH + "21712/2984 · [د] " + SH + "12320/1772 · [و] "
        + SH + "35100/5343\n\n"
        "الصور في هذا الفيلم رسوم مولّدة للتوضيح؛ احتجبت فيها وجوه المسلمين ولم تظهر فيها امرأة.\n\n"
        "#فتح_عمورية #وا_معتصماه #المعتصم")
CLAIMS = {
 "A1": {"text": "غارة توفيل على زبطرة وملطية ورسالة بابك إليه", "book": "تاريخ الطبري", "volume": "9", "page": "55–56",
        "url": SH + "9783/5063", "grade": "ثابت", "also": "الكامل لابن الأثير 6/ 37–38 " + SH + "21712/2983"},
 "A2": {"text": "بلوغ النفير سامراء، وصياحه في قصره، والتعبئة، والوقف، والعسكر غربي دجلة في جمادى الأولى",
        "book": "تاريخ الطبري", "volume": "9", "page": "56", "url": SH + "9783/5064", "grade": "ثابت"},
 "A3": {"text": "امرأة من السبي قالت وا معتصماه فبلغه فقال لبيك لبيك", "book": "تجارب الأمم لمسكويه", "volume": "4",
        "page": "221", "grade": "محتمل", "note": "أقدم موضع وجدناه للصيحة، بعد الحادثة بنحو قرنين"},
 "A4": {"text": "امرأة هاشمية أسيرة، وجوابه على سريره، ونهوضه من ساعته، ثم لم يمكنه المسير إلا بعد التعبئة",
        "book": "الكامل في التاريخ لابن الأثير (ت تدمري)", "volume": "6", "page": "38", "url": SH + "21712/2984",
        "grade": "الصيحة محتملة؛ الجواب من السرير والخروج من الساعة مرجوحان"},
 "A5": {"text": "الرواية نفسها بألفاظها", "book": "تاريخ ابن خلدون", "volume": "3", "page": "327",
        "url": SH + "12320/1772", "grade": "ناقل"},
 "A6": {"text": "أي بلاد الروم أمنع وأحصن؟ وعين النصرانية، وجهاز لم يتجهزه خليفة قبله", "book": "تاريخ الطبري",
        "volume": "9", "page": "57", "url": SH + "9783/5065", "grade": "ثابت",
        "also": "الكامل 6/ 38–39 " + SH + "21712/2985"},
 "A7": {"text": "قسمة الأبراج، والأسير الدالّ، والسيل، والوجه المبني والحشو، ونصب المجانيق", "book": "تاريخ الطبري",
        "volume": "9", "page": "63", "url": SH + "9783/5071", "grade": "ثابت"},
 "A8": {"text": "الخشب المعلق، وانصداع السور، ورسالة ياطس، والحراسة نوبات", "book": "تاريخ الطبري", "volume": "9",
        "page": "64", "url": SH + "9783/5072", "grade": "ثابت"},
 "A9": {"text": "الوجبة وسقوط السور بين برجين، وجلود الغنم، والدبابة العالقة، والنزول في رمضان", "book": "تاريخ الطبري",
        "volume": "9", "page": "65، 70", "url": SH + "9783/5073", "grade": "ثابت", "also": SH + "9783/5078"},
 "A10": {"text": "القتال على الثلمة، وقائدها بلا مدد، ودخول المدينة، ونزول ياطس", "book": "تاريخ الطبري", "volume": "9",
         "page": "66–68", "url": SH + "9783/5074", "grade": "ثابت"},
 "A11": {"text": "قصيدة أبي تمام في فتح عمورية: السيف أصدق أنباء من الكتب، ولبيت صوتاً زبطرياً",
         "book": "ديوان أبي تمام بشرح التبريزي", "volume": "1", "page": "40–74", "grade": "ثابت",
         "note": "الإحالة من حاشية تاريخ الإسلام 5/ 694"},
 "A13": {"text": "شهادة أسرى الروم عن وقعة الملك مع الأفشين، وأنقرة الخالية، واجتماع الجيوش", "book": "تاريخ الطبري",
         "volume": "9", "page": "59–63", "url": SH + "9783/5067", "grade": "ثابت"},
 "A12": {"text": "حكم المنجمين بأن غزو عمورية طالع نحس", "book": "تاريخ الإسلام للذهبي (ت بشار)", "volume": "5",
         "page": "694", "url": SH + "35100/5343", "grade": "محتمل"},
}
jw("claims.json", CLAIMS)
publish = {"slug": "amorium", "genre": "battle", "hero": "المعتصم", "topic": "فتح عمورية", "theatre": "عمورية", "publicNow": False, "reels_required": 0,
           "thumbs": [{"bg": "I01", "l1": "من نادى؟"}, {"bg": "I44", "l1": "ما خلف", "l2": "الحجر"},
                      {"bg": "I13", "l1": "من أشعلها؟"}],
           "film": {"title": TITLES[0]["title"], "title_b": TITLES[1]["title"], "title_c": TITLES[2]["title"],
                    "description": DESC,
                    "tags": ["فتح عمورية", "وا معتصماه", "المعتصم", "المعتصم بالله", "عمورية", "زبطرة", "توفيل",
                             "أبو تمام", "السيف أصدق أنباء من الكتب", "الدولة العباسية", "معارك الإسلام"]},
           # قائمة المالك (2026-12-20): «معارك كبرى في تاريخ الإسلام» — ops/state/playlists.json؛ بعيداً عن «سيف الله»
           "series": "معارك كبرى في تاريخ الإسلام", "playlistId": "PLflcHRNK3nKM"}
jw("publish.json", publish)

CTA_PCT = round(100 * at("فاشترك وفعل الجرس") / RUNTIME, 1)
BRIDGE_PCT = round(100 * at("فشاهد أيضا فيلمنا عن اليرموك") / RUNTIME, 1)
CLS = {"وثائق_وبطاقات": {"I07", "I08", "I09", "I10", "I12", "I20", "I26", "I29", "I30", "I31", "I33", "I48", "I73", "I75",
                          "I78", "C01", "C02"},
       "آثار_ومواقع": {"I01", "I11", "I27", "I34", "I35", "I38", "I40", "I44", "I47", "I55", "I62", "I68", "I72", "I76",
                       "I77", "I83", "I92", "I90"},
       "اشتباك": {"I17", "I49", "I53", "I63", "I64", "I65", "I66", "I67", "I88", "I89", "I46", "I61", "I59", "I60"},
       "خرائط": {"M01", "M02"},
       "مجلس_قرار": {"I03", "I22", "I28", "I37", "I39", "I45", "I54", "I69", "I70", "I71", "I81", "I85", "I91", "I74"},
       "مسير_وحركة": {"I02", "I04", "I05", "I13", "I14", "I15", "I18", "I19", "I21", "I23", "I32", "I36", "I50", "I51",
                      "I57", "I58", "I82", "I86", "I87", "I84"}}
mixs = {k: 0.0 for k in CLS}
mixs["طبيعة_وأجواء"] = 0.0
for x in shots:
    k = next((c for c, ids in CLS.items() if x["file"] in ids), "طبيعة_وأجواء")
    mixs[k] += dur(x)
mix = {k: round(100 * v / tot) for k, v in mixs.items() if v}
mix[max(mix, key=mix.get)] += 100 - sum(mix.values())
plan = {
 "channel": "history", "slug": "amorium", "format": "سيرة_وثيقة",
 "topic": "صيحة «وا معتصماه» وفتح عمورية سنة 223هـ",
 "angle": "سيرة جملة واحدة في الكتب من الأحدث إلى الأقدم، والحملة تتقدم معها من الغارة إلى السور حتى شاهد السنة نفسها",
 "central_question": "في أي كتاب كُتبت صيحة «وا معتصماه» أول مرة، وما الذي يبقى منها في أقدم الوثائق",
 "structure": ["وثيقة_أخيرة: الصيحة كما تُحكى اليوم", "سؤال_سيرة: في أي كتاب كُتبت أول مرة",
               "رسالة_أخيرة: الأسيرة الهاشمية بعد أربعة قرون", "منعطف_وثيقة: سطر التعبئة في الصفحة نفسها",
               "معلّقة_فصل: امرأة من السبي بعد قرنين", "وثيقة_أولى: النفير في أقدم تاريخ مفصل",
               "إعادة_شد: شهادة أسرى الروم", "اختبار_كبير: سور عمورية ووجهه الأملس",
               "اختبار_كبير: الوجبة وجلود الغنم والثلمة", "أثر_باق: لبيت صوتاً زبطرياً",
               "نقش_يبقى: سور بوجه أملس وما وراءه"],
 "duration_min": round(RUNTIME / 60, 1),
 "hero": "المعتصم", "era": "الخلافة العباسية", "theatre": "الأناضول وثغور الشام",
 "thumbnail_class": "رمز_واحد", "opening_form": "افتتاح_بارد_لحظة",
 "cta_position_pct": CTA_PCT, "bridge_position_pct": BRIDGE_PCT,
 "performance": {"tone": "تحقيق هادئ واثق يشتد عند السور", "rhythm": "قصير متقطع في الافتتاح، متأنٍّ عند الوثائق، متسارع في الحصار"},
 "shot_mix": mix,
 "title": TITLES[0]["title"], "titles": [x["title"] for x in TITLES[1:]],
 "thumbnail_concept": THUMBS[0]["concept"],
 "description_opening": DESC.split("\n")[0],
}
jw("film_plan.json", plan)

cards = [
 ("بنى وجه السور بالحجارة حجراً حجراً، وصيّر وراءه حشواً", "تاريخ الرسل والملوك", "9", "63", "ثابت", "فبنى وجه السور بالحجارة"),
 ("يحشو جلدها تراباً ثم يؤتى بالجلود حتى تطرح في الخندق", "تاريخ الرسل والملوك", "9", "65", "ثابت", "إهاب شاته ترابا"),
 ("لبيت صوتاً زبطرياً هرقت له كأس الكرى", "ديوان أبي تمام", "1", "40–74", "ثابت", "قال أبو تمام الطائي قصيدته"),
 ("امرأة هاشمية صاحت… فأجابها وهو جالس على سريره", "الكامل في التاريخ", "6", "38", "ضعيف مشهور", "وخليفة يجيب من سريره"),
]
# المدى «40–74» انقلب في الاتجاه العربيّ على بطاقة c3 ⇒ تُكتب الصفحة الأولى وحدها على البطاقة
for i, (claim, book, vol, page, grade, voice) in enumerate(cards):
    ASSET_ITEMS.append({"file": "cards/c%d.png" % (i + 1), "size": [1536, 512], "prompt": CARD_PANEL + (
        ". Inside, right-aligned: first line in cream Naskh «%s»; second line in bold gold Kufi «%s %s/%s»; on the left a small "
        "pill tag in %s with white text «%s»" % (bare(claim), bare(book), vol, page.split("–")[0], "muted red" if grade == "ضعيف مشهور" else "dark green", grade))})
jw("asset_items.json", ASSET_ITEMS)

fp = {"runtime_s": RUNTIME, "kind": "battle",
      "source_cards": [{"at_s": at(v), "dur_s": 3, "claim": c, "book": bk, "volume": vo, "page": pg, "grade": g,
                        "voice": v, "asset": "cards/c%d.png" % (i + 1)} for i, (c, bk, vo, pg, g, v) in enumerate(cards)],
      "weak_reports_kept": ["امرأة هاشمية صاحت"],
      "early_visual": [{"at_s": at("أول طبقة: كتاب تاريخ كبير"), "dur_s": 4, "kind": "وثيقة"},
                       {"at_s": at("ننزل قرنين آخرين"), "dur_s": 4, "kind": "وثيقة"}],
      "comparisons": [{"at_s": at("امرأة تنادي باسمه"), "dur_s": 5,
                       "reports": ["امرأة هاشمية أسيرة، يجيبها على سريره", "امرأة من السبي، بلغه قولها"],
                       "preferred": "الأقدم", "why": "أقرب إلى الحادثة بقرنين وأقل تفصيلاً", "asset": "cards/cmp_C01.png"},
                      {"at_s": at("فبلغ نفيره الخليفة"), "dur_s": 6,
                       "reports": ["الصيحة: محتملة", "الجواب من السرير والخروج من الساعة: مرجوح", "النفير والحملة والفتح: ثابت"],
                       "preferred": "حكم بدرجات", "why": "كل طبقة بتاريخها وصفحتها", "asset": "cards/cmp_C02.png"}],
      "myth_segment": {"at_s": at("وخليفة يجيب من سريره"), "dur_s": 9,
                       "myth": "أجابها من سريره ونهض من ساعته فخرج",
                       "why_dropped": "الصفحة نفسها تقول لم يمكنه المسير إلا بعد التعبئة، وبين العسكر والنزول على عمورية أشهر"},
      "maps": [{"at_s": at("فزحف توفيل"), "dur_s": 5, "battle": "زبطرة", "movement": "غارة الروم على الثغور",
                "asset": "images/M01.jpg"},
               {"at_s": at("ولم ينزل على عمورية إلا في رمضان"), "dur_s": 5, "battle": "عمورية",
                "movement": "مسير الجيش من سامراء إلى عمورية", "asset": "images/M02.jpg"}]}
jw("fingerprint.json", fp)

REV = "Claude — مراجعة 2026-12-19 على صفحات الطبري وابن الأثير في الشاملة"
jw("lexical_review.json", {"direction": [
 {"text": "فقتل من بها من الرجال", "verb": "قتل", "subject": "توفيل ملك الروم وجيشه", "object": "رجال زبطرة المسلمون",
  "source": "الكامل 6/ 38؛ الطبري 9/ 55", "reviewer": REV},
 {"text": "فاستخلف على عسكره ابن خاله", "verb": "استخلف", "subject": "توفيل ملك الروم", "object": "ابن خاله",
  "source": "الطبري 9/ 59", "reviewer": REV},
 {"text": "كان أهل عمورية قد أسروه", "verb": "أسر", "subject": "أهل عمورية", "object": "رجل من المسلمين",
  "source": "الطبري 9/ 63", "reviewer": REV},
]})
print("✅ %d صورة · %d لقطة · CTA عند %.0f٪" % (len(IMG), len(shots), CTA_PCT))

# ── ورقة المؤثّرات: لكل إشارة حدث ومرساة وسبب؛ افتتاح بالجمر والقيد لا بالحفيف والارتطام المعتادين ─────────
def bid(phrase):
    v = plain(phrase)
    for x in blocks:
        if v in plain(x["text"]):
            return x["id"]
    raise SystemExit("إشارة بلا كتلة: " + phrase)


CUES = [
 ("وا معتصماه!", "fire", None, "جمر بوابة حصن ثغري محطمة ليلاً", "الافتتاح على مدينة خالية بعد الغارة: نار خافتة لا صخب", {"dur": 7, "level": -26}),
 ("صيحة أسيرة", "chains", "أسيرة", None, "القيد يسمّي الأسر قبل أن يُرى أحد", {}),
 ("ويصيح في قصره", "crowd", "النفير", None, "النفير في القصر: حركة رجال لا هتاف", {"level": -24}),
 ("فيسير جيشه", "marching", "جيشه", None, "أول حركة للجيش", {"dur": 3}),
 ("فزحف توفيل", "hooves", "فزحف", None, "خيل الروم نحو الثغر", {}),
 ("ونكل بالأسرى", "chains", "بالأسرى", None, "الأسرى يُساقون؛ لا تفصيل أذى", {}),
 ("وركب دابته", "horse_snort", "دابته", None, "الدابة المسرجة في الليل", {}),
 ("عسكر غربي دجلة", "river", "دجلة", None, "المعسكر على ضفة دجلة", {}),
 ("إلى كتاب كتب بعد الحادثة بنحو قرنين", "page", "كتاب", None, "النزول إلى طبقة أقدم: تقليب كتاب", {}),
 ("النفير بلغ سامراء", "gallop", "بلغ", None, "رسول النفير يعدو إلى سامراء", {}),
 ("فتجهز لها جهازا", "marching", "فتجهز", None, "الجهاز الذي لم يتجهزه خليفة قبله", {}),
 ("دار حولها", "hooves", "دار", None, "دورة الخليفة حول السور", {}),
 ("واقعناهم صلاة الغداة", "gallop", "واقعناهم", None, "حملة خيل الروم فجراً كما يرويها الأسير", {}),
 ("فقاتلونا قتالا شديدا", "sword_clash", "فقاتلونا", None, "عودة فرسان الأفشين ظهراً", {}),
 ("سيل شديد", "rain", "سيل", None, "السيل الذي أسقط السور قديماً", {}),
 ("ونصب عليه المجانيق", "whoosh", "المجانيق", None, "أول حجر يطير نحو الموضع", {}),
 ("يتكسر عليه الحجر", "impact", "الحجر", None, "حجر المنجنيق على الخشب المعلّق", {}),
 ("فانصدع السور", "debris", "السور", None, "تشقق الوجه الأملس", {}),
 ("رسالة سرية", "quill", "رسالة", None, "ياطس يكتب سرّه", {}),
 ("فعبرا الخندق", "footsteps", "فعبرا", None, "خطوات الرسولين في الخندق ليلاً", {}),
 ("أن يبيتوا على دوابهم", "night", "يبيتوا", None, "ليل الحراسة الطويل", {"dur": 9, "level": -26}),
 ("وجبة هائلة", "rumble", "وجبة", None, "الوجبة المسموعة في العسكر", {}),
 ("فظنوا أن العدو خرج", "crowd", "العدو", None, "فزع العسكر", {"level": -22}),
 ("ذلك صوت السور", "collapse", "السور", None, "سقوط السور نفسه", {}),
 ("دبابة كبيرة", "ram", "دبابة", None, "الدبابة الخشبية تتدحرج ثم تعلق", {}),
 ("فقاتلوا عليها", "sword_clash", "فقاتلوا", None, "القتال على الثلمة", {}),
 ("وجمعت المجانيق", "impact", "المجانيق", None, "ارتطام حجارة المجانيق الكبار بالثلمة", {}),
 ("فدخل المسلمون المدينة", "gate", "المدينة", None, "الدخول من الثلمة", {}),
 ("فصاح المسلمون", "crowd", "فصاح", None, "النداء تحت البرج", {"level": -22}),
 ("قال أبو تمام الطائي", "page", "قصيدته", None, "الطبقة الأخيرة: ديوان شاعر", {}),
 ("وكسور عمورية", "wind", None, "الثلمة في ضوء المساء", "ختام هادئ على السور", {"dur": 8, "level": -26}),
]
KEY = [bid("في أي كتاب كتبت أول مرة"), bid("لبيت صوتا زبطريا"), bid("السيف أصدق أنباء")]
cues = []
for i, (ph, ev, anc, vis, why, extra) in enumerate(CUES, 1):
    c = {"id": "c%02d" % i, "block": bid(ph), "event": ev, "why": why}
    if anc:
        c["anchor"] = anc
    if vis:
        c["visual"] = vis
    c.update(extra)
    cues.append(c)
jw("sfx_cues.json", {"key_blocks": KEY, "cues": cues})

# حقوق الأصول (G7) قبل أي توليد لا عند الرفع — أمر المالك 2026-12-19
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

# ورقة الأصوات وملاحظات المخرج لكل كتلة — قبل الختم لا في شوط الصوت (2026-12-19)
_LANG = ("Language: clear classical Arabic (fusha), every case ending exactly as voweled.\n"
         "Read ONLY the transcript below. Do not read these notes aloud.")
_HEAD = "# AUDIO PROFILE: an Arabic historical documentary narrator with a deep, mature voice.\n"
STYLES = {
    "investigate": _HEAD + "## THE SCENE: an investigation that digs through old history books, layer after layer.\n"
                   "### DIRECTOR'S NOTES\nStyle: curious, intimate and suspenseful, like revealing a secret; "
                   "lean into every question.\nPace: natural and brisk, never slow.\n" + _LANG,
    "urgent": _HEAD + "## THE SCENE: a siege: mangonels, a cracking wall, soldiers at the breach.\n"
              "### DIRECTOR'S NOTES\nStyle: urgent, tense and driving; punchy phrasing with rising intensity, "
              "never shouting.\nPace: fast but every word clear.\n" + _LANG,
    "measured": _HEAD + "## THE SCENE: the verdict after the investigation, and a poem that outlived the books.\n"
                "### DIRECTOR'S NOTES\nStyle: calm, weighty and dignified; let the last lines land.\n"
                "Pace: measured and unhurried.\n" + _LANG,
}
_PHASE_STYLE = {None: "investigate", "buildup": "investigate", "aftermath": "measured"}
_URGENT = {"الوجه الأملس", "الوجبة", "جلود الغنم", "النزول من البرج"}
_secs = json.loads((P / "sections.json").read_text(encoding="utf-8"))
_bs, _ids, _cur = {}, [x["id"] for x in blocks], None
_starts = {s["id"]: s["title"] for s in _secs}
for _id in _ids:
    if _id in _starts:
        _cur = _starts[_id]
    _bs[_id] = "urgent" if _cur in _URGENT else ("measured" if _cur == "صوت زبطري" else "investigate")
jw("casting.json", {
    "series": "amorium",
    "narrator": {"voice": "Charon", "style": "investigate", "styles": STYLES,
                 "reason": "الصوت الرسمي المقفول للقناة (ops/locks.json). نبرة رجل ناضج هادئة الوقع تناسب فيلم تحقيق يحفر في الكتب طبقة بعد طبقة، وتشتد عند السور والثلمة، وتهدأ في الحكم الأخير."},
    "characters": {}, "blocks": {}, "block_styles": _bs,
    "samples": {"status": "agent-chosen", "notes": "لا متكلم مستقل: كل الأقوال المنقولة يرويها الراوي بصيغة الحكاية، فلا صوت إضافي ولا صوت امرأة."},
})
import subprocess as _sp, sys as _sys
_T = P.parents[2] / "tools" / "casting.py"
for _c in (["md"], ["apply"]):
    _r = _sp.run([_sys.executable, str(_T), _c[0], str(P)], capture_output=True, text=True)
    print(_r.stdout.strip() or _r.stderr.strip())
    if _r.returncode:
        raise SystemExit("⛔ casting " + _c[0])
