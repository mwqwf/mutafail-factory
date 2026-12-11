# -*- coding: utf-8 -*-
"""بوّابة فيديو طلب إعادة النظر في تعليق تحقيق الربح — طلب المالك 2026-12-11 («طبّق 1»).

فيديو الاعتراض ليس فيلماً ولا ريلز: لا 4K ولا تحريك مولَّد ولا قائمة تشغيل ولا مصغّرة. لكنه يُرفع إلى القناة،
فيمرّ بحارس القناة والحارس اللفظي وبوّابة المخالفات (نصّاً وصورة) في `appeal-publish.yml`، وبهذه البوّابة لشروط يوتيوب
المكتوبة في صفحة طلب إعادة النظر:
  1) مدّة الفيديو لا تتخطّى 5 دقائق (300 ث، بقياس ffprobe لا بالتصريح).
  2) عنوان URL الخاصّ بالقناة يظهر أو يُذكر في أوّل 30 ثانية: يلزم `film.srt` فيه سطرٌ يبدأ قبل الثانية 30
     ويحمل `channel_url` المصرَّح به في `publish.json` نصّاً.
  3) بلغة متوفّرة على يوتيوب (`language` من قائمة اللغات المقبولة هنا).
  4) غير مدرج دائماً: لا `publicNow` ولا `publishAt` ولا `playlistId` ولا `series` في الحمولة، ولا ريلزات.
ولا تصير هذه الطريق باباً خلفياً لفيلم: `kind` يجب أن يكون "appeal"، والمدّة ≤ 300 ث، والرفع غير مدرج بلا قائمة،
و`tools/set_privacy.py` يرفض جعل فيديو اعتراضٍ مسجَّلٍ عامّاً.

الحمولة (مجلد proj بعد فضّ الختم):
  film.mp4 · film.srt · script.md · publish.json =
  {"kind": "appeal", "slug": "appeal-…", "channel": "history", "channel_url": "https://www.youtube.com/@…",
   "language": "ar", "film": {"title": "…", "description": "…"}}

الاستعمال:  python tools/appeal_gate.py PROJECT   # يفشل بالخروج 1 عند أي مخالفة
يستدعيها `tools/appeal_upload.py` قبل الرفع، وخطوة «بوّابة الاعتراض» في `appeal-publish.yml`.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

MAX_SECONDS = 300.0
URL_WINDOW = 30.0
LANGUAGES = {"ar", "en", "fr"}
FORBIDDEN_KEYS = ("publicNow", "publishAt", "playlistId", "playlistNew", "series", "السلسلة", "reels", "reels_only")
CHANNEL_URL = re.compile(r"^https://(www\.)?youtube\.com/(@[\w.\-؀-ۿ]+|channel/UC[\w-]{22})/?$")
SLUG = re.compile(r"^appeal-[a-z0-9-]+$")
TIME = re.compile(r"(\d+):(\d\d):(\d\d)[,.](\d{1,3})\s*-->")


def _seconds(match: re.Match) -> float:
    h, m, s, ms = match.groups()
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms.ljust(3, "0")) / 1000


def srt_cues(text: str) -> list[tuple[float, str]]:
    """(بداية السطر بالثواني، نصّه) لكل سطر في ملف srt."""
    cues = []
    for block in re.split(r"\n\s*\n", text.replace("\r\n", "\n").strip()):
        lines = block.strip().split("\n")
        for i, line in enumerate(lines):
            m = TIME.search(line)
            if m:
                cues.append((_seconds(m), " ".join(lines[i + 1:]).strip()))
                break
    return cues


def url_in_window(cues: list[tuple[float, str]], url: str, window: float = URL_WINDOW) -> bool:
    """هل يُذكر الرابط (أو معرّفه بعد youtube.com/) في سطرٍ يبدأ قبل نهاية النافذة؟"""
    tail = re.sub(r"^https://(www\.)?", "", url.rstrip("/"))
    handle = tail.split("/", 1)[1] if "/" in tail else tail
    for start, text in cues:
        if start < window and (tail in text or handle in text):
            return True
    return False


def duration(media: Path) -> float:
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                   "-of", "csv=p=0", str(media)], text=True)
    return float(out.strip())


def check_meta(meta: dict) -> list[str]:
    errs = []
    if meta.get("kind") != "appeal":
        errs.append('publish.json: kind يجب أن يكون "appeal"')
    if not SLUG.match(str(meta.get("slug", ""))):
        errs.append("publish.json: slug يبدأ بـappeal- بحروف لاتينية صغيرة وأرقام وشرطات")
    if meta.get("channel") not in ("history", "hikayat"):
        errs.append("publish.json: channel غير معروف")
    if not CHANNEL_URL.match(str(meta.get("channel_url", ""))):
        errs.append("publish.json: channel_url ليس رابط قناة يوتيوب (https://www.youtube.com/@… أو /channel/UC…)")
    if meta.get("language") not in LANGUAGES:
        errs.append("publish.json: language يجب أن يكون من %s" % sorted(LANGUAGES))
    film = meta.get("film") or {}
    for key in ("title", "description"):
        if not str(film.get(key, "")).strip():
            errs.append("publish.json: film.%s فارغ" % key)
    if len(str(film.get("title", ""))) > 100:
        errs.append("publish.json: العنوان أطول من 100 حرف")
    for key in FORBIDDEN_KEYS:
        if meta.get(key) or film.get(key):
            errs.append("publish.json: %s ممنوع في فيديو الاعتراض (غير مدرج بلا قائمة ولا جدولة)" % key)
    return errs


def check(root: Path, probe=None) -> list[str]:
    """قائمة المخالفات (فارغة = سليم)."""
    root = Path(root)
    probe = probe or duration
    errs = []
    for name in ("publish.json", "film.mp4", "film.srt", "script.md"):
        p = root / name
        if not p.is_file() or not p.stat().st_size:
            errs.append("ملف ناقص أو فارغ: " + name)
    if errs:
        return errs
    if (root / "reels").exists():
        errs.append("لا ريلزات في حمولة الاعتراض")
    meta = json.loads((root / "publish.json").read_text(encoding="utf-8"))
    errs += check_meta(meta)
    try:
        secs = probe(root / "film.mp4")
    except Exception as e:  # التعذّر ليس نجاحاً
        errs.append("تعذّر قياس مدّة film.mp4: %s" % e)
    else:
        if not 0 < secs <= MAX_SECONDS:
            errs.append("مدّة الفيديو %.1f ث، والشرط ألّا تتخطّى %d ث" % (secs, MAX_SECONDS))
    cues = srt_cues((root / "film.srt").read_text(encoding="utf-8"))
    if not cues:
        errs.append("film.srt بلا أسطر مؤقّتة")
    elif CHANNEL_URL.match(str(meta.get("channel_url", ""))) and not url_in_window(cues, meta["channel_url"]):
        errs.append("رابط القناة لا يُذكر في أوّل %d ثانية من film.srt" % URL_WINDOW)
    return errs


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    errs = check(Path(argv[0]))
    for e in errs:
        print("⛔", e)
    if not errs:
        print("✅ بوّابة الاعتراض: المدّة ورابط القناة في أوّل 30 ث واللغة وعدم الإدراج سليمة")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
