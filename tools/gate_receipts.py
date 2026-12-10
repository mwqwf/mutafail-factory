"""إيصالات تشغيل البوّابات: سجلٌّ مبصوم بمدخلات كل بوّابة، تقرؤه tools/channel_parity_guard.py.

الإيصال ملف JSON في <المشروع>/gate_receipts/<بوّابة>.json (أو gate_receipts/export/<بصمة_الملف>/ للتصدير).
يسجَّل فيه الاسم والقناة والحالة (pass|fail) ومدخلاتها ببصماتها؛ فإذا تغيّر مدخلٌ بعد التشغيل سقط الإيصال.
"""
import hashlib
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def project_inputs(project):
    """الملفات التي تحكم بوّابات النصّ والتغليف: ما وُجد منها فقط، بمساراتها النسبية."""
    project = Path(project)
    names = ("blocks.json", "publish.json", "thumbs.json", "reels.json", "shotlist.json", "shots.json",
             "cards.json", "script.md", "sources.md", "meta.md", "production_plan.md", "production_review.json")
    files = [project / n for n in names if (project / n).is_file()]
    files += sorted(project.glob("reels/*/blocks.json"))
    return {str(f.relative_to(project)): sha256(f) for f in files}


def folder(project, export_sha=None):
    base = Path(project) / "gate_receipts"
    return base / "export" / export_sha if export_sha else base


def write(project, gate, channel, ok, errors=(), inputs=None, export_sha=None, note=""):
    path = folder(project, export_sha)
    path.mkdir(parents=True, exist_ok=True)
    record = {
        "gate": gate,
        "channel": channel,
        "status": "pass" if ok else "fail",
        "errors": [str(e) for e in errors][:30],
        "inputs": inputs if inputs is not None else project_inputs(project),
        "tool_sha256": {n: sha256(ROOT / "tools" / n) for n in ("channel_gates.py", "gate_receipts.py")
                        if (ROOT / "tools" / n).is_file()},
        "at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "note": note,
    }
    target = path / (gate + ".json")
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(target)
    return record


def read(project, gate, export_sha=None):
    path = folder(project, export_sha) / (gate + ".json")
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def stale(project, record):
    """أسماء المدخلات التي تغيّرت أو اختفت أو أُضيفت بعد تشغيل البوّابة (للمشروع لا للتصدير)."""
    now = project_inputs(project)
    old = record.get("inputs") or {}
    return sorted(set(old) ^ set(now) | {k for k in old if k in now and old[k] != now[k]})
