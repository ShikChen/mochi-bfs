#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
ulimit -c 0
ulimit -v 196608
export PYTHONDONTWRITEBYTECODE=1
mkdir -p f2 bin
python3 cover.py
g++ -std=c++17 -O3 -march=native all.cpp -o bin/all
for s in 0 1;do
  for a in {0..11};do
    python3 layout.py "$s" "$a" 2 9 | bin/all > "f2/$s-$a"
  done
done
python3 validate.py
python3 tally.py
g++ -std=c++17 -O3 index.cpp -o bin/index
python3 numbers.py
bin/index < ids > nodes
python3 sixcheck.py
python3 readout.py
