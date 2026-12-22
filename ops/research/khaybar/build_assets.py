# -*- coding: utf-8 -*-
# يُنفَّذ من build.py بعد بناء الكتل (يرث S وblocks وsections وjw وat وwords وSEC وRUNTIME وP وHERE).
# الصور: دليل أسلوب واحد، وأوامر بعد lint، وشروط قبول لكل صورة. التحريك: ثلاثة أرباع الزمن على الأقل حيّ بجروك.
# ⛔ لا يُصوَّر النبي ﷺ بأي هيئة: الكتل التي يتكلم فيها صورها بلا شخص مركزي ولا قائد.

MARHAB = "Marhab, the warrior chief of Khaybar"
FOE = "pale sweating skin, restless wide eyes and an ugly arrogant sneer, nothing noble or serene in his face"   # visual_guard: foe_not_glorified
bible = {
    "look": "cinematic historical documentary still, photoreal, palette of black basalt, dusty ochre and deep palm green "
            "with one restrained accent of ember orange from fires and torches, soft 35mm film grain, gentle halation, high "
            "dynamic range, crisp micro-detail, native 16:9 composition",
    "motif": "a single war banner (a plain dark cloth on a spear shaft, no symbol) that passes from night to dawn; it opens "
             "rolled in lamplight and closes raised before a fortress gate",
    "era": "Hijaz, 7th century CE (628 CE): the oasis of Khaybar with palm groves, irrigated fields and black volcanic lava "
           "fields (harrat), small stone and mudbrick hilltop fortresses (hisn) with thick walls, narrow wooden gates and "
           "flat roofs, Arab warriors in simple robes, turbans, mail shirts and plain iron helmets, straight swords, spears, "
           "round leather shields, camels and horses, goat-hair tents, oil lamps and campfires",
    "figures": "every Muslim figure seen from behind, in silhouette or at distance, faces never visible; no figure is "
               "shown as a central leader in camp scenes",
    "avoid": "no crosses, stars, menorahs or any religious symbol on banners, shields or buildings, no inscriptions or "
             "Quranic text, no blood or gore, no bodies, no domes, no minarets, no stirrups, no curved scimitars, no "
             "gunpowder, no modern objects, no fantasy armour, an all-male scene",
}
jw("style_bible.json", bible)

NOLEAD = "no central or leading figure"
IMG = {
 "I01": ("A vast night camp of goat-hair tents and campfires before dark hilltop fortresses of Khaybar, warriors seen from "
         "behind sitting awake around the fires, %s" % NOLEAD, "wide", "eye", "night", None),
 "I02": ("A rolled dark war banner on a long spear shaft leaning against a tent pole in warm oil lamp light, no person "
         "visible", "detail", "eye", "night", None),
 "I03": ("A young Arab warrior seen from behind sitting alone in a dim tent, head bowed into his hands, a single oil "
         "lamp, a sword resting beside him", "medium", "over", "interior", None),
 "I04": ("%s, a bulky man with an untidy black beard in a dull dented iron helmet and dark mail, no cape, leaning over the dark "
         "wall of a stone fortress at night and glaring down at the camp fires below, %s, harsh torchlight from one side"
         % (MARHAB, FOE), "medium", "eye", "night", MARHAB),
 "I05": ("A short straight sword glinting as it spins in swirling dust in front of a fortress gate, no person visible",
         "detail", "low", "day", None),
 "I06": ("Warriors seen from behind whispering in small groups around campfires at night, sparks rising, tents behind",
         "medium", "over", "night", None),
 "I08": ("A lone rider seen from behind on a camel hurrying across a black lava field toward a distant dust cloud of a "
         "marching army", "wide", "high", "golden", None),
 "I09": ("A long column of about a thousand Arab warriors and camels seen from behind and at distance crossing black "
         "volcanic plains under a pale sky, %s" % NOLEAD, "wide", "aerial", "day", None),
 "I11": ("Farmers of Khaybar seen from behind walking out of a fortress gate at first light carrying wooden spades and "
         "palm-fibre baskets toward the palm fields", "wide", "eye", "dawn", None),
 "I12": ("Farmers seen from behind frozen in a palm field at dawn, spades dropped in the mud, a huge army emerging from "
         "the morning mist in front of them at distance", "wide", "low", "dawn", None),
 "I13": ("Sunrise over the palm groves and black hilltop fortresses of Khaybar seen from a ridge, mist in the fields, no "
         "person visible", "wide", "aerial", "dawn", None),
 "I14": ("Men seen from behind running up a stone path into a hilltop fortress as the heavy wooden gate swings shut "
         "behind them, dust", "medium", "low", "dawn", None),
 "I16": ("Riders and camels seen at distance streaming back across open desert at dusk, long shadows, dust trails",
         "wide", "high", "golden", None),
 "I18": ("A small stone fortress on a rocky hill above palm groves with its gate broken open, warriors seen at distance "
         "entering, smoke drifting", "wide", "low", "day", None),
 "I19": ("A heavy round millstone falling from the top of a fortress wall toward warriors seen from behind at its base, "
         "dust bursting from the wall", "medium", "low", "day", None),
 "I20": ("A tired army camp at noon, warriors seen from behind sitting in the thin shade of tents, empty cooking pots and "
         "deflated water skins on the ground", "wide", "over", "day", None),
 "I21": ("An army marching at night seen from behind under bright stars, one man walking ahead of the camels with his "
         "arm raised as he chants, %s" % NOLEAD, "wide", "over", "night", None),
 "I22": ("The same night column at distance under a sky full of stars, lantern light swaying on the camels, no figure "
         "singled out", "wide", "aerial", "night", None),
 "I23": ("%s stepping out of a fortress gate swinging a long straight sword in a wide arc, face visible, roaring a "
         "challenge, dust swirling around his boots" % MARHAB, "medium", "low", "day", MARHAB),
 "I24": ("A lean Muslim warrior seen from behind stepping forward with a short sword and a round shield to face %s "
         "before the fortress gate" % MARHAB, "medium", "over", "day", MARHAB),
 "I25": ("A heavy sword blow striking a round leather shield in a burst of dust and splinters, the two duelists' "
         "faces out of frame", "detail", "low", "day", None),
 "I26": ("A short straight sword lying in the dust in front of a fortress gate after a duel, footprints around it, no "
         "body, no person visible", "detail", "high", "day", None),
 "I27": ("A young warrior seen from behind walking fast through the camp, shoulders hunched, other warriors seen from "
         "behind turning to watch him", "medium", "over", "day", None),
 "I28": ("Two short straight swords crossed on a woven mat inside a tent in soft light, no person visible", "detail",
         "eye", "interior", None),
 "I29": ("%s standing before his shut fortress gate at dusk in dark mail and a dull iron helmet, gripping a bare sword and "
         "looking around uneasily, face visible, %s" % (MARHAB, FOE), "medium", "eye", "golden", MARHAB),
 "I30": ("Warriors seen from behind lying awake under their cloaks in the camp at night, some sitting up looking at the "
         "rolled banner leaning by a tent", "wide", "over", "night", None),
 "I31": ("Dawn in the camp, warriors seen from behind gathering and standing in rows toward the morning light, expectant, "
         "%s" % NOLEAD, "wide", "over", "dawn", None),
 "I32": ("A warrior seen from behind leading another warrior by the hand through the camp at dawn; the second walks "
         "with his head lowered and one hand raised to his brow", "medium", "over", "dawn", None),
 "I33": ("Bright morning sunlight breaking over the camp and the fortresses, dust glowing in the beams, no person "
         "visible", "wide", "eye", "dawn", None),
 "I34": ("A broad-shouldered Arab man warrior seen from behind in a round iron helmet wrapped with a cream turban cloth, mail "
         "shirt, leather belt and sheathed straight sword, no cloak and no hood, raising a plain dark war banner on its "
         "spear shaft high against the sunrise, the fortresses of Khaybar ahead", "medium", "low", "dawn", None),
 "I35": ("The open ground in front of a fortress at morning, its gate shut, a banner shadow falling across the sand, "
         "no person visible", "wide", "eye", "day", None),
 "I36": ("A herd of red camels grazing among palm trees at golden hour, no person visible", "wide", "eye", "golden",
         None),
 "I37": ("A warrior seen from behind walking alone with the banner across open ground toward a fortress, the army far "
         "behind him", "wide", "over", "day", None),
 "I38": ("Warriors seen from behind following the banner up a rocky path toward a fortress gate, shields raised",
         "wide", "over", "day", None),
 "I39": ("Close on %s wearing on his head a Yemeni mail coif topped by a smooth hollowed dark stone cap shaped like half an "
         "egg, no turban, untidy black beard, %s, roaring his war chant with his sword raised high before the gate, face "
         "visible, sweat and dust on his armour" % (MARHAB, FOE), "medium", "low", "day", MARHAB),
 "I40": ("Over-the-shoulder view from behind a Muslim warrior in an iron helmet wrapped with a cream turban cloth, holding a "
         "sword and the plain dark banner, facing %s who wears a mail coif topped by a smooth hollowed dark stone cap "
         "shaped like half an egg, no turban, untidy black beard, restless wide eyes, both standing still at ten paces before the fortress "
         "gate" % MARHAB, "medium", "over", "day", MARHAB),
 "I41": ("Wind lifting a wall of dust between two duelists seen as dark silhouettes in front of a fortress, sun behind",
         "wide", "low", "day", None),
 "I42": ("A plain iron helmet rolling in the dust at the foot of a fortress gate, no person visible", "detail", "low",
         "day", None),
 "I43": ("Muslim warriors seen from behind pouring through an open fortress gate behind the raised dark banner, dust and "
         "light", "wide", "over", "golden", None),
 "I44": ("A massive ancient wooden fortress door with iron studs lying flat on the ground before a broken gateway, "
         "dust settling, no person visible", "medium", "low", "golden", None),
 "I45": ("A warrior seen from behind lifting a heavy wooden fortress door in front of him like a shield, arrows striking "
         "it, a stone fortress ahead", "medium", "low", "day", None),
 "I46": ("Eight men seen from behind straining together to lift a huge wooden door lying on the ground, it does not "
         "move", "medium", "over", "golden", None),
 "I47": ("Two duelists seen as silhouettes circling an old thorny desert tree, branches cut and falling as each uses "
         "the trunk for cover", "wide", "eye", "day", None),
 "I48": ("The dark war banner planted upright in a pile of rocks below a fortress at sunset, no person visible", "medium",
         "low", "golden", None),
 "I49": ("Smoke rising over the palm groves and the opened hilltop fortresses of Khaybar at sunset, warriors seen at "
         "distance on the walls", "wide", "aerial", "golden", None),
 "I50": ("A warrior seen from behind standing on a fortress wall at sunset holding the dark banner, the oasis below, "
         "wind in the cloth", "medium", "low", "golden", None),
 # بدائل المشاهد التي كانت تعود (حارس عدم التكرار، 2026-12-22): صورة لكل موضع
 "I61": ("Small calm cooking fires in an open stone fortress courtyard at dusk, tired warriors seen from behind resting "
         "against the walls, the gate standing open to a quiet valley", "wide", "high", "golden", None),
 "I62": ("A dense line of upright spears and round leather shields held by warriors seen from behind, filling a palm-lined "
         "track at first light, birds bursting out of the trees", "medium", "low", "dawn", None),
 "I63": ("A dry stony valley dotted with small separate stone fortresses, each on its own rock, with irrigation channels and "
         "date orchards between them, no person visible", "wide", "eye", "day", None),
 "I64": ("Archers seen from behind crouching behind a low mudbrick orchard wall under a fortress, arrows arcing over the "
         "palms", "medium", "over", "day", None),
 "I65": ("A steep stone stairway leading up to an abandoned fortress tower with its shutters hanging open, spears and "
         "shields left in a heap beside the steps, no person visible", "wide", "low", "golden", None),
 "I66": ("Kneeling camels and warriors seen from behind lying down to rest among tall palm trunks at night, the dark shape of "
         "a sleeping fortress beyond the orchard, no fire lit, %s" % NOLEAD, "wide", "low", "night", None),
 "I67": ("A shut iron-studded wooden fortress gate in a black basalt wall at dusk, two wall torches burning beside it, a heavy "
         "beam across it, no person visible", "medium", "eye", "golden", None),
 "I68": ("A plain dark war banner planted upright on a sandy rise at the edge of the camp at dusk, its cloth stirring in the "
         "wind, a pale sky behind, no person visible", "wide", "low", "golden", None),
 "I69": ("A single line of footprints crossing smooth sand from a tent doorway toward a distant hill fortress in low morning "
         "light, a plain dark cloth stirring on a spear beside the doorway, no person visible", "wide", "high", "dawn", None),
 "I70": ("A warrior seen from behind polishing the blade of a straight sword across his knees beside glowing coals, two "
         "companions seen from behind awake next to him", "medium", "high", "night", None),
 "I71": ("Battle-worn round shields, dented helmets and spears stacked against a camel saddle by firelight, a row of veteran "
         "warriors seen from behind seated beyond them", "medium", "eye", "night", None),
 "I72": ("Two ranks of tall armoured warriors seen from behind parting to open an empty lane between them, a plain dark banner "
         "waiting at the far end", "wide", "over", "golden", None),
 "I73": ("A lone goat-hair tent standing apart in the dark at the edge of the camp, lit from inside by one lamp, the shadow of "
         "a seated man with a bowed head on its cloth wall", "wide", "eye", "night", None),
 "I74": ("A messenger seen from behind holding a tent curtain aside, morning light falling on a man seated inside with his "
         "back turned and a cloth held to his brow", "medium", "over", "interior", None),
 "I75": ("The two leaves of a fortress gate thrown wide open from inside a dark vaulted passage, midday glare and dust pouring "
         "in, silhouettes of warriors with round shields entering", "medium", "low", "day", None),
 "I76": ("A second armoured challenger of Khaybar in a plain iron helmet with a nose guard and a mail veil, seen from behind, "
         "striding out of a fortress gate with a raised spear toward a lone Muslim swordsman seen in silhouette in hard "
         "midday dust", "wide", "low", "day", None),
 "I77": ("A straight sword with a nicked bright edge held upright in the gloved fist of a warrior seen from behind, sunlight "
         "flashing along the blade", "detail", "low", "day", None),
 "I51": ("A warrior seen from behind sitting by a tent, a cloth tied around his lower leg, the camp glowing behind "
         "him", "medium", "over", "golden", None),
}
MAPS = {
 "M01": "Route from Medina north to Khaybar, the army camping at al-Raji' between Khaybar and the Ghatafan lands to the east",
 "M02": "The oasis of Khaybar with its three fortress clusters: al-Natat, al-Shiqq and al-Katiba",
}
CARDS = {
 "C01": "grading card: the gate story — two reports and the verdict of each",
 "C02": "comparison card: who killed Marhab — Sahih Muslim versus Ibn Ishaq",
}
# الإسقاط: الخريطة M01 خط الطول 38–41.5 شرقاً والعرض 23.5–26.5 شمالاً في إطار 1920×1080.
# عويرت 2026-12-21 على القاعدة المسلّمة بمعالمها: ساحل البحر عند ينبع (38.06، 24.09) وعند العرض 23.5، وطرف حرّة رهط الشمالي عند المدينة،
# وخيبر على الحافة الغربية لحرّة خيبر؛ كلها تقع على نقاطها النظرية، فالمعاملات النظرية صحيحة بلا تعديل، وطبقتا السهمين المسلّمتان على مواضعهما.
CAL = {"M01": (1920 / 3.5, -38.0 * 1920 / 3.5, -1080 / 3.0, 26.5 * 1080 / 3.0)}
def xy(lon, lat, m="M01"):
    ax, bx, ay, by = CAL[m]
    return [round(ax * lon + bx), round(ay * lat + by)]
