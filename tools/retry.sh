#!/usr/bin/env bash
# يعيد الأمر حتى أربع مرات بمهلة متزايدة: عطل شبكة عابر لا يُسقط شوطًا (الكهف 2026-12-18: سقط الشوط عند جلب الشيفرة وحده).
#   bash tools/retry.sh gh release upload ...
for i in 1 2 3 4; do
  "$@" && exit 0
  rc=$?
  [ "$i" = 4 ] && exit "$rc"
  echo "::warning::المحاولة $i أخفقت ($1) — إعادة بعد $((i * i * 10)) ث"; sleep $((i * i * 10))
done
