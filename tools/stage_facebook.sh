#!/usr/bin/env bash
# يختم نسخ فيسبوك جاهزة ويدفعها مشفّرة إلى sealed/<slug>-facebook-state، فيضعها facebook-archive.yml في إصدار <slug>-facebook.
# الاستعمال: bash tools/stage_facebook.sh <slug> <مجلد فيه الملفات وlabels.json {ملف: عنوان عربي}>
set -euo pipefail
SLUG="$1"; SRC="$2"; ROOT="$(cd "$(dirname "$0")/.." && pwd)"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
python3 -c "import json,os,sys;d=sys.argv[1];assert set(json.load(open(d+'/labels.json')))==set(os.listdir(d))-{'labels.json'}" "$SRC"
bash "$ROOT/tools/seal.sh" "$SRC" "$W/sealed"; cd "$W/sealed"
split -b 45m -d payload.enc part_ && rm payload.enc && sha256sum part_* key.enc > SHA256SUMS
B="sealed/$SLUG-facebook-state"
git init -q && git checkout -q --orphan "$B" && git add -A
git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "نسخ فيسبوك مختومة: $SLUG [skip ci]"
git push -q -f "$(git -C "$ROOT" remote get-url origin)" "$B:$B"
echo "✅ دُفعت إلى $B"
