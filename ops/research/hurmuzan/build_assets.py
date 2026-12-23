# -*- coding: utf-8 -*-
# يُنفَّذ من build.py بعد بناء الكتل (يرث S وblocks وsections وjw وat وwords وSEC وRUNTIME وP وHERE).
exec((HERE / "images.py").read_text(encoding="utf-8"))
bible = {
    "look": "cinematic historical documentary still, photoreal, palette of deep river teal, warm mudbrick and night indigo with one "
            "restrained accent of royal gold on the captive's crown and robe, soft 35mm film grain, gentle halation, high dynamic "
            "range, crisp micro-detail, native 16:9 composition",
    "motif": "the captive's gold crown: gleaming at first, lying on a palm mat at the end beside a plain white robe; and the plain "
             "sword that is half drawn and then returned to its scabbard",
    "era": "640 CE: the walled Sasanian city of Shushtar in Khuzistan with baked brick walls, towers, vaulted water channels and a "
           "river at its foot, Persian soldiers with scale armour, conical helmets and wicker shields; Medina with low mudbrick "
           "houses, palm-trunk pillars and palm-frond roofs; Arab warriors in simple wool and linen robes and turbans, a few mail "
           "shirts, straight swords in leather scabbards, round leather shields, camels and horses, clay oil lamps",
    "figures": "every Muslim figure seen from behind, in silhouette or at distance, faces never visible; no Muslim figure is shown "
               "as a central leader",
    "avoid": "no crosses, stars, menorahs or any religious symbol on banners, shields or buildings, no inscriptions or "
             "Quranic text, no blood or gore, no bodies, no domes, no minarets, no stirrups, no curved scimitars, no "
             "gunpowder, no modern objects, no fantasy armour, an all-male scene",
}
jw("style_bible.json", bible)

MAPS = {
 "M01": "Plan of Shushtar seen from above: the walled city, the river along it and the water inlet under the wall",
 "M02": "Route of the army from Basra north to Shushtar in Khuzistan",
 "M03": "Route of the captive from Shushtar to Medina",
}
CARDS = {"C01": "comparison card: the safe-conduct word (sound chain) versus the famous cup of water story"}
# الإسقاط خطّي (طول/عرض) في إطار 1920×1080: M02 خط الطول 45.4–51.09 والعرض 29.3–32.5 ؛ M03 خط الطول 31–58.4 والعرض 19.6–35.0
def _cal(l0, l1, b0, b1):
    return (1920 / (l1 - l0), -l0 * 1920 / (l1 - l0), -1080 / (b1 - b0), b1 * 1080 / (b1 - b0))
CAL = {"M02": _cal(45.4, 51.09, 29.3, 32.5), "M03": _cal(31.0, 58.4, 19.6, 35.0)}   # الجنوب أوسع: كل اسم فوق شريط العنوان في التلفاز
def xy(lon, lat, m):
    ax, bx, ay, by = CAL[m]
    return [round(ax * lon + bx), round(ay * lat + by)]