GEO = {"المدينة": (39.61, 24.47), "خيبر": (39.29, 25.70), "الرجيع": (39.55, 25.62), "غطفان": (40.60, 25.95)}
P1 = {k: xy(*v) for k, v in GEO.items()}
# M02 مخطط الواحة بلا إسقاط: مواضع المجموعات الثلاث بالبكسل كما يُطلب رسمها في القاعدة
P2 = {"النطاة": [760, 420], "الشق": [1000, 640], "الكتيبة": [1300, 560]}
MAP_BASE1 = ("Top-down antique documentary terrain map, equirectangular, covering exactly longitude 38 to 41.5 east and "
             "latitude 23.5 to 26.5 north: the northern Hijaz with its black lava fields (harrat), dry wadis and small oases. "
             "Muted parchment, ochre and slate tones, soft relief shading, dark vignette at the edges. No text, no letters, "
             "no labels, no symbols, no city icons, no borders, no people, no flags. No text, no letters, no captions, no watermark.")
MAP_BASE2 = ("Top-down antique documentary map of a single desert oasis seen from above: dense palm groves and small "
             "irrigated fields threaded by dry channels, black lava rock around it, and three clusters of tiny stone hilltop "
             "fortresses drawn as small blocky towers at these pixel positions of a 1920x1080 frame: %s. Muted parchment, "
             "ochre and palm green, soft relief shading, dark vignette. No text, no letters, no labels, no symbols, no people, "
             "no flags. No text, no letters, no captions, no watermark." % ", ".join("(%d,%d)" % tuple(v) for v in P2.values()))
def route(name, pts, colour):
    return ("Transparent PNG layer the exact size of images/%s (1920x1080 after resizing): one bold hand-drawn campaign arrow "
            "in %s with a soft dark outline, passing through these pixel points in order %s and ending in a clear arrow head at "
            "the last point; nothing else on the layer, fully transparent elsewhere. Draw it over the map image so it follows "
            "the real places, then export the arrow alone. No text, no letters, no captions, no watermark." % (name, colour, " → ".join("(%d,%d)" % tuple(p) for p in pts)))
