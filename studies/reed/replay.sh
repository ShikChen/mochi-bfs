#!/bin/bash
set -eu
cd "$(dirname "$0")"
ulimit -c 0
export PYTHONDONTWRITEBYTECODE=1
unset TRACE LEN
python3 boards.py
for module in sector thin mix joinlate split rim open;do
    g++ -O3 -std=c++17 -march=native "$module.cpp" -o "$module"
done
python3 proof.py
