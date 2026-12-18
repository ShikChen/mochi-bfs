#!/bin/bash
set -eu
cd "$(dirname "$0")"
ulimit -c 0
export PYTHONDONTWRITEBYTECODE=1
unset TRACE LEN
python3 examples.py
for name in sector force reward bottom thin mix joinlate probe weight; do
  g++ -std=c++17 -O3 "$name.cpp" -o "$name"
done
python3 line.py
python3 free.py