MAP_SPEC = {
 "M01": {"engine": "remotion", "focus": P1["الرجيع"], "tilt": 24, "zoom": [1.05, 1.1],
         "layers": [{"file": "map/M01_march.png", "kind": "arrow", "tail": P1["المدينة"], "word": "فنزل", "dur": 1.6},
                    {"file": "map/M01_ghatafan.png", "kind": "arrow", "tail": P1["غطفان"], "word": "خرجت", "dur": 1.4}],
         "labels": [{"text": n, "x": P1[n][0] - (60 if n == "خيبر" else 0), "y": P1[n][1] - 50, **({"word": "الرجيع"} if n == "الرجيع" else {})}
                    for n in ("خيبر", "الرجيع")] + [{"text": "المدينة", "x": 1030, "y": 650}, {"text": "غطفان", "x": 1400, "y": 275}, {"text": "حرّة خيبر", "x": 1120, "y": 420}]},
 "M02": {"engine": "remotion", "focus": P2["الشق"], "tilt": 24, "zoom": [1.05, 1.2],
         "layers": [{"file": "map/M02_forts.png", "kind": "line"}], "labels": [{"text": n, "x": v[0], "y": v[1] - 70, "word": n} for n, v in P2.items()]},
}
ASSET_ITEMS = [
 {"file": "images/M01.jpg", "size": [3344, 1882], "prompt": MAP_BASE1},
 {"file": "images/M02.jpg", "size": [3344, 1882], "prompt": MAP_BASE2},
 {"file": "map/M01_march.png", "size": [1920, 1080], "prompt": route("M01.jpg", [P1["المدينة"], xy(39.5, 25.1), P1["الرجيع"]], "warm gold")},
 {"file": "map/M02_forts.png", "size": [1920, 1080], "prompt": ("Transparent PNG layer the exact size of images/M02.jpg (1920x1080 after resizing): three thin dashed pale gold rings, one around each fortress cluster at the pixel points %s, radius about 110 px; nothing else, fully transparent elsewhere. No text, no letters, no captions, no watermark." % ", ".join("(%d,%d)" % tuple(v) for v in P2.values()))},
 {"file": "map/M01_ghatafan.png", "size": [1920, 1080], "prompt": route("M01.jpg", [P1["غطفان"], xy(40.15, 25.85)], "deep crimson")},
]
import re as _re
bare = lambda t: _re.sub("[\u064b-\u0652\u0670\u0640]", "", t)
CARD_PANEL = ("PNG with a REAL transparent background (alpha channel), no checkerboard: a dark charcoal, slightly translucent "
              "rounded panel with a thin gold border. Write the Arabic text EXACTLY as given, letter by letter, correctly joined, "
              "right-to-left, without diacritics, adding no other words, letters, logos or watermark; crisp and fully legible")
CMP_TEXT = {
 "C01": (["قصة الباب عن أبي رافع: في سندها مجهول وانقطاع", "أربعون رجلا عن جابر: منكر"], None),
 "C02": (["صحيح مسلم: علي ضرب مرحبا", "سيرة ابن إسحاق: محمد بن مسلمة"], "الأصح"),
}
for k, (rows, best) in CMP_TEXT.items():
    ASSET_ITEMS.append({"file": "cards/cmp_%s.png" % k, "size": [1536, 768], "prompt": CARD_PANEL + (
        ". Inside, %d stacked right-aligned rows of bold white Kufi text, each row on its own darker strip: %s%s" % (
            len(rows), "، ".join("«%s»" % bare(r) for r in rows),
            (". A small gold tag «%s» beside the first row" % best) if best else ""))})
ASSET_ITEMS.append({"file": "images/C01.jpg", "size": [3344, 1882], "prompt": (
    "A dark cinematic close view of weathered ancient wooden planks with heavy iron studs, seen straight on, warm low torch "
    "light from one side, deep shadows. No people. No text, no letters, no captions, no watermark.")})
ASSET_ITEMS.append({"file": "images/C02.jpg", "size": [3344, 1882], "prompt": (
    "Two plain straight iron swords lying crossed on dark rough cloth, seen from above, a single beam of warm light. "
    "No people, no symbols. No text, no letters, no captions, no watermark.")})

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

# رُفض بالعين أو تعذّر في جروك (2026-12-21): S065 S084 S085 S086 تعذّرت (وS089 قُصّ من مقطع S091 للصورة نفسها، recut.json) · S075 رايات طائرة · S058 حدّق الخصم في الكاميرا بمحاولتين 2026-12-22 (وS108 أُعيد بجروك وقُبل 2026-12-22)
CLIP_REJECTED = {"S058", "S065", "S075", "S084", "S085", "S086"}
# اللقطات: لقطة لكل كتلة. الحيّ (جروك) افتراضي لكل صورة؛ kb3d («مدار») للتفاصيل الساكنة التي يجيدها التحريك البرمجي.
MOVES = ["dolly_in", "pan_right", "dolly_out", "pan_left", "tilt_up", "orbit_left"]
base = lambda i: i if i in IMG or i in MAPS or i in CARDS else i.rstrip("bcde")
VP = ("slow cinematic camera move with natural motion: smoke, dust, banners, cloth, fire and horses moving; steady camera, "
      "no shake, no morphing, faces unchanged, no new people appearing")
EMOTION = {"ليلة الراية": "tension", "صباح المساحي": "revelation", "غطفان": "journey", "الرحى": "tension",
           "حادي القوم": "reflection", "مرحب": "action", "لمن الراية؟": "awe", "حيدرة": "action", "الباب": "revelation",
           "صباح الفتح": "awe"}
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
          "dust", "sand", "mist", "cloud", "march", "crowd", "soldier", "wind", "lamp", "candle", "storm", "collapse",
          "lantern", "branch", "arrow", "walk", "duel", "camel", "warrior", "sunlight")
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
        elif tg >= 120.0 and EMOTION[s["title"]] != "action" and not moving(IMG[img][0]):
            sh["kind"] = "kb3d"   # أمر المالك 2026-12-19: ما يحرّكه «مدار» بكفاءة (عمارة ساكنة، وثيقة، تفصيلة بلا عنصرٍ متحرّك) لا يُدفع فيه
        else:
            sh.update(kind="live", clip=sh["id"])
        shots.append(sh)
        tg += x["hold"] or words(x["text"]) * 0.46
# كل خريطة لقطات متتابعة لا يقطعها مشهد (لا عودة)، كل منها دون عشر ثوان: السهم يُرسم في لقطته ويبقى ظاهراً بعدها (shown)،
# والتقريب متصل بين اللقطات. وتبدأ من الجملة التي تسمّي ما عليها فتبلغ حصتها 5٪ من زمن الفيلم كما تشترط صيغته (D17)
import copy as _copy
_by = {x["id"]: x for x in shots}
def _maps(m, plan):
    """plan: [(معرّف، طبقات سبق رسمها، طبقات تُرسم الآن، أسماء سبقت، أسماء تظهر الآن)] بأرقام المواضع في MAP_SPEC."""
    z0, z1 = MAP_SPEC[m]["zoom"]
    for k, (i, l0, l1, b0, b1) in enumerate(plan):
        sp_ = _copy.deepcopy(MAP_SPEC[m])
        L_, B_ = sp_["layers"], sp_["labels"]
        sp_["zoom"] = [round(z0 + (z1 - z0) * (k + d) / len(plan), 4) for d in (0, 1)]
        sp_["layers"] = [dict(L_[a], shown=True) for a in l0] + [L_[a] for a in l1]
        sp_["labels"] = [dict(B_[a], shown=True) for a in b0] + [B_[a] for a in b1]
        x = _by[i]
        for f_ in ("clip", "video_prompt"):
            x.pop(f_, None)
        x.update(file=m + ".jpg", kind="map", emotion="map", map=sp_)
_maps("M02", [("S023", (), (0,), (), ()), ("S024", (0,), (), (), (0, 1, 2))])
# أسماء M01: ٠ خيبر، ١ الرجيع، ٢ المدينة، ٣ غطفان، ٤ الحرّة؛ والطبقات: ٠ مسير الجيش، ١ خروج غطفان
_maps("M01", [("S025", (), (), (), (0, 3, 2, 4)), ("S026", (), (0,), (0, 3, 2, 4), (1,)),
              ("S027", (0,), (1,), (0, 1, 2, 3, 4), ()), ("S028", (0, 1), (), (0, 1, 2, 3, 4), ())])
_used = {x["file"].split(".")[0] for x in shots}      # صورة لا لقطة لها لا تُطلب لها مراجعة بصرية (I16 وI63 بعد ضم الخرائط)
jw("shotlist.json", [x for x in sl if x["id"] in _used or not x["id"].startswith("I")])
jw("queue_items.json", [x for x in queue if not x["file"].startswith("images/I") or x["file"][7:-4] in _used])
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
# أوامر حركة مكتوبة باليد لكل لقطة لم تُحرَّك بعد (2026-12-22): الأمر المشتق من كلمات الوصف أخرج انفجارات رمل وتراباً يتساقط من الجدران
_END = (" One continuous take, natural real-time speed. Any dust is only a thin even haze: no dust bursts, no explosions, no sand pouring from walls. "
        "Nobody and nothing new enters, everyone keeps his clothes and helmet, all Muslims keep their backs to the camera, no morphing, no shake, no text")
