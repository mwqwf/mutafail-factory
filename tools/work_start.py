"""عرض قواعد التكليف قبل العمل والتحقق من سجل الاستلام وهوية القناة."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ".agents/skills/mutafail-factory/"
HIKAYAT = {
    "ops/branding/2026-11-27-v2/hikayat/hikayat_watermark_150x150.png": "7fe2e64595a49139f29b08ae287b99bdaff54c1c09d24d09d4a4e2a4e7ab91ca",
    "ops/branding/2026-11-27-v2/hikayat/hikayat_banner_2560x1440.jpg": "d10dc180c4d6c65606d7729ab66d6c536c0692cd0369772540dabc55bd448232",
    "ops/branding/2026-11-27-v2/hikayat/hikayat_youtube_icon_800x800.png": "91f0f0a0dbaa6bd423dde416ce5fd8ca92dd86772ce4391cd0d3c832716f3f04"
}
DIRECTIONS = {"history": "battles-direction.md", "hikayat": "hikayat-direction.md"}
# بصمة الحراس من سجل الحراس الموحّد (ops/guards/registry.json) مع أدوات المسار؛ لا قائمة يدوية تنسى حارسًا.
_BASE = ("work_start", "thrill_gate", "pre_generate", "image_prompts", "logocheck",
         "sfx_cues", "production_review", "envpaths", "guard_registry")
_REG = json.loads((ROOT / "ops/guards/registry.json").read_text(encoding="utf-8"))["guards"]
GUARDS = tuple(dict.fromkeys(_BASE + tuple(g.get("module", g["name"]) for g in _REG)))
DATA = ("ops/guards/registry.json", "ops/guards/ack_quiz.json", "tools/data/lexical_rules.json",
        "tools/data/media4k_rules.json", "assets/youtube/safezone_horizontal_1920x1080.png", "ops/studio/steps.json")

def assets(channel):
    if channel == "history":
        manifest = json.loads((ROOT / "assets/branding/manifest.json").read_text())
        return {p: entry["sha256"] for p, entry in manifest["assets"].items()}
    if channel == "hikayat":
        return HIKAYAT
    raise ValueError("قناة غير معروفة")

def snapshot(channel):
    docs = [SKILL + "SKILL.md", SKILL + "references/work-start.md",
            SKILL + "references/" + DIRECTIONS[channel]]
    paths = docs + ["tools/" + name + ".py" for name in GUARDS] + list(DATA)
    result = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in paths}
    for p, expected in assets(channel).items():
        result[p] = hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
        if result[p] != expected:
            raise ValueError("أصل الهوية غير مطابق: " + p)
    return docs, result

def require_production(project):
    """أمر المالك 2026-12-03: لا إنتاج بلا إقرار مختبَر بقراءة المتطلبات ولا بلا إيصال بوابة ما قبل الإنتاج."""
    import factory_ack
    import preproduction_gate
    factory_ack.require(Path(project))
    preproduction_gate.require(Path(project))

def check(project, channel):
    _, current = snapshot(channel)
    worker = os.environ.get("MUTAFAIL_WORKER", "").strip()
    stage = os.environ.get("MUTAFAIL_STAGE", "").strip()
    for path in (project / "work-start").glob("*.json"):
        record = json.loads(path.read_text(encoding="utf-8"))
        if (record.get("channel") == channel and record.get("revision") == current
                and (not worker or record.get("worker") == worker)
                and (not stage or record.get("stage") == stage)
                and all(str(record.get(k) or "").strip() for k in ("worker", "stage", "risk", "prevention"))):
            require_production(project)
            return
    raise ValueError("يلزم استلام الحراس الحاليين: python tools/work_start.py PROJECT " + channel)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("channel", choices=DIRECTIONS)
    keys = ("worker", "stage", "risk", "prevention")
    for key in keys:
        parser.add_argument("--" + key)
    args = parser.parse_args()
    docs, revision = snapshot(args.channel)
    for p in docs:
        print((ROOT / p).read_text(encoding="utf-8"))
    print("أصول القناة:", *assets(args.channel), sep="\n")
    fields = {key: (getattr(args, key) or "").strip() for key in keys}
    if any(fields.values()):
        if not all(fields.values()):
            parser.error("أكمل الوكيل والمرحلة والخطر وطريقة الوقاية")
        folder = args.project / "work-start"
        review_path = args.project / "production_review.json"
        if review_path.exists() and json.loads(review_path.read_text())["channel"] != args.channel:
            parser.error("القناة تخالف بطاقة الحلقة")
        if any(json.loads(f.read_text(encoding="utf-8")).get("channel") != args.channel
               for f in folder.glob("*.json") if not f.name.startswith("ack-")):
            parser.error("مجلد الحلقة مرتبط بقناة أخرى")
        folder.mkdir(parents=True, exist_ok=True)
        key = hashlib.sha256(json.dumps([fields["worker"], fields["stage"]]).encode()).hexdigest()
        record = dict(fields, channel=args.channel, revision=revision)
        with tempfile.NamedTemporaryFile("w", dir=folder, delete=False, encoding="utf-8") as fh:
            json.dump(record, fh, ensure_ascii=False, indent=2)
        os.replace(fh.name, folder / (key + ".json"))
        print("تم تسجيل الاستلام.")

if __name__ == "__main__":
    main()
