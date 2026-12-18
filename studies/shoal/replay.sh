#!/bin/bash
set -eu
cd "$(dirname "$0")"
ulimit -c 0
export PYTHONDONTWRITEBYTECODE=1
unset TRACE LEN
ulimit -v 196608
for module in sector thin mix joinlate split ledger relax block restrict fill test fold seam;do
    g++ -O3 -std=c++17 -march=native "$module.cpp" -o "$module"
done
./test
python3 possible.py
python3 exclude.py
python3 contrast.py
python3 proof.py
