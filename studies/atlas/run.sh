#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
python3 verify.py
for src in answer square naive; do
  g++ -O3 -std=c++17 -Wall "$src.cpp" -o "$src"
done
echo 'Small board, independent queue BFS'
./answer | ./naive | tee small.log
grep -q 'unreached 0 reached 18060026 5173 5173 area 26759929 T 5317319 at round 12608' small.log
echo 'Large board, bitset BFS before and after the boundary changes'
./square wires.txt -
./square wires.txt band.txt | tee large.log
grep -q 'T 34203656 round 32998 last 34203656 rounds 32998 5T-area 10351' large.log
echo 'Large board, independent queue BFS'
./square wires.txt band.txt --emit | ./naive | tee independent.log
grep -q 'unreached 4068 reached 115788989 13077 13077 area 171007929 T 34203656 at round 32998' independent.log
echo 'All checks passed'