# الإحداثيات الجغرافية المعروفة: البصرة القديمة (الزبير) 47.70/30.39، سوق الأهواز 48.68/31.32، تستر 48.86/32.05، المدينة 39.61/24.47
GEO = {"البصرة": (47.70, 30.39), "الأهواز": (48.68, 31.32), "تستر": (48.86, 32.05), "المدينة": (39.61, 24.47)}
OFF = {"البصرة": (-150, -50), "الأهواز": (175, -20), "تستر": (140, -5)}      # الاسم بجانب السهم لا فوقه (عوين 2026-12-23)
P2 = {k: xy(*GEO[k], "M02") for k in ("البصرة", "الأهواز", "تستر")}
P3 = {k: xy(*GEO[k], "M03") for k in ("البصرة", "تستر", "المدينة")}
CITY = {"تستر": [1060, 420], "مدخل الماء": [700, 600]}
NOTEXT = " No labels, no symbols, no people, no flags, no borders. No text, no letters, no captions, no watermark."
MAP_BASE = {
 "M01": ("Top-down antique documentary plan of an ancient walled Persian city of baked brick on a rocky bluff, its walls and square "
         "towers drawn as small blocks around the pixel position (1060,420) of a 1920x1080 frame, a wide green river curving along its "
         "western and southern foot, a dry defensive ditch on its open eastern side, and one narrow water channel entering under the "
         "wall at pixel (700,600). Muted parchment, ochre and river teal, soft relief shading, dark vignette." + NOTEXT),
 "M02": ("Top-down antique documentary terrain map, equirectangular, covering exactly longitude 45.4 to 51.09 east and latitude 29.3 to "
         "32.5 north: the marshes and lower Tigris on the west, the flat plain of Khuzistan with the Karun river winding down from "
         "the north, the head of the Persian Gulf at the bottom, and the first folds of the Zagros mountains in the north-east corner. Muted parchment, ochre and river teal, "
         "soft relief shading, dark vignette." + NOTEXT),
 "M03": ("Top-down antique documentary terrain map, equirectangular, covering exactly longitude 31 to 58.4 east and latitude 19.6 to "
         "35.0 north: the Red Sea on the south-west, the wide deserts of Arabia across the middle, the Tigris and "
         "Euphrates running to the head of the Persian Gulf, and the Zagros range in the north-east. Muted parchment, warm sand and "
         "slate tones, soft relief shading, dark vignette." + NOTEXT),
}
def route(name, pts, colour):
    return ("Transparent PNG layer the exact size of images/%s (1920x1080 after resizing): one bold hand-drawn campaign arrow "
            "in %s with a soft dark outline, passing through these pixel points in order %s and ending in a clear arrow head at "
            "the last point; nothing else on the layer, fully transparent elsewhere. Draw it over the map image so it follows "
            "the real places, then export the arrow alone. No text, no letters, no captions, no watermark." % (name, colour, " → ".join("(%d,%d)" % tuple(p) for p in pts)))
MAP_SPEC = {
 "M01": {"engine": "remotion", "focus": CITY["مدخل الماء"], "tilt": 24, "zoom": [1.05, 1.25],
         "layers": [{"file": "map/M01_water.png", "kind": "arrow", "tail": [420, 760], "word": "يدخلها", "dur": 1.6}],
         "labels": [{"text": "تستر", "x": 1060, "y": 330}, {"text": "مدخل الماء", "x": 640, "y": 672, "word": "سورها"}]},
 "M02": {"engine": "remotion", "focus": P2["الأهواز"], "tilt": 24, "zoom": [1.03, 1.08],
         "layers": [{"file": "map/M02_march.png", "kind": "arrow", "tail": P2["البصرة"], "word": "فسار", "dur": 1.8}],
         "labels": [{"text": n, "x": P2[n][0] + OFF[n][0], "y": P2[n][1] + OFF[n][1], **({"word": "بالناس"} if n == "تستر" else {})}
                    for n in P2]},
 "M03": {"engine": "remotion", "focus": [960, 600], "tilt": 24, "zoom": [1.03, 1.08],
         "layers": [{"file": "map/M03_captive.png", "kind": "arrow", "tail": P3["تستر"], "word": "وبعثه", "dur": 2.4}],
         "labels": [{"text": "تستر", "x": P3["تستر"][0] + 85, "y": P3["تستر"][1] - 30}, {"text": "المدينة", "x": P3["المدينة"][0] - 105, "y": P3["المدينة"][1] - 55, "word": "المدينة"}]},
}
ASSET_ITEMS = [{"file": "images/%s.jpg" % k, "size": [3344, 1882], "prompt": v} for k, v in MAP_BASE.items()] + [
 {"file": "map/M01_water.png", "size": [1920, 1080], "prompt": route("M01.jpg", [[420, 760], [560, 690], [700, 600]], "pale river blue")},
 {"file": "map/M02_march.png", "size": [1920, 1080], "prompt": route("M02.jpg", [P2["البصرة"], P2["الأهواز"], P2["تستر"]], "warm gold")},
 {"file": "map/M03_captive.png", "size": [1920, 1080], "prompt": route("M03.jpg", [P3["تستر"], P3["البصرة"], xy(43.6, 27.0, "M03"), P3["المدينة"]], "deep crimson")},
]
import re as _re
bare = lambda t: _re.sub("[\u064b-\u0652\u0670\u0640]", "", t)
CARD_PANEL = ("PNG with a REAL transparent background (alpha channel), no checkerboard: a dark charcoal, slightly translucent "
              "rounded panel with a thin gold border. Write the Arabic text EXACTLY as given, letter by letter, correctly joined, "
              "right-to-left, without diacritics, adding no other words, letters, logos or watermark; crisp and fully legible")
