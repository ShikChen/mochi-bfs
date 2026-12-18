#!/bin/bash
# Run inside search, in a fresh copy of the archive. Linux x86-64 with AVX2.
set -euo pipefail
for source in big blend extend aim; do
    g++ -O3 -std=c++17 -march=native "$source.cpp" -o "$source"
done
echo '9 12 1 0 3 0 11 0 0 0 0 0' | ./big 12 20 3200 1 bigc 48391
./blend bigc bc1 43754 64 17 6 14400 800 0
python3 child.py bc1 2
./extend bc1xx improved 188731 128 17 5 17500 460 0 33
./aim improved boost 433355 128 17 7 13240 1450 0 87
python3 ../route.py tile small | cmp - bc1.dat
python3 ../route.py tile seed | cmp - boost.dat
echo 'Both certificates matched byte for byte.'
