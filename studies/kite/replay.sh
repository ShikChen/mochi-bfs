#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
ulimit -c 0
ulimit -v 196608
export PYTHONDONTWRITEBYTECODE=1
mkdir -p f1 bin
if [ "${1:-all}" != boards ]; then
    python3 cover.py
    g++ -std=c++17 -O3 -march=native families.cpp -o bin/families
    for s in 0 1; do
        for a in {0..11}; do
            python3 layout.py "$s" "$a" 1 1 | bin/families > "f1/$s-$a"
        done
    done
    python3 rules.py
fi
g++ -std=c++17 -O3 verify.cpp -o bin/verify
python3 check.py
python3 hits.py
python3 check.py --stream | bin/verify