CMP_TEXT = {"C01": (["تكلم فلا بأس: عن أنس بسند صحيح", "قدح الماء: سنده أضعف"], "الأصح")}
for k, (rows, best) in CMP_TEXT.items():
    ASSET_ITEMS.append({"file": "cards/cmp_%s.png" % k, "size": [1536, 768], "prompt": CARD_PANEL + (
        ". Inside, %d stacked right-aligned rows of bold white Kufi text, each row on its own darker strip: %s%s" % (
            len(rows), "، ".join("«%s»" % bare(r) for r in rows),
            (". A small gold tag «%s» beside the first row" % best) if best else ""))})
ASSET_ITEMS.append({"file": "images/C01.jpg", "size": [3344, 1882], "prompt": (
    "A rough wooden cup lying on its side on packed earth, a dark stain of spilled water spreading from it, warm low side light, "
    "deep shadows, seen from above. No people. No text, no letters, no captions, no watermark.")})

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

MOVES = ["dolly_in", "pan_right", "dolly_out", "pan_left", "tilt_up", "orbit_left"]
base = lambda i: i if i in IMG or i in MAPS or i in CARDS else i.rstrip("bcde")
EMOTION = {"كلام حي أم كلام ميت": "tension", "أسوار تستر": "tension", "لو أقسم على الله": "action", "عهد على مدخل": "revelation",
           "مدخل الماء": "tension", "كأنهم البط": "action", "مئة سهم": "tension", "ليس إلى قتله سبيل": "tension", "الشاهد": "awe"}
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


# صور ساكنة لا عنصر حيّاً كبيراً فيها (تجربة مدار 2026-12-23: قناع فارغ أو موج مصطنع) ⇒ حركة العمق، ولو في الدقيقة الأولى
STILL = {"I05", "I70", "I82", "I83", "I84"}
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
            sh.update(kind="map", file=img + ".jpg", map=MAP_SPEC[img], emotion="map")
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
 {"id": "a", "title": "هل ينجو الهرمزان من سيف عمر رضي الله عنه", "thumb_text": "لا بأس",
  "complement_reason": "العنوان يسأل عن مصير الأسير، والمصغرة تحمل الكلمة التي أجيب بها والسيف فوقه"},
 {"id": "b", "title": "شهد لقاتل أخيه أمام عمر رضي الله عنه", "thumb_text": "من يشهد له؟",
  "complement_reason": "العنوان يحمل المفارقة، والمصغرة تعرض رجلا من ظهره يقف بين الأسير والسيف"},
 {"id": "c", "title": "أسير بتاج الذهب ينتظر كلمة عمر رضي الله عنه", "thumb_text": "خطوة واحدة",
  "complement_reason": "العنوان يصف الأسير وتاجه، والمصغرة تعرض لحظة كان فيها على بعد خطوة من خنجر مجزأة"},
]
THUMBS = [
 {"id": "a", "file": "thumb-a.jpg", "text": ["لا بأس"], "source_asset": "images/I06.jpg",
  "concept": "الهرمزان أسير بتاج ذهبي وثياب ديباج، وجهه ظاهر خائف متعرق، ويداه مقيدتان، ونصل سيف يعبر المقدمة قريبا من عنقه",
  "evidence": ["وجه خصم منفعل (ذات السلاسل وجرجة والخندق)", "تاج ذهبي على ظلام: تباين لوني لم يتكرر في آخر الأفلام", "كلمتان هما عقدة القصة"]},
 {"id": "b", "file": "thumb-b.jpg", "text": ["من يشهد له؟"], "source_asset": "images/I69.jpg",
  "concept": "رجل بثوب أبيض من ظهره يفتح ذراعه حاجزا بين رجل طويل بعباءة صوف يمسك سيفا من ظهره وأسير متوج راكع خائف",
  "evidence": ["مواجهة بثلاثة أطراف تفهم في ثانية", "المفارقة في العنوان"]},
 {"id": "c", "file": "thumb-c.jpg", "text": ["خطوة واحدة"], "source_asset": "images/I42.jpg",
  "concept": "رجل مبتل بثوب أبيض من ظهره في الظلام يقبض على خنجر، وأمامه قاعة مضيئة يجلس فيها الهرمزان بتاجه يشرب ولا يراه",
  "evidence": ["توتر التسلل", "ظلام أزرق أمام ضوء ذهبي", "رجل في فعل واحد واضح"]},
]
TAIL = ("Keep it photoreal, matching the attached film still. Arabic letters must be correct, connected and right-to-left, "
        "bold white with a thick black outline, very large and readable on a phone screen. No other text, no logo, no episode "
        "number, no badge, no border. No woman, no blood, no crosses or religious symbols, and no Muslim face: every Muslim "
        "figure from behind. Output 1920x1080, 16:9, JPG under 2 MB.")
