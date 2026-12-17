#!/usr/bin/env bash
# env: JOB SRC TEXT POS CB TOKEN
set -uo pipefail
fail() { echo "FAILED: $1" >&2; [ -n "${CB:-}" ] && curl -sS -m 30 -X POST "$CB/render-failed/$JOB" -H "authorization: Bearer $TOKEN" -H 'content-type: application/json' -d "{\"error\":\"$1\"}" || true; exit 1; }
if [ -n "${CB:-}" ]; then
  P=$(curl -fsS -m 30 "$CB/render-job/$JOB" -H "authorization: Bearer $TOKEN") || fail "params"
  SRC=$(printf %s "$P" | python3 -c 'import json,sys;print(json.load(sys.stdin)["src"])')
  export TEXT; TEXT=$(printf %s "$P" | python3 -c 'import json,sys;print(json.load(sys.stdin)["text"])')
  POS=$(printf %s "$P" | python3 -c 'import json,sys;print(json.load(sys.stdin)["pos"])')
fi
curl -fsSL --proto '=http,https' --max-filesize 30000000 -m 60 -A 'Mozilla/5.0 GifRelay' -o src.bin "$SRC" || fail "download"
python3 render.py src.bin out.mp4 "$POS" || fail "render"
[ -s out.mp4 ] || fail "empty"
if [ -n "${CB:-}" ]; then
  curl -fsS -m 90 -X POST "$CB/render-done/$JOB" -H "authorization: Bearer $TOKEN" -H 'content-type: video/mp4' --data-binary @out.mp4 || fail "callback"
fi
echo done