VIDEO = {
 "S006": "static close shot; the helmeted man on the wall narrows his eyes and leans forward slightly, torchlight flickers on his face.",
 "S007": "slow push-in on the man leaning over the wall; he glances left and right, his breath shows in the cold air, one torch flickers, far campfires glimmer.",
 "S049": "very slow push-in, camera stays low and wide; the Muslim warrior takes one step and lifts his short sword, the armoured man at the gate stays far away at the same distance and size, his face in the shadow of the helmet.",
 "S054": "very slow push-in behind the walking man; he keeps exactly the same head cloth and dark tunic all along, takes calm steps toward the fortress, the cooking fire flickers.",
 "S081": "slow pull-back behind the climbing column; the men walk up the rocky path, the banner waves, the fortress gate stays fully shut and solid with no gap or light in it.",
 "S082": "slow lateral track to the right behind the climbing column; the men walk up the rocky path, the banner waves, the fortress gate stays fully shut and solid with no gap or light in it.",
 "S058": "slow push-in; the man shifts his feet and looks around uneasily, his grip tightens on the sword, the gate behind him stays shut, one torch flickers.",
 "S017": "slow push-in between the palm trunks at night; the kneeling camels chew and turn their heads slightly, the lying men breathe under their cloaks, palm fronds sway high above.",
 "S021": "slow lateral track along the ranks; the men shift their weight and tighten their grip, spear tips sway a little, the distant birds keep flying, soft pre-dawn light.",
 "S029": "slow steady push-in toward the shut wooden gate; only the two torch flames flicker and thin campfire smoke rises far away, the barred gate stays fully shut and solid, the sky keeps its colours.",
 "S030": "slow push-in behind the orchard wall; the archers draw and release once, a few arrows arc away toward the fortress and leave the frame.",
 "S038": "slow pull-back over the marching column under the stars; the camels and men keep walking forward at an even step, cloaks swaying.",
 "S059": "very slow pull-back; the plain dark banner waves in long calm folds from its upright spear pole, the pole stays planted, thin clouds drift, the empty plain and distant tents stay still.",
 "S060": "very slow push-in; the man passes a cloth once along the blade across his knees, the coals beside him glow and dim.",
 "S061": "slow lateral track across the stacked shields and helmets; firelight flickers over the dents, the seated men in the background breathe quietly.",
 "S067": "slow push-in; the messenger holds the tent curtain aside and leans in a little, morning light widens across the floor, the seated man stays still with his face hidden.",
 "S071": "slow push-in, low angle; the warrior raises the banner the last hand's breadth and holds it firm, the cloth opens in the wind, helmet and turban unchanged.",
 "S072": "slow lateral track to the right behind the warrior; he holds the banner steady, the cloth waves gently, the sun rises a little over the fortresses.",
 "S073": "slow pull-back from the warrior; he stands still holding the banner upright, the cloth waves gently, the dawn light and sky colours stay exactly as bright from the first frame to the last, no darkening.",
 "S074": "slow push-in past the warrior's shoulder toward the fortress; he keeps looking ahead at it with his back to the camera, the cloth waves gently.",
 "S087": "very slow push-in; the two men stand their ground and the distance between them never changes, the banner cloth stirs, the Muslim warrior lifts his sword point a little.",
 "S088": "slow lateral drift to the left behind the Muslim warrior's shoulder; the two men stand their ground and the distance between them never changes, Marhab lifts his sword a little.",
 "S090": "slow push-in; the two silhouetted duelists circle each other at sword's length, one feint and one parry with clean solid blades, the onlookers stay still.",
 "S091": "static camera; the two silhouetted duelists step toward each other once and stop with raised swords, the onlookers stay still.",
 "S094": "slow push-in; the armoured challenger strides three steps out of the gate and lifts his spear, the lone swordsman ahead waits without moving.",
 "S095": "slow lateral track; the armoured challenger seen from behind walks two steady steps forward and stops with his spear level, the distant swordsman lifts his blade and holds his ground, the two stay far apart, no blow lands.",
 "S097": "static close view; the gloved fist turns the sword a little and a glint of sunlight runs along the nicked edge, the blade keeps its shape.",
 "S099": "slow push-in through the dark passage toward the light; the four men stay pure black silhouettes with no features and walk forward at a calm even step, the open gate leaves stay still, thin haze glows behind them.",
 "S117": "very slow push-in over the valley at sunset; the thin smoke of the campfires rises, torches flicker, tiny distant people walk, the fortress walls and gate stay perfectly still.",
 "S118": "slow push-in from above into the courtyard; the small cooking fires flicker, the resting men breathe and one of them reaches toward the fire.",
 "S119": "slow lateral track above the courtyard; the fires flicker lower, dusk light fades gently, the resting men stay seated.",
 "S120": "slow push-in down the empty lane between the two ranks; the men stand still in place, cloaks and head cloths stir slightly, the plain banner at the far end waves.",
 "S121": "very slow pull-back; the warrior stands still holding the banner upright on the wall, the cloth waves gently against the sunset, campfire smoke rises far below.",
}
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
 {"id": "a", "title": "علي بن أبي طالب رضي الله عنه وراية خيبر",
  "thumb_text": "لمن الراية؟",
  "complement_reason": "العنوان يسمي البطل وعلته، والمصغرة تعرض ليلة الانتظار وسؤالها"},
 {"id": "b", "title": "مرحب يتحدى وعلي رضي الله عنه أرمد",
  "thumb_text": "من يبارزه؟",
  "complement_reason": "العنوان يسمي الخصمين، والمصغرة تعرض تحدي مرحب أمام حصنه ورجلا من ظهره يحمل الراية"},
 {"id": "c", "title": "هل حمل علي رضي الله عنه باب حصن خيبر",
  "thumb_text": "حمل الباب؟",
  "complement_reason": "العنوان يسأل عن الخبر الشائع، والمصغرة تعرض صورته المشهورة والفيلم يحكم بدرجته"},
]
THUMBS = [
 {"id": "a", "file": "thumb-a.jpg", "text": ["لمن الراية؟"], "source_asset": "images/I30.jpg",
  "concept": "رجال من ظهورهم في مجلس ليلي حول نار ينظرون إلى راية ملفوفة على رمح، والحصون السود خلفهم، جمر برتقالي على ليل أزرق",
  "evidence": ["سؤال الفيلم نفسه ولحظة قراره", "بشر في المصغرة (درس عمورية)", "اختبار لون ليلي دافئ"]},
 {"id": "b", "file": "thumb-b.jpg", "text": ["من يبارزه؟"], "source_asset": "images/I39.jpg",
  "concept": "مرحب بوجه ظاهر غاضب يصرخ متحديا رافعا سيفه أمام بوابة حصن حجري، وفي المقدمة محارب مسلم من ظهره يحمل راية داكنة، مواجهة نهارية عالية التباين",
  "evidence": ["مواجهة بطل وعدو بوجه منفعل (ذات السلاسل وجرجة والخندق)", "اسم البطل في العنوان", "كلمتان"]},
 {"id": "c", "file": "thumb-c.jpg", "text": ["حمل الباب؟"], "source_asset": "images/I45.jpg",
  "concept": "محارب من ظهره يرفع باب حصن خشبيا ضخما كالترس والسهام تنغرس فيه، وحصن أسود أمامه، غبار وضوء حاد",
  "evidence": ["الخبر الأشهر عند المنافسين (4 ملايين مشاهدة)", "سؤال يكمل العنوان ولا يكرره", "رجل في فعل واحد واضح"]},
]
TAIL = ("Keep it photoreal, matching the attached film still. Arabic letters must be correct, connected and right-to-left, "
        "bold white with a thick black outline, very large and readable on a phone screen. No other text, no logo, no episode "
        "number, no badge, no border. No woman, no blood, no crosses or religious symbols, and no Muslim face: every Muslim "
        "figure from behind. Output 1920x1080, 16:9, JPG under 2 MB.")
CHATGPT = {
 "a": "Using the attached film still images/I30.jpg, make a YouTube thumbnail, 1920x1080, 16:9. Night camp before dark "
      "hilltop fortresses: warriors seen from behind sitting around a campfire, all looking at a rolled plain dark war "
      "banner leaning on a spear in the firelight, orange embers against deep blue night. Put this exact Arabic text on "
      "one line in the upper left: «لمن الراية؟». " + TAIL,
 "b": "Using the attached film still images/I39.jpg, make a YouTube thumbnail, 1920x1080, 16:9. Marhab, the warrior chief "
      "of Khaybar, a towering bearded man in a plain iron helmet and mail, face visible, furious, roaring a challenge with "
      "his straight sword raised before the gate of a black stone fortress. In the left foreground a Muslim warrior seen "
      "from behind holds a plain dark war banner on a spear, facing him. Hard midday light, high contrast, dust in the air. "
      "Put this exact Arabic text on one line in the upper right third: «من يبارزه؟». " + TAIL,
 "c": "Using the attached film still images/I45.jpg, make a YouTube thumbnail, 1920x1080, 16:9. A Muslim warrior seen from "
      "behind lifting a huge iron-studded wooden fortress door in front of him like a shield, arrows striking and sticking "
      "in it, a black stone fortress ahead, dust and hard light. Put this exact Arabic text on one line at the top right: "
      "«حمل الباب؟». " + TAIL
}
for t_ in THUMBS:
    t_["chatgpt_prompt"] = CHATGPT[t_["id"]]
    ASSET_ITEMS.append({"file": "thumbs/%s" % t_["file"], "size": [1920, 1080], "prompt": CHATGPT[t_["id"]]})