CHATGPT = {
 "a": "Using the attached film still images/I06.jpg, make a YouTube thumbnail, 1920x1080, 16:9. Close view of the captive Persian "
      "governor on the right, gold crown with red stones, gold brocade robe, bound hands, sweating, eyes wide with fear, looking at a "
      "bright straight sword blade that crosses the left foreground, only a hand and a wool sleeve holding it. Dark palm-roofed hall, "
      "one hard shaft of light. Put this exact Arabic text on one line at the upper left: «لا بأس». " + TAIL,
 "b": "Using the attached film still images/I69.jpg, make a YouTube thumbnail, 1920x1080, 16:9. A young man in a white robe seen from "
      "behind in the centre with one arm flung out as a barrier; on the left a tall man in a patched wool cloak seen from behind with a "
      "drawn straight sword; on the right the crowned Persian captive kneeling, face visible and terrified. Shaft of light, dust. Put "
      "this exact Arabic text on one line at the top: «من يشهد له؟». " + TAIL,
 "c": "Using the attached film still images/I42.jpg, make a YouTube thumbnail, 1920x1080, 16:9. In the dark blue left foreground a "
      "broad-shouldered bearded man with short hair, seen from behind and cropped at the waist, in a plain loose rough wool tunic with a "
      "leather belt (no cloak, no flowing or draped cloth), grips a short dagger low; one step beyond him, through a bright golden doorway, the crowned "
      "Persian governor sits drinking from a silver cup, unaware. Strong blue against gold contrast. Put this exact Arabic text on one "
      "line at the upper left: «خطوة واحدة». " + TAIL,
}
for t_ in THUMBS:
    t_["chatgpt_prompt"] = CHATGPT[t_["id"]]
    ASSET_ITEMS.append({"file": "thumbs/%s" % t_["file"], "size": [1920, 1080], "prompt": CHATGPT[t_["id"]]})
jw("titles.json", {"hero": "عمر", "pairs": TITLES})
jw("thumbs.json", {"thumbs": THUMBS})

