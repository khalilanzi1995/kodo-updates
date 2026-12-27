#!/usr/bin/env bash
# set-lock.sh "قفل کن|باز کن" شناسه [پیام]
set -euo pipefail
app=$(printf '%s' "$2" | tr -d '[:space:]')
[[ "${app,,}" == kodo ]] && app=KODO
[[ "$app" =~ ^[A-Za-z][A-Za-z0-9._-]*$ ]] || { echo "::error::شناسه درست نیست: $app"; exit 1; }
case "$1" in
  "قفل کن") jq --arg a "$app" --arg m "${3:-}" '.locked[$a] = $m' lock.json > lock.tmp ;;
  "باز کن")
    jq -e --arg a "$app" '.locked | has($a)' lock.json >/dev/null || { echo "::error::این برنامه قفل نبود: $app"; exit 1; }
    jq --arg a "$app" 'del(.locked[$a])' lock.json > lock.tmp ;;
  *) echo "::error::$1"; exit 1 ;;
esac
mv lock.tmp lock.json
