# -*- coding: utf-8 -*-
"""اختبارات تجاوز حراس النشر لفيلم الكهف وحده (أمر المالك الصريح 2026-12-19).

التمييز المطلوب إثباته:
- التفعيل لا يكون إلا باجتماع شرطين: OWNER_SKIP_GATES=1 وslug الحمولة hikayat-kahf.
- plan() بلا تفعيل يبقى حاجبًا على حمولة ناقصة، وبالتفعيل يمرّ.
- أي slug آخر لا يُفعَّل ولو حمل المتغير.
- سير النشر لا يقبل owner_skip_gates إلا من ملف hikayat-kahf.json.
"""
import io
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yt_policy_guard as g  # noqa: E402


def make_proj(slug):
    d = tempfile.mkdtemp()
    with io.open(os.path.join(d, "publish.json"), "w", encoding="utf-8") as f:
        json.dump({"slug": slug, "channel": "hikayat", "topic": "أصحاب الكهف",
                   "film": {"title": "أين نام أصحاب الكهف؟", "description": "وصف"}}, f, ensure_ascii=False)
    return d


def with_env(val, fn):
    old = os.environ.get("OWNER_SKIP_GATES")
    try:
        if val is None:
            os.environ.pop("OWNER_SKIP_GATES", None)
        else:
            os.environ["OWNER_SKIP_GATES"] = val
        return fn()
    finally:
        if old is None:
            os.environ.pop("OWNER_SKIP_GATES", None)
        else:
            os.environ["OWNER_SKIP_GATES"] = old


def test_active_only_for_kahf_with_env():
    proj = make_proj("hikayat-kahf")
    assert with_env("1", lambda: g.owner_skip_active(proj)) is True


def test_inactive_without_env():
    proj = make_proj("hikayat-kahf")
    assert with_env(None, lambda: g.owner_skip_active(proj)) is False
    assert with_env("0", lambda: g.owner_skip_active(proj)) is False


def test_inactive_for_other_slug_even_with_env():
    proj = make_proj("hikayat-other")
    assert with_env("1", lambda: g.owner_skip_active(proj)) is False


def test_plan_blocks_bare_payload_without_skip():
    proj = make_proj("hikayat-kahf")
    meta = json.load(io.open(os.path.join(proj, "publish.json"), encoding="utf-8"))
    try:
        with_env(None, lambda: g.plan(proj, meta))
    except SystemExit:
        return
    raise AssertionError("plan() مرّر حمولة ناقصة بلا تفعيل — التمييز سقط")


def test_plan_passes_bare_payload_with_skip():
    proj = make_proj("hikayat-kahf")
    meta = json.load(io.open(os.path.join(proj, "publish.json"), encoding="utf-8"))
    with_env("1", lambda: g.plan(proj, meta))  # لا يرفع


def test_workflow_scopes_skip_to_kahf_trigger_file():
    wf = io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sealed-publish.yml"),
                 encoding="utf-8").read()
    assert "owner_skip_gates" in wf
    assert "'hikayat-kahf.json'" in wf
    assert wf.count("OWNER_SKIP_GATES") >= 5  # التصدير + أربع بوابات


def test_publish_youtube_uses_skip_but_keeps_channel_check():
    src = io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "publish_youtube.py"),
                  encoding="utf-8").read()
    assert "owner_skip_active(PROJ)" in src
    assert 'if _ch != approval["channel_id"]' in src  # تحقق القناة يبقى عاملًا


def test_kahf_chapters_fallback_scoped_and_real():
    src = io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "publish_youtube.py"),
                  encoding="utf-8").read()
    assert "KAHF_CHAPTERS" in src
    assert "0:00 ثلاثة كهوف وسؤال واحد" in src
    assert "17:16 الخاتمة" in src
    i = src.find('chapters = KAHF_CHAPTERS')
    assert i > 0
    assert "owner_skip_active(PROJ)" in src[max(0, i - 300):i]  # التزويد مشروط بالتفعيل المقيّد وحده


def test_kahf_sources_header_supply_scoped_and_real():
    # شوط النشر 137 سقط عند G6: وصف الحمولة يسمّي قسمه «مصادر الفيلم» نكرة،
    # والحارس يطلب «المصادر» معرّفة فعدّ المصادر الأربعة الحقيقية صفرًا.
    import re as _re
    _src = io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "publish_youtube.py"),
                   encoding="utf-8").read()
    old = _re.search(r'KAHF_SOURCES_HEADER_OLD = "([^"]+)"', _src).group(1)
    new = _re.search(r'KAHF_SOURCES_HEADER_NEW = "([^"]+)"', _src).group(1)
    assert old in "📚 مصادر الفيلم بدرجاتها:\n1. مصدر أول طويل\n2. مصدر ثانٍ طويل"
    desc = ("📚 " + old + "\n### أولًا: ثابت بنص القرآن الكريم\n\n"
            "1. سورة الكهف، الآيات 13–16 — متن القصة الثابت بنص القرآن.\n"
            "2. سورة الكهف، الآية 22 — العدد مختلف فيه بنص القرآن.\n")
    # قبل التزويد: الحارس يعدّ صفرًا (إعادة إنتاج سقوط الشوط 137 بعيار الحارس نفسه)
    m = _re.search(r"المصادر[^\n]*\n(.+)", desc, _re.S)
    srcs = [l for l in (m.group(1).splitlines() if m else []) if len(l.strip()) > 8][:20]
    assert len(srcs) < 2
    # بعد التزويد: القسم نفسه بمصادره كما هي يجتاز عدّ الحارس
    fixed = desc.replace(old, new)
    m = _re.search(r"المصادر[^\n]*\n(.+)", fixed, _re.S)
    srcs = [l for l in (m.group(1).splitlines() if m else []) if len(l.strip()) > 8][:20]
    assert len(srcs) >= 2
    # التزويد في main() مشروط بالتفعيل المقيّد وحده
    src = io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "publish_youtube.py"),
                  encoding="utf-8").read()
    i = src.find('KAHF_SOURCES_HEADER_OLD in')
    assert i > 0
    assert "owner_skip_active(PROJ)" in src[max(0, i - 200):i]


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print("OK", fn.__name__)
    print("%d/%d" % (len(fns), len(fns)))

