# -*- coding: utf-8 -*-
"""متى يفتح باب الرفع في القناة؟ حدّ G3: رفعة واحدة كل 24 ساعة وأربع في 7 أيام (yt_policy_guard).

الهرمزان 2026-12-23: اجتاز الفيلم كل حارس، ثم رفضه G3 بعد عشرين دقيقة من شوط الرفع لأن خيبر رُفع قبل 19 ساعة، ولم يقله أحد من قبل.
الآن يُقال الموعد في بروفة الرفع قبل المونتاج، وفي أول خطوة من شوط الرفع، وينتظر الشوط ما قرب منه. الحارس نفسه لا يتغير ويحكم وقت الرفع.

  python tools/upload_window.py PROJECT                  # يطبع الموعد
  python tools/upload_window.py PROJECT --max-wait 90    # خروج 1 إن كان أبعد من 90 دقيقة
  python tools/upload_window.py PROJECT --wait           # ينتظر حتى يفتح
"""
from __future__ import annotations

import datetime as dt
import os
import sys
import time

MARGIN = dt.timedelta(minutes=1)


def opens(times: list, now: dt.datetime, day_cap: int, week_cap: int) -> dt.datetime:
    """أول لحظة يجيز فيها الحدّان رفعة جديدة."""
    ts = sorted(times)
    at = now
    for cap, span in ((day_cap, dt.timedelta(days=1)), (week_cap, dt.timedelta(days=7))):
        if len(ts) >= cap:
            at = max(at, ts[-cap] + span + MARGIN)
    return at


def for_project(proj: str, now: dt.datetime | None = None) -> tuple:
    """(الموعد، الدقائق الباقية) من سجل الرفعات."""
    import yt_policy_guard as y
    now = now or dt.datetime.now(dt.timezone.utc)
    ch = y.project_channel(proj)
    cid = y.CHANNEL_IDS.get(ch or "", ch)
    led = y.load_ledger()
    if cid not in led:                       # قناة غير معروفة: الأشدّ من القناتين لا «مفتوح» كاذب
        cids = list(led)
    else:
        cids = [cid]
    at = max([opens([t for t in (y._ts(e.get("at", "")) for e in led[c]) if t], now, y.DAY_CAP, y.WEEK_CAP) for c in cids] or [now])
    return at, (at - now).total_seconds() / 60


def line(at: dt.datetime, left: float) -> str:
    if left <= 0:
        return "✅ باب الرفع مفتوح الآن (حدّ 24 ساعة و7 أيام)"
    return "⏳ باب الرفع يفتح %s بتوقيت الجزائر (بعد %d دقيقة): رفعة واحدة في 24 ساعة" % (
        (at + dt.timedelta(hours=1)).strftime("%Y-%m-%d %H:%M"), round(left))


def no_new_upload(proj: str) -> bool:
    """استئناف فيلم مرفوع سلفاً: لا رفعة فيلم جديدة يحكمها الموعد."""
    import opening_gate
    return bool(os.environ.get("FILM_VIDEO_ID") or opening_gate.already_up(proj))


def main(a: list) -> int:
    import yt_policy_guard
    if yt_policy_guard.private_upload():
        print("🔒 رفع خاص: لا ينتظر موعدًا ولا يمنعه حدّ (أمر المالك 2026-12-23)")
        return 0
    if no_new_upload(a[0]):
        print("↻ لا رفعة فيلم جديدة: لا موعد يُنتظر")
        return 0
    at, left = for_project(a[0])
    print(line(at, left), flush=True)
    if "--max-wait" in a and left > float(a[a.index("--max-wait") + 1]):
        print("::error::الموعد بعيد: أعد إطلاق الرفع قربه، ولا داعي لإعادة أي شيء آخر")
        return 1
    if "--wait" in a and left > 0:
        time.sleep(left * 60)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
