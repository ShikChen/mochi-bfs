#!/bin/bash
set -eu -o pipefail
cd "$(dirname "$0")"
python3 check.py
tmp=$(mktemp -d)
trap 'rm -f "$tmp/board" "$tmp/answer" "$tmp/smaller" "$tmp/naive" "$tmp/bitcheck" "$tmp/queue.log" "$tmp/bit.log"; rmdir "$tmp"' EXIT
for program in answer smaller naive bitcheck; do
  g++ -std=c++17 -Wall -Wextra -O3 "$program.cpp" -o "$tmp/$program"
done
for board in answer smaller; do
  echo "Checking $board"
  "$tmp/$board" > "$tmp/board"
  if [ "$board" = answer ]; then
    score=6376492; t=13896
    hash=a0e96bf9a0a789e5dea4fd7d54243af78fb5a299e032b00eff25096a25dc8143
  else
    score=6321270; t=13910
    hash=a4ed653c723f11e4cb50c510a6fb91debb18345e5894d5f7364feb7b3076954c
  fi
  (cd "$tmp" && echo "$hash  board" | sha256sum --check)
  "$tmp/naive" < "$tmp/board" | tee "$tmp/queue.log"
  "$tmp/bitcheck" < "$tmp/board" | tee "$tmp/bit.log"
  grep -q "unreached 0 .* T $score at round $t last $score rounds $t" "$tmp/queue.log"
  grep -q "T $score round $t last $score rounds $t 5T-area [1-9]" "$tmp/bit.log"
done
echo 'Both boards exceed 20%.'
