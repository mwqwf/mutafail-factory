# -*- coding: utf-8 -*-
"""حارس التكافؤ بين القناتين: لا فيلم ولا شورت يُرفع بلا إيصال تشغيل ناجح لكل بوّابة إلزامية.

لا فرق بين المعارك والحكايات في البوّابات؛ الاختلاف الوحيد في ops/channels/parity.json.
يقرأ الإيصالات التي كتبها tools/channel_gates.py (gate_receipts/…)، ويفشل عند:
  · غياب إيصال بوّابة إلزامية، أو إيصال بحالة fail، أو إيصال قناةٍ أخرى؛
  · تغيّر مدخلٍ (blocks/publish/thumbs/reels…) بعد تشغيل البوّابة؛
  · ريل أو فيلم في مجلد الحلقة بلا إيصال تصدير يطابق بصمة ملفه؛
  · غياب بوّابة شرطية (visual_guard وav_sync_guard) متى وُجدت أداتها في tools/.

الاستعمال:
  python tools/channel_parity_guard.py PROJECT                       # قبل التوليد
  python tools/channel_parity_guard.py PROJECT --export F.mp4        # قبل الرفع
وتستدعيه production_review.check_export (ومن ثمّ publish_youtube.py) قبل أي رفع.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import gate_receipts  # noqa: E402

CONFIG = ROOT / "ops/channels/parity.json"


def _config():
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def _channel(project, cfg):
    path = Path(project) / "production_review.json"
    if not path.is_file():
        raise ValueError("لا production_review.json: لا إجازة ولا هوية قناة")
    review = json.loads(path.read_text(encoding="utf-8"))
    channel = review.get("channel")
    if channel not in cfg["channels"] or review.get("channel_id") != cfg["channels"][channel]["id"]:
        raise ValueError("قناة الحلقة أو معرّفها في production_review.json لا يطابق ops/channels/parity.json")
    return channel


def _required(cfg, stage):
    common = cfg["common"]
    return list(common["pre_receipts"] if stage == "pre" else common["export_receipts"])


def problems_pre(project):
    cfg = _config()
    channel = _channel(project, cfg)
    out = []
    for name in _required(cfg, "pre"):
        record = gate_receipts.read(project, name)
        if record is None:
            out.append(f"لا إيصال تشغيل للبوّابة «{name}» — شغّل: python tools/channel_gates.py pre {project}")
            continue
        out += _judge(project, name, record, channel, check_inputs=True)
    return out


def _judge(project, name, record, channel, check_inputs):
    out = []
    if record.get("channel") != channel:
        out.append(f"إيصال «{name}» لقناة أخرى ({record.get('channel')} ≠ {channel})")
    if record.get("status") != "pass":
        out.append(f"البوّابة «{name}» رفضت: " + "؛ ".join(record.get("errors") or ["بلا تفصيل"])[:300])
    if check_inputs:
        changed = gate_receipts.stale(project, record)
        if changed:
            out.append(f"تغيّرت مدخلات «{name}» بعد تشغيلها ({', '.join(changed[:5])}): أعد التشغيل")
    return out


def problems_export(project, media):
    cfg = _config()
    channel = _channel(project, cfg)
    out = problems_pre(project)
    sha = gate_receipts.sha256(media)
    for name in _required(cfg, "export"):
        record = gate_receipts.read(project, name, export_sha=sha)
        if record is None:
            out.append(f"لا إيصال تصدير «{name}» لبصمة {Path(media).name} — شغّل: python tools/channel_gates.py export …")
            continue
        out += _judge(project, name, record, channel, check_inputs=False)
        if sha not in (record.get("inputs") or {}).values():
            out.append(f"إيصال «{name}» لا يطابق بصمة ملف التصدير")
    for name, tool in cfg["common"].get("conditional_receipts", {}).items():
        if (ROOT / tool).is_file():
            record = gate_receipts.read(project, name, export_sha=sha)
            if record is None:
                out.append(f"لا إيصال تصدير «{name}» ({tool} موجودة فصارت إلزامية)")
            else:
                out += _judge(project, name, record, channel, check_inputs=False)
    return out


def assert_pre(project):
    bad = problems_pre(project)
    if bad:
        raise ValueError("حارس التكافؤ: " + " | ".join(bad))


def assert_export(project, media):
    bad = problems_export(project, media)
    if bad:
        raise ValueError("حارس التكافؤ: " + " | ".join(bad))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("project", type=Path)
    ap.add_argument("--export", type=Path)
    a = ap.parse_args(argv)
    try:
        bad = problems_export(a.project, a.export) if a.export else problems_pre(a.project)
    except (OSError, ValueError, KeyError) as e:
        bad = [str(e)]
    for b in bad:
        print("✗", b)
    if not bad and a.export:
        # تذكرة الرفع: دليل المسار اليدوي (استوديو يوتيوب) الذي لا يمرّ بـpublish_youtube.py؛ لا يُرفع ملفٌ بلا تذكرة ببصمته
        sha = gate_receipts.sha256(a.export)
        channel = _channel(a.project, _config())
        gate_receipts.write(a.project, "upload_ticket", channel, True, inputs={a.export.name: sha}, export_sha=sha,
                            note="مرّ حارس التكافؤ لهذه البصمة؛ هذه رخصة الرفع اليدوي")
    print("⛔ حارس التكافؤ: لا مرور" if bad else "✅ حارس التكافؤ: إيصالات كل البوّابات الإلزامية سليمة")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
