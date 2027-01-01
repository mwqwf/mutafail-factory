# -*- coding: utf-8 -*-
"""جلب مؤثرات Soundza إلى المستودع الخاص بأسماء قاموس المصنع — أمر المالك 2027-01-01: «استخدم مكتبة Soundza للمؤثرات الصوتية».

    python3 tools/soundza_fetch.py <yarmouk-media>/sfx/soundza [صوت …]      # الناقص فقط
يحتاج شبكة تسمح بـapi.soundza.com، ومفتاحاً مجانياً في SOUNDZA_API_KEY (أو سراً شبكياً في البيئة يضيف الترويسة). لا يُطبع المفتاح ولا يُحفظ.

الرخصة (soundza.com/license، قُرئت 2027-01-01): مسموحة في الفيديو التجاري بلا نسبة، وتمنع نشر الملف منفرداً. فلا تُودَع في هذا المستودع العام.
يُرفض: الموسيقى، وصوت المرأة، والكلام، والمولَّد بالذكاء الاصطناعي، وما منعته sfx_sounds.TITLE_BAN. ثم تُراجَع الأسماء والأوصاف في index.json
ويُمنع ما خالف بحقل "ban" فيه.
"""
from __future__ import annotations

import json
import os
import re
import subprocess as sp
import sys
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sfx_sounds  # noqa: E402

API = "https://api.soundza.com/v1/sounds"
PER = 2                                     # بديلان لكل صوت
# الصوت ← (عبارة البحث، أقصر مدة، أطول مدة، كلمة لا بد منها في الاسم أو الوصف أو الوسوم)
WANT = {
    "ارتطام_عميق": ("deep cinematic impact", .4, 6, "impact|hit|boom"), "دوي": ("low boom", .5, 8, "boom|rumble"), "هبة_ودوي": ("deep whoosh impact", .8, 6, "whoosh"),
    "حفيف_سريع": ("fast air whoosh", .2, 3, "whoosh|swoosh|swish"), "هدير_أرض": ("earth rumble", 3, 40, "rumble"), "نبض": ("heartbeat", .8, 15, "heart"),
    "صليل": ("sword clash", .4, 4, "sword|blade"), "استلال": ("sword unsheathe", .3, 3, "sword|blade|unsheath|draw"), "ضربة_ترس": ("shield hit metal", .2, 3, "shield|metal"),
    "قعقعة_دروع": ("armor rattle", .4, 6, "armou?r|chainmail"), "سهم_عابر": ("arrow whoosh", .2, 3, "arrow"), "وقع_سهم": ("arrow hit wood", .2, 3, "arrow"),
    "سقوط_جسد": ("body fall", .2, 3, "body|fall"), "عدو_خيل": ("horse gallop", 2, 30, "horse|gallop"), "صهيل": ("horse neigh", .6, 5, "horse|neigh|whinny"),
    "همهمة_جموع": ("men crowd murmur", 4, 60, "crowd|murmur|walla"), "مسير_جماعة": ("soldiers marching footsteps", 3, 40, "march|soldier"),
    "خطو_رمل": ("footsteps sand", .3, 20, "sand|dirt"), "خطو_حجر": ("footsteps stone", .3, 20, "stone|concrete"), "باب_خشب": ("wooden door creak", .6, 6, "door"),
    "بوابة_حصن": ("heavy castle gate", .8, 10, "gate|door"), "انهيار_صخر": ("rock slide falling rocks", 1, 15, "rock|stone|debris"), "ارتطام_حجر": ("stone impact", .2, 4, "stone|rock"),
    "ارتطام_خشب": ("wood impact", .1, 3, "wood"), "سلاسل": ("metal chains rattle", .5, 8, "chain"), "رحى": ("stone grinding", 1, 20, "stone|grind"),
    "حبل_مشدود": ("rope creak", .5, 8, "rope|creak"), "حفر_تراب": ("digging dirt shovel", .4, 8, "dig|shovel|dirt"), "خفق_راية": ("flag flapping wind", 1.5, 30, "flag|flap"),
    "حفيف_ثوب": ("cloth rustle", .3, 5, "cloth|fabric"), "تقليب_صفحات": ("page turn", .3, 4, "page|paper"), "موج": ("ocean waves", 6, 90, "ocean|sea|wave"),
    "جريان_نهر": ("river stream", 6, 90, "river|stream|creek"), "خوض_ماء": ("water splash", .4, 5, "splash|water"), "قطرات_نفق": ("cave water drip", 1, 30, "drip|drop"),
    "ريح_صحراء": ("desert wind", 6, 90, "wind"), "ريح_قوية": ("strong wind howling", 6, 90, "wind"), "ريح_خفيفة": ("gentle wind breeze", 6, 90, "wind|breeze"),
    "مطر": ("heavy rain", 6, 90, "rain"), "رعد_بعيد": ("distant thunder", 2, 25, "thunder"), "رعد_قريب": ("thunder crack", 1, 15, "thunder"),
    "ليل_صراصير": ("night crickets", 6, 90, "cricket"), "نار_موقدة": ("campfire crackling", 5, 90, "fire"), "نار_عظيمة": ("large fire burning", 3, 60, "fire|flame"),
    "عصافير_فجر": ("morning birds", 5, 90, "bird"), "صيحة_جارح": ("eagle cry", .5, 6, "eagle|hawk|falcon"), "زمجرة_أسد": ("lion growl", .6, 8, "lion"),
    "رفرفة_طائر": ("bird wings flapping", .4, 6, "wing|flap"), "عواء_ذئب": ("wolf howl", 1, 12, "wolf"), "صرير_سفينة": ("wooden ship creak", 1, 40, "ship|boat"),
}
NO = re.compile(r"(?i)\b(music\w*|melod\w*|song|synth\w*|chord|piano|guitar|drums?|braam+|braaam|horns?|string|flute|bell|chime|jingle|stinger|arp|pad|retro|8-?bit|arcade|cartoon\w*"
                r"|wom[ae]n|female|girls?|lady|child\w*|kids?|voice|vocal|speech|spoken|talk\w*|laugh\w*|ai[- ]generated|generated with ai|halloween|gun\w*|engine|siren)\b")


