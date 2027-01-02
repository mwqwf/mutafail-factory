#!/usr/bin/env bash
# يختم حمولة مجموعة ريلز مستقلة ويدفعها مشفّرة إلى فرع sealed/<slug>-state، فيقرؤها sealed-publish.yml بحقل sealed_branch.
# بديل الإصدار المسوّدة للجلسة السحابية التي لا تنشئ إصدارات. (إذن المالك الدائم 2026-12-23 بدفع الوسائط المشفّرة إلى هذا الفرع)
# الاستعمال: bash tools/stage_reels.sh <slug> <مجلد_النصوص> <مجلد_الريلز>
set -euo pipefail
SLUG="$1"; TXT="$2"; REELS="$3"; ROOT="$(cd "$(dirname "$0")/.." && pwd)"
python3 "$ROOT/tools/reels_text_gate.py" "$TXT"   # كل حراس النص، قبل أي أرشفة أو ختم
python3 "$ROOT/tools/reel_rules_gate.py" "$TXT" "$REELS"   # المؤثرات المسموعة والكابشن، بأي أداة صُنعت الصور
# نسخ فيسبوك إلى أرشيفها مع كل رفع (أمر المالك 2026-12-24)، فلا تُنسى ولا تُرسل في المحادثة. للبروفة وحدها: FB_ARCHIVE=0
[ "${FB_ARCHIVE:-1}" = 0 ] || python3 "$ROOT/tools/facebook_kit.py" "$TXT" "$REELS/../facebook"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
mkdir -p "$W/proj/reels"
cp "$TXT"/*.json "$TXT"/*.md "$W/proj/"
python3 - "$W/proj" "$REELS" <<'PY'
import json, pathlib, shutil, sys
p, src = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
pub = json.loads((p / "publish.json").read_text(encoding="utf-8"))
for r in pub["reels"]:
    shutil.copy(src / r["file"], p / "reels" / r["file"])          # غياب ملف واحد يُسقط الختم
    tl = src.parent / (pathlib.Path(r["file"]).stem + ".timeline.json")   # زمن الحركة الفعلي من tools/mkreel_short.py
    r["short"]["motion_seconds"] = json.loads(tl.read_text(encoding="utf-8"))["motion_seconds"]
(p / "publish.json").write_text(json.dumps(pub, ensure_ascii=False, indent=1), encoding="utf-8")
PY
bash "$ROOT/tools/seal.sh" "$W/proj" "$W/sealed"
cd "$W/sealed"
split -b 45m -d payload.enc part_ && rm payload.enc && sha256sum part_* key.enc > SHA256SUMS
git init -q && git checkout -q --orphan "sealed/$SLUG-state" && git add -A
git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "حمولة مختومة: $SLUG [skip ci]"
git push -q -f "$(git -C "$ROOT" remote get-url origin)" "sealed/$SLUG-state:sealed/$SLUG-state"
echo "✅ دُفعت الحمولة المختومة إلى sealed/$SLUG-state"
