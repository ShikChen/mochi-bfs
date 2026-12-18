"""Replay the lower-bound search from the nine base boards. Python 3.9+.

All legal splits using the five proof rules are considered within a finite
window of dimensions. The window is a speed heuristic, not a global bound.
"""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from check import basic, rules

def seeds():
    d = {}
    for line in Path(__file__).with_name('blocks.txt').read_text().splitlines()[2:]:
        parts = line.split()
        if len(parts) == 4:
            block = basic(*map(int, parts[:3]), parts[-1])
            d[block[:4]] = block.last
    assert len(d) == 9
    return d

def step(f, level):
    out = {}
    lookup = defaultdict(list)
    for (w, b, c, d), v in f.items():
        lookup[b, c, d].append((w, v))
    scale = 1 << (level//2)
    ww, bb = ((35.46, 23.09) if level % 2 else (23.09, 17.73))
    ww *= scale
    bb *= scale
    for (x, b, c, d), v in f.items():
        s = b+2
        w = s+c
        if level >= 8 and (abs(w-ww) > 8
                           or abs(x-bb) > 8):
            continue
        for gap, diff in rules:
            t = s-gap
            delay = max(s+d, t+d-diff)-2
            for y, n in lookup.get((t, w-t, d-diff), ()):
                if level >= 8 and (abs(y-bb) > 8 or abs(x-y) > 4):
                    continue
                key = (w, x, y, delay)
                if v+n > out.get(key, 0):
                    out[key] = v+n
    return out

def best(f):
    winner = (Fraction(0), None)
    for w, b, c, d in f:
        if b != c:
            continue
        total = 0
        for m in range(8):
            value = f.get((w-2*(m & 1), b-(m & 2), b-2*(m >> 2), d))
            if not value:
                break
            total += value
        else:
            winner = max(winner, (Fraction(total, 8*w*b), (w, b, d)))
    return winner

if __name__ == '__main__':
    f = seeds()
    for i in range(1, 20):
        f = step(f, i)
        ratio, parameters = best(f)
        print(i, len(f), parameters, ratio, float(ratio), flush=True)
    assert ratio >= Fraction(17394737, 85832112)