def reject(s: dict, sound: str) -> str | None:
    """لماذا لا يُؤخذ هذا الملف، أو None."""
    _, lo, hi, must = WANT[sound]
    text = " ".join([s.get("title") or "", s.get("description") or "", " ".join(s.get("tags") or [])])
    if s.get("type") == "music" or s.get("bpm") or s.get("style"):
        return "موسيقى أو أسلوب كرتوني"
    if any(re.match(r"(is_)?ai(_|$)", k) and v is True for k, v in s.items()):
        return "مولَّد"
    m = NO.search(text) or sfx_sounds.TITLE_BAN.search(text)
    if m:
        return "لفظ ممنوع: " + m.group(0)
    if not re.search(r"(?i)\b(" + must + ")", text):
        return "لا يذكر الصوت المطلوب"
    d = s.get("duration") or 0
    return None if lo <= d <= hi else f"مدته {d} ث خارج {lo}–{hi}"


def get(url: str) -> bytes:
    h = {"User-Agent": "sfx-fetch/1.0"}
    if os.environ.get("SOUNDZA_API_KEY"):
        h["Authorization"] = "Bearer " + os.environ["SOUNDZA_API_KEY"]
    req = urllib.request.Request(url)                       # الترويسة غير مُعاد إرسالها إلى خادم الملفات عند التحويل
    for k, v in h.items():
        req.add_unredirected_header(k, v)
    return urllib.request.urlopen(req, timeout=90).read()


def main(a: list[str]) -> int:
    out = Path(a[0]); out.mkdir(parents=True, exist_ok=True)
    p = out / "index.json"
    ix = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"license": "https://soundza.com/license", "files": {}}
    seen, missing = {e["id"] for e in ix["files"].values()}, []
    for sound in a[1:] or WANT:
        have = sum(e["sound"] == sound and not e.get("ban") for e in ix["files"].values())
        q = urllib.parse.urlencode(dict(q=WANT[sound][0], per_page=50))
        for s in json.loads(get(f"{API}/search?{q}"))["sounds"] if have < PER else []:
            if have >= PER:
                break
            if s["id"] in seen or reject(s, sound):
                continue
            n = "sz_" + re.sub(r"[^a-z0-9]+", "-", s["title"].lower()).strip("-")[:40] + "_" + s["id"][-5:] + ".ogg"
            r = sp.run(["ffmpeg", "-v", "error", "-y", "-i", "-", "-ac", "1", "-ar", "48000", "-c:a", "libvorbis", "-q:a", "6", str(out / n)], input=get(f"{API}/{s['id']}/file"))
            if r.returncode:
                (out / n).unlink(missing_ok=True); continue
            ix["files"][n] = dict(sound=sound, id=s["id"], title=s["title"], description=s.get("description"), url=s["url"], duration=s["duration"])
            seen.add(s["id"]); have += 1
            p.write_text(json.dumps(ix, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        if have < PER:
            missing.append(f"{sound} ({have})")
    (out / "SOUNDZA-LICENSE.txt").write_text("These sounds come from soundza.com under the Soundza Standard License (https://soundza.com/license).\n"
                                             "They are not under this repository's own license and must not be redistributed as standalone files.\n")
    print(f"✅ {len(ix['files'])} ملفاً. الناقص: {'، '.join(missing) or 'لا شيء'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]) if len(sys.argv) > 1 else print(__doc__))