jw("titles.json", {"hero": "علي", "pairs": TITLES})
jw("thumbs.json", {"thumbs": THUMBS})

SN = "https://sunnah.com/"
DESC = ("ليلة على أبواب خيبر قال فيها النبي ﷺ: لأعطين الراية غدا رجلا يحب الله ورسوله. فبات الجيش يسأل: لمن الراية؟ وعلي بن أبي طالب رضي الله عنه في خيمته يشتكي عينيه.\n"
        "قصة غزوة خيبر من صباح المساحي إلى مبارزة مرحب، ومصرع عامر بن الأكوع رضي الله عنه، وحكم خبر باب خيبر الشائع بدرجته.\n\n"
        "{CHAPTERS}\n\n"
        "المصادر:\n"
        "[أ] صحيح البخاري، كتاب المغازي، باب غزوة خيبر: 4196، 4197، 4206، 4209، 4210.\n"
        "[ب] صحيح مسلم: 1807 (حديث سلمة بن الأكوع الطويل)، و2405.\n"
        "[ج] البداية والنهاية، لابن كثير رحمه الله، غزوة خيبر (فيه روايات ابن إسحاق والبيهقي وحكمه عليها).\n"
        "[د] تاريخ الإسلام، للذهبي رحمه الله، المغازي، 2/ 412.\n"
        "[هـ] مجموع الفتاوى، لابن تيمية رحمه الله، 4/ 493.\n\n"
        "درجة كل خبر:\n"
        "١. «لأعطين هذه الراية غدا رجلا…»، وبات الناس يدوكون، ورمد صاحب الراية وبرؤه، و«انفذ على رسلك… حمر النعم»: [أ] 4210. ثابت.\n"
        "٢. الوصول ليلا، وخروجهم بالمساحي والمكاتل، و«محمد والخميس»، و«الله أكبر خربت خيبر»: [أ] 4197 و4198. ثابت.\n"
        "٣. حداء عامر بن الأكوع ليلا، والمخمصة الشديدة، ثم فتح خيبر: [أ] 4196. ثابت.\n"
        "٤. نزول الجيش بالرجيع بين خيبر وغطفان، ورجوع غطفان لحسٍّ سمعوه خلفهم: ابن إسحاق بلاغا، في [ج]. محتمل.\n"
        "٥. حصن ناعم أول ما فُتح، ومقتل محمود بن مسلمة برحى ألقيت عليه: ابن إسحاق، في [ج]. محتمل.\n"
        "٦. مرحب ورجزه، ومبارزة عامر وسيفه الذي رجع عليه، و«بل له أجره مرتين»، وسلمة يقود صاحب الراية وهو أرمد، ورجز «أنا الذي سمتني أمي حيدره»، وصرع مرحب والفتح على يدي علي رضي الله عنه: [ب] 1807. ثابت.\n"
        "٧. قول عمر رضي الله عنه «ما أحببت الإمارة إلا يومئذ»، و«امش ولا تلتفت»، و«على ماذا أقاتل الناس؟»: [ب] 2405. ثابت.\n"
        "٨. التترس بباب الحصن وعجز ثمانية عن قلبه: ابن إسحاق عن «بعض أهله» عن أبي رافع. قال ابن كثير رحمه الله في [ج]: فيه جهالة وانقطاع ظاهر، وقال الذهبي رحمه الله في [د]: منقطع. ضعيف مشهور.\n"
        "٩. «لم يحمله أربعون رجلا»: البيهقي من طريق ليث بن أبي سليم عن جابر، وليث ضعيف، وقال الذهبي رحمه الله في ميزان الاعتدال: هذا منكر. ضعيف جدا.\n"
        "١٠. أن قاتل مرحب محمد بن مسلمة، والشجرة بينهما: ابن إسحاق عن جابر، في [ج]. مرجوح أمام رواية مسلم.\n"
        "١١. التخلف في المدينة للرمد ثم لحوقه: [أ] 4209. ثابت.\n"
        "١٢. عدد الجيش نحو ألف وأربعمائة هم أهل الحديبية: [ب] 1807. ثابت.\n"
        "١٣. خيبر حصون متفرقة ومزارع لا مدينة بسور واحد: [هـ]. ثابت.\n"
        "١٤. ضربة سلمة في ساقه يوم خيبر ونفثات النبي ﷺ فيها: [أ] 4206. ثابت.\n\n"
        "روابط الأحاديث: " + SN + "bukhari:4210 · " + SN + "bukhari:4197 · " + SN + "bukhari:4196 · " + SN + "muslim:1807a · "
        + SN + "muslim:2405\n\n"
        "مشاهد خيبر هنا مرسومة بالذكاء الاصطناعي تقريباً للمكان والزمن؛ لا يُصوَّر فيها النبي ﷺ بأي هيئة، وأصحابه رضي الله عنهم من ظهورهم أو ظلالهم.\n\n"
        "#غزوة_خيبر #خيبر #مرحب")
BK = "صحيح البخاري"; MS = "صحيح مسلم"; IK = "البداية والنهاية لابن كثير"
CLAIMS = {
 "K1": {"text": "لأعطين هذه الراية غدا، وبات الناس يدوكون، ورمد علي وبرؤه، وانفذ على رسلك وحمر النعم", "book": BK,
        "volume": "5", "page": "134", "hadith": "4210", "url": SN + "bukhari:4210", "grade": "ثابت"},
 "K2": {"text": "الوصول ليلا، والمساحي والمكاتل، ومحمد والخميس، والله أكبر خربت خيبر", "book": BK, "volume": "5",
        "page": "130", "hadith": "4197–4198", "url": SN + "bukhari:4197", "grade": "ثابت"},
 "K3": {"text": "حداء عامر بن الأكوع، والمخمصة الشديدة، وفتح خيبر", "book": BK, "volume": "5", "page": "130",
        "hadith": "4196", "url": SN + "bukhari:4196", "grade": "ثابت"},
 "K4": {"text": "النزول بالرجيع بين خيبر وغطفان ورجوع غطفان", "book": IK, "volume": "4", "page": "غزوة خيبر",
        "grade": "محتمل", "note": "ابن إسحاق بلاغا (فبلغني)",
        "url": "https://ar.wikisource.org/wiki/البداية_والنهاية/الجزء_الرابع/سنة_سبع_من_الهجرة_غزوة_خيبر_في_أولها"},
 "K5": {"text": "حصن ناعم أول ما فتح، ومقتل محمود بن مسلمة برحى", "book": IK, "volume": "4", "page": "غزوة خيبر",
        "grade": "محتمل", "note": "ابن إسحاق من رواية يونس بن بكير",
        "url": "https://ar.wikisource.org/wiki/البداية_والنهاية/الجزء_الرابع/سنة_سبع_من_الهجرة_غزوة_خيبر_في_أولها"},
 "K6": {"text": "مرحب ورجزه، ومبارزة عامر، وله أجره مرتين، وسلمة يقود عليا، ورجز علي، وقتل مرحب والفتح على يديه",
        "book": MS, "volume": "3", "page": "1433", "hadith": "1807", "url": SN + "muslim:1807a", "grade": "ثابت"},
 "K7": {"text": "ما أحببت الإمارة إلا يومئذ، وامش ولا تلتفت، وعلى ماذا أقاتل الناس", "book": MS, "volume": "4",
        "page": "1871", "hadith": "2405", "url": SN + "muslim:2405", "grade": "ثابت"},
 "K8": {"text": "تترس علي بباب الحصن وعجز ثمانية عن قلبه", "book": "تاريخ الإسلام للذهبي", "volume": "2",
        "page": "412", "grade": "ضعيف مشهور", "note": "ابن إسحاق عن بعض أهله عن أبي رافع: جهالة وانقطاع (ابن كثير)",
        "url": "https://islamqa.info/ar/answers/442702"},
 "K9": {"text": "لم يحمله أربعون رجلا", "book": "ميزان الاعتدال للذهبي", "volume": "5", "page": "39",
        "grade": "ضعيف جدا", "note": "ليث بن أبي سليم ضعيف، وقال الذهبي: هذا منكر",
        "url": "https://islamqa.info/ar/answers/442702"},
 "K10": {"text": "أن قاتل مرحب محمد بن مسلمة والشجرة بينهما", "book": IK, "volume": "4", "page": "غزوة خيبر",
         "grade": "مرجوح", "note": "ابن إسحاق عن جابر، ورواية مسلم أصح",
         "url": "https://ar.wikisource.org/wiki/البداية_والنهاية/الجزء_الرابع/سنة_سبع_من_الهجرة_غزوة_خيبر_في_أولها"},
 "K11": {"text": "تخلف علي لرمده ثم لحوقه", "book": BK, "volume": "5", "page": "134", "hadith": "4209",
         "url": SN + "bukhari:4209", "grade": "ثابت"},
 "K12": {"text": "أهل الحديبية أربع عشرة مائة", "book": MS, "volume": "3", "page": "1433", "hadith": "1807",
         "url": SN + "muslim:1807a", "grade": "ثابت"},
 "K13": {"text": "خيبر حصون متفرقة ومزارع، في النطاة والشق والكتيبة", "book": "مجموع الفتاوى لابن تيمية",
         "volume": "4", "page": "493", "grade": "ثابت"},
 "K15": {"text": "إنه لجاهد مجاهد قل عربي مشى بها مثله", "book": BK, "volume": "5", "page": "130",
         "hadith": "4196", "url": SN + "bukhari:4196", "grade": "ثابت"},
 "K16": {"text": "خروج ياسر أخي مرحب بعده ومبارزة الزبير له", "book": IK, "volume": "4", "page": "غزوة خيبر",
         "url": "https://ar.wikisource.org/wiki/البداية_والنهاية/الجزء_الرابع/سنة_سبع_من_الهجرة_غزوة_خيبر_في_أولها", "grade": "في السيرة",
         "note": "ابن إسحاق: زعم هشام بن عروة، مرسل"},
 "K17": {"text": "خرج علي بالراية يهرول حتى ركزها تحت الحصن فاطلع رجل من رأس الحصن فقال من أنت", "book": IK,
         "volume": "4", "page": "غزوة خيبر",
         "url": "https://ar.wikisource.org/wiki/البداية_والنهاية/الجزء_الرابع/سنة_سبع_من_الهجرة_غزوة_خيبر_في_أولها",
         "grade": "في السيرة", "note": "ابن إسحاق عن بريدة بن سفيان عن أبيه عن سلمة بن الأكوع"},
 "K18": {"text": "مرحب وعليه مغفر يماني وحجر قد ثقبه مثل البيضة على رأسه", "book": IK, "volume": "4", "page": "غزوة خيبر",
         "url": "https://ar.wikisource.org/wiki/البداية_والنهاية/الجزء_الرابع/سنة_سبع_من_الهجرة_غزوة_خيبر_في_أولها",
         "grade": "في السيرة", "note": "البيهقي في الدلائل عن بريدة"},
 "K14": {"text": "ضربة سلمة في ساقه يوم خيبر والنفثات الثلاث", "book": BK, "volume": "5", "page": "133",
         "hadith": "4206", "url": SN + "bukhari:4206", "grade": "ثابت"},
}
jw("claims.json", CLAIMS)
publish = {"slug": "khaybar", "genre": "battle", "hero": "علي بن أبي طالب", "topic": "غزوة خيبر", "theatre": "خيبر",
           "publicNow": False, "reels_required": 0,
           "thumbs": [{"bg": "I30", "l1": "لمن الراية؟"}, {"bg": "I39", "l1": "من يبارزه؟"}, {"bg": "I45", "l1": "حمل الباب؟"}],
           "film": {"title": TITLES[0]["title"], "title_b": TITLES[1]["title"], "title_c": TITLES[2]["title"],
                    "description": DESC,
                    "tags": ["غزوة خيبر", "خيبر", "علي بن أبي طالب", "مرحب", "علي ومرحب", "باب خيبر",
                             "لأعطين الراية غدا", "عامر بن الأكوع", "سلمة بن الأكوع", "معارك الإسلام", "السيرة النبوية"]},
           "series": "معارك كبرى في تاريخ الإسلام", "playlistId": "PLflcHRNK3nKM",
           "publishAt": "2026-12-26T17:00:00Z"}   # أقرب موعد علن يجيزه G15 (ستة أيام بعد عمّورية). الرفع خاص بـprivate_all فلا يُجدول