SN = "https://sunnah.com/"
MU = "https://en.tohed.com/hadith/musannaf-ibn-abi-shaybah/chapter/1465/sub/47935"
SH = "https://shamela.ws/book/8376/"
GRADES_TXT = (
        "درجة كل خبر:\n"
        "١. سؤال الهرمزان وقول عمر رضي الله عنه «تكلم فلا بأس»، واعتراض أنس رضي الله عنه وشهادة الزبير رضي الله عنه، وإسلام الهرمزان والفرض له: [أ] 36078 عن أنس رضي الله عنه. صححه ابن الملقن رحمه الله في [و]. ثابت.\n"
        "٢. دخوله المدينة بتاجه وحليته، ونوم عمر رضي الله عنه في المسجد بلا حارس، ونقض الهرمزان العهد مرة بعد مرة: [هـ] من رواية سيف بن عمر. محتمل.\n"
        "٣. الحصار سنة، والرجل الذي دل على مدخل الماء، وخبر مجزأة رضي الله عنه كله حتى فتح الباب: [أ] 36077 عن عبد الرحمن بن أبي بكرة رحمه الله، وفي سنده راويان مجهولان. محتمل.\n"
        "٤. إصابة أبي موسى رضي الله عنه بسهم، وأول نار في باب تستر: [أ] 36079 و36080. محتمل.\n"
        "٥. «كم من أشعث أغبر» وفيه ذكر البراء رضي الله عنه: [ج]، وقال الترمذي رحمه الله: حسن غريب. ثابت.\n"
        "٦. قسم البراء رضي الله عنه على ربه يوم تستر واستشهاده: [د]، وصحح الحاكم رحمه الله إسناده. ثابت.\n"
        "٧. الزحوف خارج السور، والتحصن بالقلعة، ومئة السهم: [هـ] بلا سند متصل. محتمل.\n"
        "٨. اشتداد القتال عند الفجر وتأخير الصلاة: [ب] معلقا عن أنس رضي الله عنه. ثابت.\n"
        "٩. قصة قدح الماء الذي أراقه الهرمزان: [هـ] من رواية سيف بن عمر، وهي أضعف من خبر أنس رضي الله عنه. ضعيف مشهور.\n"
        "١٠. «إذا قال مترس فقد آمنه، إن الله يعلم الألسنة كلها»: [ب] معلقا عن عمر رضي الله عنه. ثابت.\n"
        "١١. «إني مستشيرك في مغازي هذه» ومثل الطائر: [ب] 3159. ثابت.\n\n")
DESC = ("دخل الهرمزان ملك الأهواز المدينة أسيرا بتاجه، ووقف أمام عمر بن الخطاب رضي الله عنه بعد حصار تستر، وكلمة واحدة قالها عمر رضي الله عنه حالت بينه وبين القصاص.\n"
        "ترى هنا آخر زحف للبراء بن مالك رضي الله عنه، وسباحة مجزأة بن ثور رضي الله عنه في مدخل الماء ليلا، ثم مجلسا شهد فيه أنس بن مالك رضي الله عنه لقاتل أخيه.\n\n"
        "{CHAPTERS}\n\n" + GRADES_TXT +
        "المصادر:\n"
        "[أ] المصنف، لابن أبي شيبة رحمه الله، كتاب البعوث والسرايا، ما ذكر في تستر: 36077 إلى 36080.\n"
        "[ب] صحيح البخاري رحمه الله: 3159، ومعلقات كتاب الجزية وكتاب صلاة الخوف.\n"
        "[ج] جامع الترمذي رحمه الله: 3854.\n"
        "[د] المستدرك، للحاكم رحمه الله، 3/ 331.\n"
        "[هـ] البداية والنهاية، لابن كثير رحمه الله، 7/ 99 إلى 101.\n"
        "[و] البدر المنير، لابن الملقن رحمه الله، 9/ 175.\n\n"
        "روابط: " + SN + "bukhari:3159 · " + SN + "tirmidhi:3854 · " + SH + "2530 · " + SH + "2532\n\n"
        "الصور مولدة بالذكاء الاصطناعي لتقريب المكان والزمن، ولا يظهر فيها وجه أحد من الصحابة رضي الله عنهم.\n\n"
        "#الهرمزان #فتح_تستر #الفتوحات_الإسلامية")
