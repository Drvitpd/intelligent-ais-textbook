#!/bin/sh
# Lock each unlocked page in site/plain with its chapter code (codes live outside the repo).
# usage: sh site/lock.sh <codes_dir> <mkgate.js>
set -e
D=$(dirname "$0"); CODES=$1; MK=$2
BOOK="ระบบสารสนเทศทางบัญชีอัจฉริยะ"
for f in "$D"/plain/ch*.html; do
  fn=$(basename "$f"); nn=${fn#ch}; nn=${nn%.html}
  title=$(python3 -c "import json;print(json.load(open('$D/data/ch$nn.json'))['title'])")
  node "$MK" "$f" "$D/../docs/$fn" "$(cat "$CODES/ch$nn.txt")" "$nn" "$title" "$BOOK" IA
done