jw("publish.json", publish)

CTA_PCT = round(100 * at("فاشترك وفعل الجرس") / RUNTIME, 1)
BRIDGE_PCT = round(100 * at("فشاهد أيضا فيلمنا عن الخندق") / RUNTIME, 1)
# بعد توليد الصوت تُكتب المواضع والمدة المقيسة من av_timeline.json لا تقدير عدد الكلمات (قياس 2026-12-22: 707.0 ث)
CTA_PCT, BRIDGE_PCT, FILM_MIN = 47.8, 54.2, 11.8
CLS = {"وثائق_وبطاقات": {"I28", "C01", "C02", "I26", "I42", "I05", "I25"},
       "آثار_ومواقع": {"I13", "I18", "I33", "I35", "I44", "I48", "I49"},
       "اشتباك": {"I17", "I19", "I23", "I24", "I39", "I40", "I41", "I43", "I45", "I47", "I38", "I64", "I75", "I76", "I77"},
       "خرائط": {"M01", "M02"},
       "مجلس_قرار": {"I03", "I06", "I30", "I31", "I32", "I34", "I29", "I04", "I27", "I51", "I46", "I50", "I02", "I22", "I33", "I35", "I36", "I01", "I70", "I71", "I73", "I74"},
       "مسير_وحركة": {"I07", "I08", "I09", "I10", "I11", "I12", "I14", "I16", "I21", "I22", "I37", "I20", "I62", "I66", "I72"}}
mixs = {k: 0.0 for k in CLS}
mixs["طبيعة_وأجواء"] = 0.0
for x in shots:
    k = next((c for c, ids in CLS.items() if x["file"].split(".")[0] in ids), "طبيعة_وأجواء")
    mixs[k] += dur(x)
mix = {k: round(100 * v / tot) for k, v in mixs.items() if v}
mix[max(mix, key=mix.get)] += 100 - sum(mix.values())
plan = {
 "channel": "history", "slug": "khaybar", "format": "تحليل_قرار",
 "topic": "غزوة خيبر سنة 7هـ: ليلة الراية ومبارزة علي ومرحب",
 "angle": "سؤال ليلة واحدة «لمن الراية غدا؟» يُحمل من أول ثانية، والحدث يُروى رجوعاً من صباح المساحي إلى صباح الراية، ثم يُحكم في خبر الباب الشائع",
 "central_question": "لمن تُعطى الراية التي يفتح الله على يدي صاحبها، ولماذا رجل أرمد كاد يتخلف",
 "structure": ["خطاف_لحظة_قرار: ليلة الراية والبطل في خيمته", "سؤال_البدائل: لمن الراية غدا",
               "سياق_القرار: صباح المساحي والحصون", "خطة_لم_تُنفذ: مدد غطفان الذي رجع", "ضغط_الوقت: الرحى والجوع",
               "كلفة_كل_بديل: مصرع عامر أمام مرحب", "بدائل_مطروحة: كلهم يرجوها حتى عمر رضي الله عنه",
               "لحظة_القرار: أين علي بن أبي طالب", "عواقب_مباشرة: حيدرة ومرحب والفتح",
               "إعادة_شد: خبر الباب وقاتل مرحب بدرجاتهما", "حكم_القرار: الراية للرجل الذي كاد يتخلف"],
 "duration_min": FILM_MIN,
 "hero": "علي", "era": "العهد النبوي", "theatre": "خيبر في الحجاز",
 "thumbnail_class": "مجلس_قرار", "opening_form": "لحظة_قرار",
 "cta_position_pct": CTA_PCT, "bridge_position_pct": BRIDGE_PCT,
 "performance": {"tone": "مهيب ثقيل بوقفات، يشتد في المبارزتين بلا صراخ", "rhythm": "متأنٍّ في الليل، أشد في المبارزة، هادئ في الحكم"},
 "shot_mix": mix,
 "title": TITLES[0]["title"], "titles": [x["title"] for x in TITLES[1:]],
 "thumbnail_concept": THUMBS[0]["concept"],
 "description_opening": DESC.split("\n")[0],
}
jw("film_plan.json", plan)

cards = [
 ("لأعطين الراية غدا رجلا يحب الله ورسوله", "صحيح البخاري", "5", "134", "ثابت", "لأعطين الراية غدا رجلا يحب"),
 ("فنفث فيه ثلاث نفثات فما اشتكيتها حتى الساعة", "صحيح البخاري", "5", "133", "ثابت", "فما اشتكيتها حتى الساعة"),
 ("فطاح ترسه فتناول بابا كان عند الحصن فترس به", "البداية والنهاية", "4", "غزوة خيبر", "ضعيف مشهور", "فتناول بابا عند الحصن"),
]
for i, (claim, book, vol, page, grade, voice) in enumerate(cards):
    ref = ("%s %s/%s" % (bare(book), vol, page)) if page[0].isdigit() else bare(book)
    ASSET_ITEMS.append({"file": "cards/c%d.png" % (i + 1), "size": [1536, 512], "prompt": CARD_PANEL + (
        ". Inside, right-aligned: first line in cream Naskh «%s»; second line in bold gold Kufi «%s»; on the left a small "
        "pill tag in %s with white text «%s»" % (bare(claim), ref, "muted red" if grade.startswith("ضعيف") else "dark green", grade))})
jw("asset_items.json", ASSET_ITEMS)

