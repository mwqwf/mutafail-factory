#!/usr/bin/env bash
# ختم فيلم بوسائطه بعد وصول مقاطعه، بلا دفع:
#   ١) النصوص والصور والبطاقات والخرائط ⇐ ops/sealed/<slug> (tools/stage_branch.sh بـSEAL_INTO، وفيه فحوص الصور والبطاقات)
#   ٢) المقاطع وحدها ⇐ <مجلد_الحالة> مجزّأةً مشفّرة، وتُدفع إلى الفرع sealed/<slug>-state الذي يقرؤه weekly-film.yml.
#      ⛔ لا تُوضع المقاطع في ops/sealed: حجمها نحو 2 غيغابايت فتثقل المستودع دائماً.
# لا يختم إن بقيت لقطة حيّة بلا مقطع أو منعت بوّابة المقاطع.
# الاستعمال: tools/seal_media.sh <slug> <مسار_مستودع_الصور> <مجلد_الحالة>
set -euo pipefail
SLUG="$1"; YM="$(cd "$2" && pwd)"; STATE="$3"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/ops/research/$SLUG"; MED="$YM/$SLUG"
[ -d "$SRC" ] && [ -d "$MED/clips" ] || { echo "⛔ لا مجلد بحث أو مقاطع لـ$SLUG"; exit 1; }
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/check" "$TMP/c"
cp -r "$SRC/." "$TMP/check/"
for d in images clips cards map; do [ ! -d "$MED/$d" ] || ln -s "$MED/$d" "$TMP/check/$d"; done
( cd "$ROOT/tools" && python3 - "$TMP/check" <<'PY'
import sys
import shot_image_gate, clip_policy
p = sys.argv[1]
m = shot_image_gate.missing_clips(p)
if m:
    sys.exit("⛔ لقطات حيّة بلا مقطع (%d): %s" % (len(m), " ".join(m[:20])))
e, w = clip_policy.check(p)
for x in w: print("⚠️", x)
if e:
    sys.exit("⛔ بوّابة المقاطع: " + " | ".join(e[:10]))
print("✓ كل اللقطات الحيّة لها مقاطع، وبوّابة المقاطع تجيزها")
PY
)
SEAL_INTO="$ROOT/ops/sealed/$SLUG" bash "$ROOT/tools/stage_branch.sh" "$SLUG" "$SRC" "$MED"
cp -rl "$MED/clips" "$TMP/c/clips" 2>/dev/null || cp -r "$MED/clips" "$TMP/c/clips"
rm -rf "$STATE"; bash "$ROOT/tools/seal.sh" "$TMP/c" "$STATE"
cd "$STATE" && split -b 90m -d payload.enc part_ && rm payload.enc && sha256sum part_* key.enc > SHA256SUMS
echo "✅ مقاطع $SLUG مختومة في $STATE ($(du -sh . | cut -f1)) — تنتظر الدفع إلى sealed/$SLUG-state"
