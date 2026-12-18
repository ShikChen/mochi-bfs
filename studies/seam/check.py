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


def verify(name, level, tiles):
    text = Path(__file__).with_name(name).read_text().splitlines()
    w, b, n = map(int, text[0].split())
    roots = list(map(int, text[1].split()))
    assert len(roots) == 8 and len(text) == n+2
    tab = []
    vectors = []
    freq = Counter()
    for line in text[2:]:
        items = line.split()
        if len(items) == 4:
            vectors.append(Counter({tiles.index(line)+1: 1}))
            tab.append(basic(*map(int, items[:3]), items[3]))
        else:
            i, j = map(int, items)
            assert 0 <= i < len(tab) and 0 <= j < len(tab)
            assert sum(vectors[i].values()) == sum(vectors[j].values())
            vectors.append(vectors[i]+vectors[j])
            tab.append(join(tab[i], tab[j], freq))
    assert all(0 <= i < n for i in roots)
    modules = [tab[i] for i in roots]
    nums = [p.last for p in modules]
    print(name, 'leaves', n-sum(freq.values()), 'joins', dict(freq))
    for m, p in enumerate(modules):
        assert p[:3] == (w-2*(m & 1), b-(m & 2), b-2*(m >> 2))
        assert p.depth == modules[0].depth
        print(' ', m, p)
    total = Counter()
    for root in roots:
        assert sum(vectors[root].values()) == 2**level
        total += vectors[root]
    leaf_count = 8 << level
    assert set(total) == set(range(1,9))
    xs, ys, fs = 0, 0, 0
    for i in sorted(total):
        x, y, z, h, n = parameters(tiles[i-1])
        xs += total[i]*(2*x+1)
        ys += total[i]*(y+z+1)
        fs += total[i]*n
        print('  ID', i, 'count', total[i], 'percent', format(Decimal(100*total[i])/leaf_count, '.7f'),
              'if +1', format(Decimal(sum(nums) + total[i]) * 100 / (8*w*b), '.8f'))
    assert xs*ys == w*b*8*leaf_count and fs==sum(nums)
    assert Fraction(fs+total[7],8*w*b)>Fraction(203,1000)
    mean = Fraction(sum(nums), 8)
    ratio = mean / (w*b)
    print('mean', mean)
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


def targets(row):
    w,b,c,code = row.split()
    sites = [(i,j) for i in range(1,int(w)) for j in range(1-int(b),int(c)) if (i-j)%2 == 0]
    cells = {z for z,bit in zip(sites, bin(int(code,16))[2:].zfill(len(sites))) if bit=='1'}
    dist = {(0,0):0}
    q = deque(dist)
    while q:
        i,j = q.popleft()
        for x in (i-1,i+1):
            for y in (j-1,j+1):
                if (x,y) in cells and (x,y) not in dist:
                    dist[x,y] = dist[i,j]+1
                    q.append((x,y))
    assert len(cells)+1==len(dist)
    return dist, {z for z in dist if dist[z]==27}


if __name__=='__main__':
    local_test()
    tiles=Path(__file__).with_name('tiles.txt').read_text().splitlines()
    forms=[parameters(row) for row in tiles]
    assert len(tiles)==len(set(tiles))==12
    assert seeds('blocks.txt')=={tiles[i-1] for i in [2,3,5,6,7,9,10,11,12]}
    assert [tuple(map(int,row.split())) for row in
            Path(__file__).with_name('values.txt').read_text().splitlines()]==forms
    past=Path(__file__).with_name('baseline.txt').read_text().strip()
    assert parameters(past)==(12,8,10,13,95) and forms[7]==(12,8,10,13,96)
    a,S=targets(past)
    b,T=targets(tiles[7])
    assert (len(a),len(b),len(S&T),len(S-T),len(T-S))==(292,290,80,15,16)
    assert all(a[i,-(i%2)]==i for i in range(11))
    assert all(b[i,j]==i for i,j in enumerate([0,-1,0,-1,0,-1,0,-1,0,1,2,1,2]))
    print('Local BFS and five joins passed. Shared / lost / added:',len(S&T),len(S-T),len(T-S))
    s=verify('short.txt',13,tiles)
    assert s==Fraction(1744849,8608032)>Fraction(2027,10000)
    r=verify('eight96.txt',96,tiles)
    assert r==Fraction(6329881319384363267763594459583,31227759550768338662711138650980)
    assert 0 < Fraction(2027004629997103,10**16)-r < Fraction(138,10**18)
    assert Fraction(20270046299971016,10**17)<r
