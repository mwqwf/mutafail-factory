#!/usr/bin/env bash
# ختم حمولة فيلم بوسائطه: ops/research/<slug> + yarmouk-media/<slug>/{images,clips,cards,map}
# ثم يكتب ops/sealed/<slug>. لا يختم إن بقيت لقطة حيّة بلا مقطع، أو منعت بوّابة المقاطع (قبل المونتاج لا بعده).
# الاستعمال: tools/seal_media.sh <slug> [مسار_مستودع_الصور]
set -euo pipefail
SLUG="$1"; YM="${2:-$(cd "$(dirname "$0")/../.." && pwd)/yarmouk-media}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/ops/research/$SLUG"; MED="$YM/$SLUG"
[ -d "$SRC" ] && [ -d "$MED" ] || { echo "⛔ لا مجلد بحث أو وسائط لـ$SLUG"; exit 1; }
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
cp -r "$SRC/." "$TMP/"
for d in images clips cards map; do [ -d "$MED/$d" ] && cp -r "$MED/$d" "$TMP/"; done
( cd "$ROOT/tools" && python3 - "$TMP" <<'EOF'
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
EOF
)
OUT="$ROOT/ops/sealed/$SLUG"; rm -rf "$OUT"; mkdir -p "$TMP/.s"
bash "$ROOT/tools/seal.sh" "$TMP" "$TMP/.s" >/dev/null 2>&1 || bash "$ROOT/tools/seal.sh" "$TMP" "$TMP/.s"
mkdir -p "$OUT" && cd "$TMP/.s" && split -b 90m -d payload.enc part_ && rm payload.enc && sha256sum part_* key.enc > SHA256SUMS && cp part_* key.enc SHA256SUMS "$OUT/"
echo "خُتم $SLUG بوسائطه: $(du -sh "$OUT" | cut -f1)"