# مواضع البصمة ومدتها من الصوت الفعلي متى وُجد مطابقًا للنص (block_times.json)، لا من تقدير الكلمات
import cta_gate as _cta
_mb = _cta.film_blocks(_cta.attach_measured(P, [dict(x) for x in blocks]))
if _mb and all("_t" in x for x in _mb):
    _ms, RUNTIME = {x["id"]: x["_t"] for x in _mb}, round(_mb[-1]["_end"])
    def at(voice):
        v = plain(voice)
        return next(round(_ms[x["id"]] + 0.5, 1) for x in blocks if v in plain(x["text"]))
fp = {"runtime_s": RUNTIME, "kind": "battle",
      "source_cards": [{"at_s": at(v), "dur_s": 3, "claim": c, "book": bk, "volume": vo, "page": pg, "grade": g,
                        "voice": v, "asset": "cards/c%d.png" % (i + 1)} for i, (c, bk, vo, pg, g, v) in enumerate(cards)],
      "weak_reports_kept": ["فتناول بابا كان عند الحصن"],
      "early_visual": [{"at_s": at("حصون متفرقة بين النخيل"), "dur_s": 4, "kind": "خريطة"},
                       {"at_s": at("فنزل الجيش بوادي الرجيع"), "dur_s": 4, "kind": "خريطة"}],
      "comparisons": [{"at_s": at("لكن الخبر الأول في سنده"), "dur_s": 6,
                       "reports": ["قصة الباب عن أبي رافع: في سندها مجهول وانقطاع", "أربعون رجلا عن جابر: منكر"],
                       "preferred": "حكم بدرجات", "why": "سند كل خبر بحكم أئمة الحديث", "asset": "cards/cmp_C01.png"},
                      {"at_s": at("والأصح إسنادا"), "dur_s": 5,
                       "reports": ["صحيح مسلم: علي ضرب مرحبا", "سيرة ابن إسحاق: محمد بن مسلمة"],
                       "preferred": "الأصح", "why": "رواية مسلم أصح إسنادا", "asset": "cards/cmp_C02.png"}],
      "myth_segment": {"at_s": at("وبعد هذا اليوم اشتهرت قصة أخرى"), "dur_s": 12,
                       "myth": "اقتلع علي باب خيبر وتترس به ولم يحمله أربعون رجلا",
                       "why_dropped": "خبر أبي رافع فيه مجهول وانقطاع، وخبر جابر من طريق ليث وهو ضعيف وقال الذهبي منكر"},
      "maps": [{"at_s": at("فنزل الجيش بوادي الرجيع"), "dur_s": 5, "battle": "خيبر", "movement": "مسير الجيش إلى الرجيع وعزل غطفان",
                "asset": "images/M01.jpg"},
               {"at_s": at("والكتيبة"), "dur_s": 5, "battle": "خيبر",
                "movement": "حصون خيبر الثلاث", "asset": "images/M02.jpg"},
               {"at_s": at("وصلوا إلى خيبر ليلا"), "dur_s": 5, "battle": "خيبر", "movement": "مسير الجيش من المدينة إلى خيبر",
                "asset": "images/M01.jpg"},
               {"at_s": at("تتابعت الحصون"), "dur_s": 5, "battle": "خيبر", "movement": "سقوط الحصون حصنا بعد حصن",
                "asset": "images/M02.jpg"}]}
jw("fingerprint.json", fp)

REV = "Claude — مراجعة 2026-12-21 على نصوص الصحيحين في سنة دوت كوم والبداية والنهاية"
jw("lexical_review.json", {"direction": [
 {"text": "أن الذي بارز مرحبا هو محمد بن مسلمة", "verb": "بارز", "subject": "محمد بن مسلمة", "object": "مرحب", "source": "ابن إسحاق عن جابر، البداية والنهاية", "reviewer": REV},
 {"text": "فمات شهيدا", "verb": "مات", "subject": "محمود بن مسلمة", "object": "-", "source": "البداية والنهاية، غزوة خيبر", "reviewer": REV},
 {"text": "فرجع عليه سيفه، فمات منه", "verb": "رجع", "subject": "سيف عامر بن الأكوع", "object": "عامر نفسه", "source": "مسلم 1807؛ البخاري 4196", "reviewer": REV},
 {"text": "فضربه علي رضي الله عنه على رأسه فصرعه", "verb": "صرع", "subject": "علي بن أبي طالب", "object": "مرحب ملك خيبر", "source": "مسلم 1807", "reviewer": REV},
]})
print("✅ %d صورة · %d لقطة · CTA عند %.0f٪ · الجسر عند %.0f٪" % (len(IMG), len(shots), CTA_PCT, BRIDGE_PCT))


def bid(phrase):
    v = plain(phrase)
    for x in blocks:
        if v in plain(x["text"]):
            return x["id"]
    raise SystemExit("إشارة بلا كتلة: " + phrase)