AB = "المصنف لابن أبي شيبة"; IK = "البداية والنهاية لابن كثير"; BK = "صحيح البخاري"
CLAIMS = {
 "K1": {"text": "كلام حي أم كلام ميت، تكلم فلا بأس، واعتراض أنس وشهادة الزبير وإسلام الهرمزان", "book": "البدر المنير لابن الملقن",
        "volume": "9", "page": "175", "hadith": "ابن أبي شيبة 36078", "url": MU, "grade": "ثابت", "note": "عن حميد عن أنس، صححه ابن الملقن"},
 "K2": {"text": "دخول الهرمزان المدينة بالديباج والذهب المكلل بالياقوت", "book": IK, "volume": "7", "page": "100", "url": SH + "2531",
        "grade": "محتمل", "note": "سيف بن عمر، والتاج في تاريخ الطبري"},
 "K3": {"text": "نوم عمر في المسجد بلا حارس، ونقض الهرمزان مرة بعد مرة، وقدح الماء", "book": IK, "volume": "7", "page": "100–101",
        "url": SH + "2532", "grade": "محتمل", "note": "سيف بن عمر؛ وقدح الماء أضعف من خبر أنس"},
 "K4": {"text": "حصار سنة، والدهقان ومدخل الماء، ومجزأة بن ثور وليلة الاقتحام", "book": AB, "volume": "-", "page": "36077", "hadith": "36077",
        "url": MU, "grade": "محتمل", "note": "فيه عثمان بن معاوية القرشي وأبوه، مجهولان"},
 "K5": {"text": "رمي أبي موسى بسهم فصرع، والذي ستره بالترس، وأول من أوقد في باب تستر", "book": AB, "volume": "-", "page": "36079",
        "hadith": "36079–36080", "url": MU, "grade": "محتمل", "note": "حبيب بن شهاب عن أبيه"},
 "K6": {"text": "كم من أشعث أغبر ذي طمرين لا يؤبه له لو أقسم على الله لأبره منهم البراء بن مالك", "book": "جامع الترمذي", "volume": "-",
        "page": "المناقب", "hadith": "3854", "url": SN + "tirmidhi:3854", "grade": "ثابت", "note": "حسن غريب"},
 "K7": {"text": "الزحوف عند تستر، والخنادق، والتحصن بالقلعة، ومئة سهم، والنزول على حكم عمر", "book": IK, "volume": "7", "page": "99–100",
        "url": SH + "2530", "grade": "محتمل", "note": "والنزول على حكم عمر ثابت عن أنس"},
 "K8": {"text": "أقسمت عليك يا رب لما منحتنا أكتافهم وألحقتني بنبيك، ومقتل البراء يوم تستر", "book": "المستدرك للحاكم", "volume": "3",
        "page": "331", "url": "https://kutub.io/en/book/10495/348", "grade": "ثابت", "note": "صحح الحاكم إسناده"},
 "K9": {"text": "اشتداد القتال عند الفجر بتستر حتى ارتفع النهار قبل الصلاة", "book": BK, "volume": "2", "page": "باب الصلاة عند مناهضة الحصون",
        "url": "https://hadithunlocked.com/bukhari:945", "grade": "ثابت", "note": "معلق بصيغة الجزم"},
 "K10": {"text": "إذا قال مترس فقد آمنه إن الله يعلم الألسنة كلها", "book": BK, "volume": "4", "page": "101",
         "url": "https://islamweb.net/ar/library/content/0/3005/", "grade": "ثابت", "note": "معلق بصيغة الجزم عن عمر"},
 "K11": {"text": "إني مستشيرك في مغازي هذه، ومثل الطائر، والرأس كسرى", "book": BK, "volume": "4", "page": "كتاب الجزية", "hadith": "3159",
         "url": SN + "bukhari:3159", "grade": "ثابت"},
}
jw("claims.json", CLAIMS)
publish = {"slug": "hurmuzan", "genre": "battle", "hero": "عمر بن الخطاب", "topic": "الهرمزان وفتح تستر", "theatre": "تستر",
           "publicNow": False, "reels_required": 0,
           "thumbs": [{"bg": "I06", "l1": "لا بأس"}, {"bg": "I69", "l1": "من يشهد له؟"}, {"bg": "I42", "l1": "خطوة واحدة"}],
           "film": {"title": TITLES[0]["title"], "title_b": TITLES[1]["title"], "title_c": TITLES[2]["title"], "description": DESC,
                    "tags": ["الهرمزان", "الهرمزان وعمر", "عمر بن الخطاب", "فتح تستر", "البراء بن مالك", "مجزأة بن ثور", "أنس بن مالك",
                             "أبو موسى الأشعري", "الزبير بن العوام", "معارك الإسلام", "الفتوحات الإسلامية"]},
           "series": "معارك كبرى في تاريخ الإسلام", "playlistId": "PLflcHRNK3nKM",
           "publishAt": "2026-12-29T17:00:00Z"}   # أقرب موعد تجيزه وتيرة ستة أيام بعد خيبر (22 ديسمبر 21:52 غرينتش). الرفع خاص أولاً والعلن قرار المالك
