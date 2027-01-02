# -*- coding: utf-8 -*-
"""نسخ فيسبوك للريلز: من التجميع إلى مكانها في الأرشيف آلياً (أمر المالك 2026-12-24).

⛔ لا تُرسل نسخ فيسبوك في المحادثة أبداً. مكانها إصدار المسوّدة <slug>-facebook، والرسالة تحمل رابطه وحده.

  python3 tools/facebook_kit.py PROJECT FACEBOOK_DIR    يجهّز ويختم ويدفع، ثم يضعها facebook-archive.yml في الأرشيف
  python3 tools/facebook_kit.py --check KIT             يفحص مجلد الأرشفة (يستدعيه stage_facebook.sh وfacebook-archive.yml)
  python3 tools/facebook_kit.py --verify PROJECT        يقرأ الأرشيف ويطبع رابطه، ويفشل إن نقص ملف أو تكرر

PROJECT فيه publish.json (العناوين والأوصاف) وfacebook.json: {"title": عنوان الأرشيف, "names": {id: اسم لاتيني قصير للقصة}}.
اسم الملف يحمل القصة لا رقماً وحده: نُسخ «01.mp4» خلطها وكيل النشر بملفات أخرى.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess as sp
import sys
import tempfile
from pathlib import Path

import reel_rules_gate
import spoken_language_guard

ROOT = Path(__file__).resolve().parents[1]
REPO = "mwqwf/mutafail-factory"
NAME = re.compile(r"[a-z]+(-[a-z0-9]+)*")
VIDEO = re.compile(r"fb_9x16_\d\d_" + NAME.pattern + r"\.mp4")
MAX_MB = 100                                # سقف ملف فيسبوك في docs/agents/REPO_RULES.md


def load(project: Path) -> tuple[dict, dict]:
    return tuple(json.loads((project / f).read_text(encoding="utf-8")) for f in ("publish.json", "facebook.json"))


def labels(project: Path) -> dict[str, str]:
    """{اسم الملف في الأرشيف: عنوانه العربي} بترتيب الريلز، ومعها نصوص المنشورات."""
    pub, fb = load(project)
    out = {}
    for i, r in enumerate(pub["reels"], 1):
        name = fb["names"].get(r["id"], "")
        if not NAME.fullmatch(name):
            raise SystemExit(f"⛔ facebook.json بلا اسم لاتيني صالح للريل {r['id']}")
        out[f"fb_9x16_{i:02d}_{name}.mp4"] = f"{i:02d} {r['title']}"
    out["texts.md"] = "نصوص المنشورات ومصادرها"
    return out


def build(project: Path, src: Path, kit: Path) -> None:
    bad = reel_rules_gate.problems(project, src)          # لا ملف بلا مؤثرات مسموعة وكابشن قصير، بأي أداة صُنع
    if bad:
        raise SystemExit("⛔ " + "\n⛔ ".join(bad))
    pub, fb = load(project)
    lab = labels(project)
    text = [f"# نصوص منشورات {fb['title']}\n"]
    for (name, label), r in zip(lab.items(), pub["reels"]):
        shutil.copy(src / r["file"], kit / name)
        text.append(f"## {label}\n\nالملف: `{name}`\n\n{r['description']}\n\n---\n")
    (kit / "texts.md").write_text("\n".join(text), encoding="utf-8")
    (kit / "labels.json").write_text(json.dumps(lab, ensure_ascii=False, indent=1), encoding="utf-8")


def problems(kit: Path) -> list[str]:
    lab = json.loads((kit / "labels.json").read_text(encoding="utf-8"))
    have = {p.name for p in kit.iterdir()} - {"labels.json"}
    out = [f"في المجلد بلا عنوان أو في العناوين بلا ملف: {f}" for f in sorted(have ^ set(lab))]
    if "texts.md" not in lab:
        out.append("ينقص texts.md: نصوص المنشورات تُؤرشف مع الملفات")
    for f, title in lab.items():
        if f != "texts.md" and not VIDEO.fullmatch(f):
            out.append(f"الاسم لا يدل على القصة: {f} (الصيغة fb_9x16_01_story-name.mp4)")
        if not re.search(r"[\u0621-\u064a]", title):
            out.append(f"بلا عنوان عربي: {f}")
        if f in have and not 0 < (kit / f).stat().st_size <= MAX_MB * 1024 * 1024:
            out.append(f"فارغ أو فوق {MAX_MB} م.ب: {f}")
    if not any(f.endswith(".mp4") for f in lab):
        out.append("لا فيديو في المجلد")
    return out


def archive(project: Path, src: Path) -> None:
    pub, fb = load(project)
    slug = pub["slug"]
    with tempfile.TemporaryDirectory() as t:
        build(project, src, Path(t))
        sp.run(["bash", str(ROOT / "tools/stage_facebook.sh"), slug, t], check=True)
        stamp = sp.run(["sha256sum", *sorted(str(p) for p in Path(t).iterdir())], check=True, capture_output=True, text=True).stdout
    # البصمات تجعل كل نسخة جديدة تغيّر الملف فينطلق سير العمل
    req = {"slug": slug, "title": fb["title"], "sha256": {Path(l.split(maxsplit=1)[1]).name: l.split()[0] for l in stamp.splitlines()}}
    path = ROOT / "ops/facebook" / f"{slug}.json"
    path.write_text(json.dumps(req, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    rel = str(path.relative_to(ROOT))
    git = ["git", "-C", str(ROOT)]
    sp.run([*git, "add", rel], check=True)
    if sp.run([*git, "diff", "--cached", "--quiet", "--", rel]).returncode == 0:
        print("✅ الأرشيف مطلوب بهذه الملفات نفسها من قبل"); return
    sp.run([*git, "commit", "-qm", f"📦 أرشفة نسخ فيسبوك: {fb['title']}", "--", rel], check=True)
    sp.run([*git, "push", "-q", "origin", "HEAD"], check=True)
    print(f"✅ دُفعت إلى الأرشيف. بعد الشوط: python3 tools/facebook_kit.py --verify {project}\n⛔ لا ترسل الملفات في المحادثة: الرابط وحده.")


def verify(project: Path) -> None:
    slug, want = load(project)[0]["slug"], set(labels(project))
    rels = json.loads(sp.run(["gh", "api", f"repos/{REPO}/releases?per_page=100"], check=True, capture_output=True, text=True).stdout)
    rel = next((r for r in rels if r["tag_name"] == f"{slug}-facebook"), None)
    if not rel:
        raise SystemExit(f"⛔ لا أرشيف باسم {slug}-facebook بعد")
    have = {a["name"] for a in rel["assets"]}
    if have != want:
        raise SystemExit(f"⛔ الأرشيف لا يطابق. ناقص: {sorted(want - have)} · زائد: {sorted(have - want)}")
    # المالك 2026-12-27: سُمع توجيه إنجليزي في ريل منشور، فلا يُسلَّم رابط قبل أن يجتاز صوت كل ملف فيه
    voice = next((r for r in rels if r["tag_name"] == f"{slug}-voice"), {"assets": []})
    reports = [json.loads(sp.run(["gh", "api", "-H", "Accept: application/octet-stream", f"repos/{REPO}/releases/assets/{a['id']}"],
                                 check=True, capture_output=True, text=True).stdout)
               for a in voice["assets"] if a["name"].startswith("speech_")]
    bad = spoken_language_guard.unheard({a["name"]: a.get("digest") or "" for a in rel["assets"]}, reports)
    if bad:
        raise SystemExit(f"⛔ لم يجتز صوتها فحص اللغة المنطوقة (speech-check.yml) أو لم يُفحص بعد: {bad}")
    print(f"✅ {len(have)} ملفات في الأرشيف، ولا كلام غير عربي في صوتها\n{rel['html_url']}")


def main(argv: list[str]) -> None:
    if argv[:1] == ["--check"] and len(argv) == 2:
        bad = problems(Path(argv[1]))
        sys.exit("⛔ " + "\n⛔ ".join(bad) if bad else 0)
    elif argv[:1] == ["--verify"] and len(argv) == 2:
        verify(Path(argv[1]))
    elif len(argv) == 2:
        archive(Path(argv[0]).resolve(), Path(argv[1]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