# ── ورقة المؤثّرات: افتتاح بنار المعسكر ليلاً وهمس الرجال، لا بالحفيف والارتطام المعتادين ─────────
CUES = [  # كثافة أمر المالك 2026-12-21: أكثر من 5 إشارات في الدقيقة، كلٌّ في موضعه، والمهيب للكشف والقرار والمصرع
 ("d_001", "night", None, "ليل المعسكر أمام الحصون السود", "الافتتاح: ليل ثقيل حول خيمة", {"dur": 6, "level": -25}),
 ("d_001", "tent", "خيمته", None, "قماش الخيمة في الريح", {}),
 ("d_002", "fire", None, "نيران المعسكر بين الخيام", "جيش لا ينام حول النار", {"dur": 9, "level": -24}),
 ("d_003", "boom", "حصون", None, "كشف الحصون السود: الضربة المهيبة الأولى", {}),
 ("d_004", "whoosh", "مرحب", None, "ظهور مرحب على الباب", {}),
 ("d_005", "sword_clash", "فارتد", None, "السيف الذي ارتد", {}),
 ("d_007", "crowd", "يدوكون", None, "همس الرجال طوال الليل", {"dur": 7, "level": -25}),
 ("d_008", "heartbeat", "الأرمد", None, "سؤال الرجل الأرمد", {}),
 ("d_009", "rumble", None, "سماء ثقيلة فوق المعسكر قبل الحكاية", "شدّ قبل الرجوع إلى أول الطريق", {"dur": 5}),
 ("d_010", "gallop", "فلحق", None, "اللاحق بالجيش على راحلته", {"dur": 6}),
 ("d_011", "marching", "جيش", None, "مسير ألف وأربعمائة", {"dur": 7}),
 ("d_012", "desert", "ليلا", None, "ليل الصحراء عند الوصول", {"dur": 10, "level": -25}),
 ("d_013", "birds", None, "طيور الفجر فوق النخيل", "صباح الزراع", {"dur": 7, "level": -27}),
 ("d_013", "footsteps", "بمساحيهم", None, "خطى الزراع إلى الحقول", {}),
 ("d_014", "crowd", "فصاحوا", None, "فزع الزراع", {"dur": 4, "level": -21}),
 ("d_016", "gate", "الأبواب", None, "إغلاق باب الحصن", {}),
 ("d_017", "desert", "النخيل", None, "ريح الواحة بين الحصون", {"dur": 8, "level": -26}),
 ("d_018", "whoosh", "النطاة", None, "الانتقال إلى الخريطة", {}),
 ("d_019", "camels", "غطفان", None, "إبل غطفان في مضاربها", {}),
 ("d_020", "marching", "الجيش", None, "الجيش ينزل الرجيع", {"dur": 5}),
 ("d_021", "hooves", "حسا", None, "الحس الذي سمعته غطفان خلفها", {}),
 ("d_022", "gallop", "فرجعوا", None, "غطفان ترجع على أعقابها", {"dur": 5}),
 ("d_023", "wind", "وحدها", None, "خيبر وحدها", {"dur": 5, "level": -27}),
 ("d_024", "arrows", "الحصار", None, "أول السهام على الحصون", {}),
 ("d_024", "battle", "الحصار", None, "الحصار حصنا بعد حصن", {"dur": 6, "level": -25}),
 ("d_025", "gate", "فتح", None, "فتح حصن ناعم", {}),
 ("d_026", "debris", "رحى", "حجارة الرحى تهوي من أعلى الحصن", "الرحى تهوي", {}),
 ("d_027", "wind", "جوع", None, "الجوع في المعسكر", {"dur": 5, "level": -27}),
 ("d_028", "boom", "يكسر", None, "من يكسر هذا الباب: الضربة المهيبة", {}),
 ("d_029", "night", "الليل", None, "ليل المسير والحداء", {"dur": 9, "level": -26}),
 ("d_029", "camels", "يحدو", None, "الإبل تسير على الحداء", {}),
 ("d_030", "marching", None, "الجيش يسير ليلا على الحداء", "خطى الجيش تحت الرجز", {"dur": 9, "level": -28}),
 ("d_032", "crowd", "صيح", None, "الصياح في الرجز", {"dur": 4, "level": -25}),
 ("d_035", "heartbeat", "يومه", None, "متى يأتي يومه", {}),
 ("d_036", "sword_draw", "بسيفه", None, "مرحب يخرج بسيفه", {}),
 ("d_038", "armor", "السلاح", None, "شاكي السلاح", {}),
 ("d_039", "battle", "الحروب", None, "الحرب تلتهب", {"dur": 5, "level": -26}),
 ("d_041", "footsteps", "فبرز", None, "عامر يبرز", {}),
 ("d_042", "sword_clash", "ضربتين", None, "الضربتان", {}),
 ("d_043", "impact", "فرجع", None, "السيف الذي رجع على صاحبه", {}),
 ("d_044", "crowd", "نفر", None, "قول النفر", {"dur": 3, "level": -25}),
 ("d_045", "wind", None, "ريح خافتة وسلمة يبكي", "حزن سلمة", {"dur": 7, "level": -28}),
 ("d_048", "boom", "الآن", None, "من يخرج إليه الآن", {}),
 ("d_050", "night", "الليلة", None, "ليلة الانتظار", {"dur": 9, "level": -26}),
 ("d_050", "fire", None, "نيران المعسكر في ليلة الراية", "ليلة الراية", {"dur": 9, "level": -26}),
 ("d_052", "tent", "خيمته", None, "علي في خيمته", {}),
 ("d_053", "crowd", None, "رجال يتطاولون حول النار", "كل يرجوها", {"dur": 5, "level": -27}),
 ("d_054", "breath", "فتساورت", None, "التطاول للراية", {}),
 ("d_055", "whoosh", "عمرو", None, "الجسر إلى فيلم الخندق", {}),
 ("d_058", "footsteps", "يقوده", None, "سلمة يقود عليا", {}),
 ("d_059", "wind", None, "ريح الصباح الخفيفة على المعسكر", "لحظة البرء", {"dur": 8, "level": -28}),
 ("d_060", "boom", "الراية", None, "إعطاء الراية: الذروة", {}),
 ("d_060", "banner", "الراية", None, "الراية تنفتح في الريح", {"dur": 6, "level": -25}),
 ("d_063", "wind", None, "ريح الصباح على الراية المرفوعة", "سؤال علي قبل المسير", {"dur": 10, "level": -28}),
 ("d_066", "footsteps", "امش", None, "امش ولا تلتفت", {}),
 ("d_067", "wind", "وقف", None, "وقف ولم يلتفت", {"dur": 3, "level": -28}),
 ("d_070", "debris", "حجارة", None, "ركز الراية في الحجارة", {}),
 ("d_071", "wind", None, "ريح فوق سور الحصن العالي", "من أنت", {"dur": 7, "level": -26}),
 ("d_072", "crowd", "ينتظره", None, "صفان ينتظران", {"dur": 4, "level": -24}),
 ("d_073", "whoosh", "مرحب", None, "مرحب يخرج", {}),
 ("d_074", "armor", "مغفر", None, "المغفر اليماني", {}),
 ("d_078", "rumble", "وجها", None, "الرجلان وجها لوجه", {"dur": 5}),
 ("d_079", "sword_clash", "فضربه", None, "الضربة", {}),
 ("d_079", "boom", "فصرعه", None, "المصرع: الضربة المهيبة", {}),
 ("d_080", "armor", "ياسر", None, "ياسر يخرج للمبارزة", {}),
 ("d_081", "sword_clash", "فصرعه", None, "الزبير يصرع ياسرا", {}),
 ("d_083", "gate", "الفتح", None, "باب الحصن يفتح", {}),
 ("d_083", "crowd", "الفتح", None, "الجيش يدخل", {"dur": 6, "level": -22}),
 ("d_085", "whoosh", "قصة", None, "الانتقال إلى الخبر الشائع", {}),
 ("d_086", "impact", "بابا", None, "الباب في الخبر الشائع", {}),
 ("d_087", "rumble", "يقلبوه", None, "ثقل الباب في الخبر", {"dur": 4}),
 ("d_089", "page", "سنده", None, "تقليب الإسناد", {}),
 ("d_090", "quill", "منكر", None, "حكم المنكر", {}),
 ("d_092", "sword_draw", "الموتور", None, "محمد بن مسلمة يستل سيفه", {}),
 ("d_093", "wind", "شجرة", None, "ريح في أغصان الشجرة القديمة", {"dur": 6, "level": -26}),
 ("d_094", "sword_clash", "بسيفه", None, "السيفان يقطعان الأغصان", {}),
 ("d_096", "quill", None, "مخطوط مفتوح بحكم الإسناد", "الأصح إسنادا", {}),
 ("d_097", "wind", None, "ريح هادئة فوق الحصن المفتوح", "ما هو أعظم", {"dur": 8, "level": -27}),
 ("d_098", "banner", None, "الراية تخفق فوق الحصن", "الشهادة التي قيلت", {"dur": 7, "level": -26}),
 ("d_099", "boom", "تتابعت", None, "سقوط الحصون كلها", {}),
 ("d_099", "gate", "فتح", None, "آخر الأبواب", {"offset": 3.2}),
 ("d_100", "impact", "بضربة", None, "ضربة سلمة", {}),
 ("d_102", "fire", "نيرانا", None, "نيران مساء الفتح", {"dur": 10, "level": -24}),
 ("d_102", "crowd", "الناس", None, "سمر الجيش بعد الفتح", {"dur": 5, "level": -27}),
 ("d_104", "night", "ليلة", None, "تلك الليلة", {"dur": 5, "level": -27}),
 ("d_105", "wind", None, "ريح الليل فوق المعسكر الهادئ", "الحكم على القرار", {"dur": 10, "level": -28}),
 ("d_106", "fire", None, "جمر آخر نيران المعسكر", "الختام", {"dur": 7, "level": -28}),
]
KEY = [bid("أنا الذي سمتني أمي حيدره"), bid("بل له أجره مرتين"), bid("خير لك من أن يكون لك حمر النعم")]
cues = []
for i, (ph, ev, anc, vis, why, extra) in enumerate(CUES, 1):
    c = {"id": "c%02d" % i, "block": ph if ph.startswith("d_") else bid(ph), "event": ev, "why": why}
    if anc:
        c["anchor"] = anc
    if vis:
        c["visual"] = vis
    c.update(extra)
    cues.append(c)
jw("sfx_cues.json", {"key_blocks": KEY, "cues": cues})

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

# ── توجيه الراوي: مهيب ثقيل بوقفات في كل الكتل (درس عمّورية 2026-12-21؛ الخندق الناجح «deep, grave and epic»)
_LANG = ("Language: clear classical Arabic (fusha), every case ending exactly as voweled.\n"
         "Read ONLY the transcript below. Do not read these notes aloud.")
_HEAD = "# AUDIO PROFILE: an Arabic historical documentary narrator with a deep, mature, commanding voice.\n"
STYLES = {
    "epic": _HEAD + "## THE SCENE: a night before a battle at the fortresses of Khaybar; an army waits for a banner.\n"
            "### DIRECTOR'S NOTES\nStyle: deep, grave and epic; weighty and majestic, every sentence lands.\n"
            "Pace: measured and unhurried, with a real pause at every ellipsis and full stop.\n" + _LANG,
    "duel": _HEAD + "## THE SCENE: two champions face each other before a fortress gate.\n"
            "### DIRECTOR'S NOTES\nStyle: grave and tense, low and controlled, rising intensity toward the blow, never shouting; "
            "the war chants recited with weight.\nPace: measured, tightening slightly in the duel, with pauses before each blow.\n" + _LANG,
    "solemn": _HEAD + "## THE SCENE: the verdict on famous reports, and the morning after the victory.\n"
              "### DIRECTOR'S NOTES\nStyle: solemn, grave and dignified; calm authority, let the last lines resonate.\n"
              "Pace: slow and unhurried.\n" + _LANG,
}
_DUEL = {"مرحب", "حيدرة"}
_SOLEMN = {"الباب", "صباح الفتح"}
_secs = json.loads((P / "sections.json").read_text(encoding="utf-8"))
_bs, _cur = {}, None
_starts = {s["id"]: s["title"] for s in _secs}
for x in blocks:
    if x["id"] in _starts:
        _cur = _starts[x["id"]]
    _bs[x["id"]] = "duel" if _cur in _DUEL else ("solemn" if _cur in _SOLEMN else "epic")
jw("casting.json", {
    "series": "khaybar",
    "narrator": {"voice": "Charon", "style": "epic", "styles": STYLES,
                 "reason": "الصوت الرسمي المقفول للقناة (ops/locks.json). توجيه مهيب ثقيل متمهّل بوقفات كما في الخندق الناجح، لا فضولي سريع كعمّورية التي فشلت؛ يشتد في المبارزتين بلا صراخ ويهدأ في الحكم والختام."},
    "characters": {}, "blocks": {}, "block_styles": _bs,
    "samples": {"status": "agent-chosen", "notes": "لا متكلم مستقل: كل الأقوال والأراجيز يرويها الراوي بصيغة الحكاية، ولا يُمثَّل صوت النبي ﷺ، ولا صوت امرأة."},
})
import subprocess as _sp, sys as _sys
_T = P.parents[2] / "tools" / "casting.py"
for _c in (["md"], ["apply"]):
    _r = _sp.run([_sys.executable, str(_T), _c[0], str(P)], capture_output=True, text=True)
    print(_r.stdout.strip() or _r.stderr.strip())
    if _r.returncode:
        raise SystemExit("⛔ casting " + _c[0])
