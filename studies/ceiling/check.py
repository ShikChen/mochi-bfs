"""Check the construction using only occupancy bits and pairs of indices."""
from collections import deque, Counter
from fractions import Fraction
from decimal import Decimal
from pathlib import Path
from typing import NamedTuple

assert __debug__, "Run without -O"


class Module(NamedTuple):
    w: int
    b: int
    c: int
    depth: int
    last: int


def basic(w, b, c, code):
    assert min(w, b, c) >= 8 and (w | b | c) % 2 == 0
    sites = [(i, j) for i in range(1, w) for j in range(1-b, c) if (i-j) % 2 == 0]
    assert len(code) == (len(sites)+3)//4
    mask = bin(int(code, 16))[2:].zfill(len(sites))
    assert len(mask) == len(sites)
    occupied = {z for z, x in zip(sites, mask) if x == '1'}
    assert {(i, j) for i, j in occupied if i <= 2 and j <= 2} == {(1, -1), (2, 0)}

    # Do a real BFS on the original square lattice. No depth labels in the file.
    unvisited = {((i+j)//2, (i-j)//2) for i, j in occupied}
    q = deque([(0, 0)])
    counts = []
    while q:
        counts.append(len(q))
        for _ in range(len(q)):
            x, y = q.popleft()
            for pos in [(x-1, y), (x+1, y), (x, y-1), (x, y+1)]:
                if pos in unvisited:
                    unvisited.remove(pos)
                    q.append(pos)
    assert not unvisited
    return Module(w, b, c, len(counts)-1, counts[-1])


# Five local joins from the proof. All branches retain their original second
# internal site. The first internal site may move by two units.
rules = {(0, 0), (0, 2), (0, -2), (2, 0), (2, -2)}


def join(left, right, freq):
    s, t = left.b+2, right.b
    assert s+left.c == t+right.c
    rule = s-t, left.depth-right.depth
    assert rule in rules
    freq[rule] += 1
    d = max(s+left.depth, t+right.depth)-2
    return Module(s+left.c, left.w, right.w, d, left.last+right.last)


def local_test():
    # Verify every possible extra contact in each fork. Only the first two
    # internal sites of a child can be adjacent to the trunk (see proof).
    for ds, dd in sorted(rules):
        t = 12
        s = t+ds
        a, b = 31+dd, 31
        d = max(s+a, t+b)-2
        board = {(i, -(i % 2)): i for i in range(s-1)}
        for sign, pos, depth in [(-1, s, a), (1, t, b)]:
            later = d == pos+depth
            if later:
                assert board.setdefault((pos, 0), pos) == pos
            board[pos+(1 if later else -1), sign] = d-depth+1
            board[pos, 2*sign] = d-depth+2
        for (x, y), dist in board.items():
            near = [board[i, j] for i in [x-1, x+1] for j in [y-1, y+1]
                    if (i, j) in board]
            assert all(abs(dist-z) == 1 for z in near)
            assert (x, y) == (0, 0) or dist-1 in near


def verify(name):
    text = Path(__file__).with_name(name).read_text().splitlines()
    w, b, n = map(int, text[0].split())
    roots = list(map(int, text[1].split()))
    assert len(roots) == 8 and len(text) == n+2
    tab = []
    freq = Counter()
    for line in text[2:]:
        items = line.split()
        if len(items) == 4:
            tab.append(basic(*map(int, items[:3]), items[3]))
        else:
            i, j = map(int, items)
            assert 0 <= i < len(tab) and 0 <= j < len(tab)
            tab.append(join(tab[i], tab[j], freq))
    assert all(0 <= i < n for i in roots)
    modules = [tab[i] for i in roots]
    nums = [p.last for p in modules]
    print(name, 'leaves', n-sum(freq.values()), 'joins', dict(freq))
    for m, p in enumerate(modules):
        assert p[:3] == (w-2*(m & 1), b-(m & 2), b-2*(m >> 2))
        assert p.depth == modules[0].depth
        print(' ', m, p)
    A = nums[0]
    B, C, E = [A - nums[j] for j in (1, 2, 4)]
    for m in range(8):
        assert nums[m] == A-B*(m & 1)-C*((m >> 1) & 1)-E*(m >> 2)
    mean = Fraction(sum(nums), 8)
    ratio = mean / (w*b)
    print('coefficients', (A, B, C, E), 'mean', mean)
    print('density', ratio, Decimal(ratio.numerator) / Decimal(ratio.denominator))
    assert ratio > Fraction(29, 144)
    return ratio


def seeds(name):
    rows=Path(__file__).with_name(name).read_text().splitlines()[2:]
    return set(row for row in rows if len(row.split())==4)


def parameters(row):
    w,b,c,mask=row.split()
    m=basic(int(w),int(b),int(c),mask)
    assert m.depth%2==1
    return (m.w//2,m.b//2,m.c//2,m.depth//2,m.last)


if __name__=='__main__':
    local_test()
    old=seeds("blocks.txt")
    assert len(old)==9 and seeds("record.txt")<=old
    forms=sorted(parameters(row) for row in old)
    P=Path(__file__).with_name("seeds.txt")
    assert [tuple(map(int,row.split())) for row in P.read_text().splitlines()]==forms
    assert verify("blocks.txt")==Fraction(17394737,85832112)
    r=verify("record.txt")
    assert r==Fraction(6571493979389012733504228575773,32426198462700419038101293850688)
    assert Fraction(20266001847080984,10**17)<r<Fraction(202660018470810,10**15)
