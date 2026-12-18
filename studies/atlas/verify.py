"""Verify the diagonal construction from occupancy bits alone (Python 3.9+)."""
from pathlib import Path
from collections import deque
from fractions import Fraction

assert __debug__, "Run without -O"
ROWS = Path(__file__).with_name("cells.hex").read_text().splitlines()
assert len(ROWS) == 8


def decode(m):
    bits = f"{int(ROWS[m], 16):0823b}"
    sites = [(u, v) for u in range(-17, 18) for v in range(-23, 24)
             if (u - v) % 2 == 0]
    assert len(bits) == len(sites) == 823
    return {z for z, b in zip(sites, bits) if b == '1'} | {(-18, 0)}


def children(m):
    return (2 + (m >> 1 & 1) + 4*(m & 1), (m >> 2) + 4*(m & 1))


def check(a, b, m, points, strict=False):
    gate = {(-a, 0), (1-a, -1), (2-a, 0)}
    assert gate <= points and (1-a, 1) not in points
    for u, v in points:
        assert (u-v) % 2 == 0
        if (u, v) in gate:
            continue
        assert -a < u < a and abs(v) < b
        if strict:
            assert abs(u) <= a-3 and abs(v) <= b-3
        assert u > 2-a or v >= 0
        assert not (m & 1) or u <= a-3
        assert not (m & 2) or v >= 3-b
        assert not (m & 4) or v <= b-3

    # Convert to ordinary grid coordinates before doing a four-neighbour BFS.
    free = {((u+v)//2, (u-v)//2) for u, v in points}
    assert len(free) == len(points)
    start = (-a//2, -a//2)
    free.remove(start)
    todo = deque([start])
    layers = []
    while todo:
        layers.append(len(todo))
        for _ in range(len(todo)):
            x, y = todo.popleft()
            for z in ((x+1, y), (x-1, y), (x, y-1), (x, y+1)):
                if z in free:
                    todo.append(z)
                    free.remove(z)
    assert not free
    return len(layers)-1, layers[-1]


def merge(a, b, left, right):
    # left and right each contain (points, greatest distance, last count).
    top = max(left[1], right[1])
    points = {(u, -(u % 2)) for u in range(-b, -1)}
    for s, (data, d, _) in zip((-1, 1), (left, right)):
        assert top - d in (0, 2)
        if d < top:
            points.add((0, 0))
        for u, v in data - {(-a, 0)}:
            if d < top and (u, v) == (1-a, -1):
                v = 1
            z = (v, s*(u+a))
            assert z not in points
            points.add(z)
    return points, top+b-2, left[2]+right[2]


def table():
    a, b = 18, 24
    items = []
    for m in range(8):
        points = decode(m)
        items.append((points, *check(a, b, m, points)))
    for k in range(3):
        if k:
            items = [merge(a, b, *(items[c] for c in children(m))) for m in range(8)]
            a, b = b, 2*a
        print("level", k, "a,b", a, b)
        for m, (points, d, t) in enumerate(items):
            assert check(a, b, m, points) == (d, t)
            print(f"  m={m}  cells={len(points):4}  D={d:2}  last={t}")
            if k == 2:
                p, q, r = m & 1, (m >> 1) & 1, m >> 2
                assert d == 99 and t == 723 - 22*p - 16*(q+r)
        assert sum(i[2] for i in items) == 1392 * 2**k
    return a, b, items


if __name__ == "__main__":
    a, b, items = table()
    # Additional finite tests of the algebraic induction and the sealed frame.
    for k in range(3, 7):
        items = [merge(a, b, *(items[c] for c in children(m))) for m in range(8)]
        a, b = b, 2*a
        for m, (points, d, t) in enumerate(items):
            assert check(a, b, m, points) == (d, t)
            if k % 2 == 0:
                z = 2**(k//2-1)
                assert t == 696*z*z + (27 - 22*(m & 1) - 16*((m >> 1 & 1)+(m >> 2)))*z
        print("level", k, "m=7", items[7][1:])
    sealed = items[7]
    for _ in range(2):
        sealed = merge(a, b, sealed, sealed)
        a, b = b, 2*a
        assert check(a, b, 7, sealed[0], strict=True) == sealed[1:]
    print("sealed", a, b, sealed[1:])
    print("limit of the construction", Fraction(696, 2*36*48))