jw("publish.json", publish)

HOLDS = sum(x["hold"] or 0 for s in S for x in s["blocks"])
CTA_PCT = round(100 * at("فاشترك وفعل الجرس") / RUNTIME, 1)
BRIDGE_PCT = round(100 * at("فشاهد أيضا فيلمنا عن نهاوند") / RUNTIME, 1)
mixs = {}
for x in shots:
    f = x["file"].split(".")[0]
    k = "خرائط" if f[0] == "M" else D if f[0] == "C" else IMG[f][5]
    mixs[k] = mixs.get(k, 0) + dur(x)
mix = {k: round(100 * v / tot) for k, v in mixs.items() if v}
mix[max(mix, key=mix.get)] += 100 - sum(mix.values())
plan = json.loads((P / "film_plan.json").read_text(encoding="utf-8"))
plan.update(duration_min=round((RUNTIME + HOLDS) / 60, 1), cta_position_pct=CTA_PCT, bridge_position_pct=BRIDGE_PCT, shot_mix=mix, hero="عمر",
            title=TITLES[0]["title"], titles=[x["title"] for x in TITLES[1:]], thumbnail_concept=THUMBS[0]["concept"],
            description_opening=DESC.split("\n")[0])
jw("film_plan.json", plan)
print("CTA %.1f · جسر %.1f · %.1f د · %s" % (CTA_PCT, BRIDGE_PCT, plan["duration_min"], mix))

cards = [
 ("اشتد القتال بتستر عند الفجر حتى ارتفع النهار", BK, "2", "باب الصلاة عند مناهضة الحصون", "ثابت", "واشتد القتال عند الفجر"),
 ("ليس إلى قتله سبيل، قد قلت له تكلم فلا بأس", "البدر المنير", "9", "175", "ثابت", "ليس إلى قتله سبيل"),
 ("مثلها كمثل طائر، والرأس كسرى", BK, "-", "كتاب الجزية", "ثابت", "مثلها كمثل طائر"),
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
      "weak_reports_kept": [],   # قدح الماء لا يُروى حدثاً: يُذكر مقارنةً ويُرجَّح غيره (comparisons وmyth_segment)
      "early_visual": [{"at_s": at("مدينة حصينة بالأهواز"), "dur_s": 4, "kind": "خريطة"},
                       {"at_s": at("فسار إليه أبو موسى"), "dur_s": 4, "kind": "خريطة"}],
      "comparisons": [{"at_s": at("أما قدح الماء"), "dur_s": 6, "reports": CMP_TEXT["C01"][0], "preferred": "الأصح",
                       "why": "خبر أنس صحيح الإسناد، وقصة القدح من رواية سيف بن عمر", "asset": "cards/cmp_C01.png"}],
      "myth_segment": {"at_s": at("أما قدح الماء"), "dur_s": 10, "myth": "نجا الهرمزان بحيلة قدح الماء الذي أراقه",
                       "why_dropped": "رواية سيف بن عمر، وخبر أنس الصحيح أن الأمان كان بكلمة لا بأس"},
      "maps": [{"at_s": at("مدينة حصينة بالأهواز"), "dur_s": 5, "battle": "تستر", "movement": "النهر ومدخل الماء تحت السور", "asset": "images/M01.jpg"},
               {"at_s": at("فسار إليه أبو موسى"), "dur_s": 5, "battle": "تستر", "movement": "مسير الجيش من البصرة إلى تستر", "asset": "images/M02.jpg"},
               {"at_s": at("وبعثه الأمير"), "dur_s": 5, "battle": "تستر", "movement": "حمل الأسير من تستر إلى المدينة", "asset": "images/M03.jpg"}]}
jw("fingerprint.json", fp)

