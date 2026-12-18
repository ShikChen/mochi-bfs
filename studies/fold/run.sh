#!/bin/bash
# Run from the extracted directory. Keep assertions enabled.
set -eu -o pipefail
python3 unpack.py
for f in certify square naive; do
  g++ -O3 -std=c++17 -march=native -Wall "$f.cpp" -o "$f"
done
./certify
./square small.txt
./square small.txt --emit | ./naive
./square large.txt