REV = "Claude — مراجعة 2026-12-23 على نص المصنف والبداية والنهاية والبخاري"
A8 = "ابن أبي شيبة 36078"; A7 = "ابن أبي شيبة 36077"
jw("lexical_review.json", {"direction": [
 {"text": "وكان قد عاهد المسلمين ثم نقض", "verb": "عاهد", "subject": "الهرمزان", "object": "المسلمون", "source": "البداية والنهاية 7/100", "reviewer": REV},
 {"text": "فهل تنجي قاتل الأبطال", "verb": "قاتل", "subject": "الهرمزان", "object": "البراء ومجزأة", "source": A8, "reviewer": REV},
 {"text": "وقاتله هو الهرمزان", "verb": "قتل", "subject": "الهرمزان", "object": "البراء بن مالك", "source": A8 + ": أستحيي قاتل البراء بن مالك ومجزأة بن ثور", "reviewer": REV},
 {"text": "كان أخوه قتيل الهرمزان", "verb": "قتل", "subject": "الهرمزان", "object": "أخو الدهقان", "source": A7, "reviewer": REV},
 {"text": "فطعنه فارس برمح قصير", "verb": "طعن", "subject": "أسوار من الفرس", "object": "مجزأة بن ثور", "source": A7, "reviewer": REV},
 {"text": "كنا نقتلكم ونقصيكم معشر العرب", "verb": "قتل", "subject": "الفرس", "object": "العرب", "source": A8, "reviewer": REV},
 {"text": "إن قتلته يئس القوم من الحياة", "verb": "قتلته", "subject": "عمر بن الخطاب", "object": "الهرمزان", "source": A8, "reviewer": REV},
 {"text": "ليس إلى قتله سبيل", "verb": "قتله", "subject": "عمر بن الخطاب", "object": "الهرمزان", "source": A8, "reviewer": REV},
]})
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
    "court": _HEAD + "## THE SCENE: a silent hall in Medina; a crowned captive stands before a man whose one word decides his life.\n"
             "### DIRECTOR'S NOTES\nStyle: deep, grave and restrained; every short reply lands like a verdict, never theatrical.\n"
             "Pace: measured and unhurried, with a real pause at every ellipsis and before each reply.\n" + _LANG,
    "siege": _HEAD + "## THE SCENE: a year-long siege, a last charge and a night assault through water.\n"
             "### DIRECTOR'S NOTES\nStyle: deep, grave and epic, controlled power that rises at the charge and the open gate, never shouting.\n"
             "Pace: measured, tightening slightly in the assault, with pauses before each turn.\n" + _LANG,
    "stealth": _HEAD + "## THE SCENE: two men crawl through a flooded tunnel under a sleeping city.\n"
               "### DIRECTOR'S NOTES\nStyle: low, grave and close, held breath and quiet weight, no whispering.\n"
               "Pace: slow and suspended, long pauses at every ellipsis.\n" + _LANG,
}
_ST = {"كلام حي أم كلام ميت": "court", "ليس إلى قتله سبيل": "court", "الشاهد": "court", "عهد على مدخل": "stealth", "مدخل الماء": "stealth"}
_bs = {x["id"]: _ST.get(s["title"], "siege") for s in S for x in s["blocks"] if not x["hold"]}
jw("casting.json", {
    "series": "hurmuzan",
    "narrator": {"voice": "Charon", "style": "court", "styles": STYLES,
                 "reason": "الصوت الرسمي المقفول للقناة (ops/locks.json). مهيب ثقيل بوقفات في المجلس، مكتوم في مدخل الماء، يشتد في الاقتحام بلا صراخ."},
    "characters": {}, "blocks": {}, "block_styles": _bs,
    "samples": {"status": "agent-chosen", "notes": "لا متكلم مستقل: كل الأقوال يرويها الراوي بصيغة الحكاية، ولا يُمثَّل صوت صحابي، ولا صوت امرأة."},
})
for _c in (["md"], ["apply"]):
    _r = _sp.run([sys.executable, str(HERE.parents[2] / "tools" / "casting.py"), _c[0], str(P)], capture_output=True, text=True)
    print(_r.stdout.strip() or _r.stderr.strip())
    if _r.returncode:
        raise SystemExit("⛔ casting " + _c[0])
