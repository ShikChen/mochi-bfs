"""Rebuild the physical forks and check layer sizes by four-neighbour BFS."""
from collections import deque, Counter
from fractions import Fraction
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

if not __debug__:
    raise RuntimeError("Enable assertions")


class Shape(NamedTuple):
    W: int
    B: int
    C: int
    D: int
    F: int
    bits: int


def bfs(W, B, C, sites):
    assert min(W, B, C) >= 8 and not ((W | B | C) & 1)
    assert all(0 < i < W and -B < j < C and (i-j) % 2 == 0 for i, j in sites)
    assert {(i,j) for i,j in sites if i <= 2 and j <= 2} == {(1,-1), (2,0)}
    unseen = {((i+j)//2, (i-j)//2) for i,j in sites}
    q = deque([(0,0)])
    depth = -1
    while q:
        depth += 1
        last = len(q)
        for _ in range(last):
            x,y = q.popleft()
            for z in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if z in unseen:
                    unseen.remove(z)
                    q.append(z)
    assert not unseen and depth % 2 == 1
    special = [(1,3), (3,-3), (3,1-B), (W-1,1-B), (W-1,C-1)]
    bits = sum((z not in sites) << k for k,z in enumerate(special))
    if (3,-1) not in sites or (3,1) in sites or (4,2) in sites:
        bits &= ~2
    return Shape(W,B,C,depth,last,bits)


def leaf(row):
    W,B,C,code = row.split()
    W,B,C = map(int,(W,B,C))
    points = [(i,j) for i in range(1,W) for j in range(1-B,C) if not (i-j)%2]
    assert len(code) == (len(points)+3)//4
    bits = bin(int(code,16))[2:].zfill(len(points))
    assert len(bits) == len(points)
    A = {z for z,e in zip(points,bits) if e=='1'}
    return bfs(W,B,C,A), A


def neighbours(z):
    i,j = z
    return ((x,y) for x in (i-1,i+1) for y in (j-1,j+1))


@lru_cache(None)
def fork(s, t, dl, dr, a, b):
    # Represent only the common stem and two entrance points of each branch.
    assert s-t in (0,2) and t>=12
    end = max(s+dl,t+dr)
    path = {(i,0): i for i in range(0,end+1,2)}
    for u,sign,e,h in [(s,-1,dl,a),(t,1,dr,b)]:
        assert e in (-4,-2,0)
        if e==-4:
            assert h & 2
        if end==u+2:
            assert h & 1
        assert end <= u+2
        path[u+e+1,sign] = u+e+1
        path[u-2*(e==-4),2*sign] = u+e+2
    for i in range(1,end,2):
        if (i,-1) in path or (i,1) in path:
            continue
        for j in (-1,1):
            if all(abs(path[z]-i)==1 for z in neighbours((i,j)) if z in path):
                path[i,j] = i
                break
        else:
            raise AssertionError("No legal step")
    assert path[3,-1]==3 and (3,1) not in path and (4,2) not in path
    for z,d in path.items():
        near = [path[p] for p in neighbours(z) if p in path]
        assert all(abs(d-y)==1 for y in near)
        assert z==(0,0) or d-1 in near
    return set(path)-{(0,0)}


def join(L,R,dl,dr):
    s,t = L.B+2,R.B
    assert s+L.C == t+R.C and s-t in (0,2) and t>=12
    assert s+dl+L.D==t+dr+R.D
    # Subtracting t-12 just shortens a straight prefix by an even number.
    fork(12+s-t,12,dl,dr,L.bits&3,R.bits&3)
    a,b = L.bits,R.bits
    flags = ((b&4)>>2) | ((a&4)>>1) | ((a&24)>>1) | (b&16)
    return Shape(s+L.C,L.W,R.W,s+dl+L.D,L.F+R.F,flags)


def unfold(L,R,dl,dr,left,right):
    s,t = L.B+2,R.B
    A = fork(s,t,dl,dr,L.bits&3,R.bits&3).copy()
    for u,sign,sites in [(s,-1,left),(t,1,right)]:
        for i,j in sites:
            if (i,j) not in {(1,-1),(2,0)}:
                z = u+j,sign*i
                assert z not in A
                A.add(z)
    return A


def witness(filename, height, depth_limit):
    lines = Path(filename).read_text().splitlines()
    W,B,N = map(int, lines[0].split())
    roots = list(map(int, lines[1].split()))
    assert len(roots)==8 and all(0<=j<N for j in roots) and len(lines)==N+2
    nodes, boards, levels, seeds = [], [], [], set()
    cases = Counter()
    num_bfs = 0
    for i,row in enumerate(lines[2:]):
        tok=row.split()
        if len(tok)==4:
            v,A = leaf(row)
            seeds.add(row)
            k=0
        else:
            assert tok[-1]=='+' and len(tok)==5
            l,r,dl,dr = map(int,tok[:4])
            assert 0<=l<i and 0<=r<i and levels[l]==levels[r]
            k = levels[l]+1
            L,R = nodes[l],nodes[r]
            v = join(L,R,dl,dr)
            cases[L.B+2-R.B,dl,dr] += 1
            A = None
            if k<=depth_limit:
                A = unfold(L,R,dl,dr,boards[l],boards[r])
                assert v==bfs(v.W,v.B,v.C,A)
        num_bfs += A is not None
        boards.append(A)
        levels.append(k)
        nodes.append(v)
    for m,j in enumerate(roots):
        assert levels[j]==height
        assert nodes[j][:4] == (W-2*(m&1),B-(m&2),B-2*(m>>2),nodes[roots[0]].D)
    nums = [nodes[j].F for j in roots]
    ratio = Fraction(sum(nums),8*W*B)
    print(filename,'nodes',N,'different leaves',len(seeds),'BFS boards',num_bfs)
    print('forks',sorted(cases.items()))
    print('W0 B0 D',W,B,nodes[roots[0]].D)
    print('final counts',nums)
    print('exact',ratio,'percent',Decimal(ratio.numerator*100)/ratio.denominator)
    return ratio,seeds


if __name__=='__main__':
    a,small = witness('pivot5.txt',5,5)
    r,large = witness('pivot96.txt',96,5)
    assert a==Fraction(1895,9348)>Fraction(2027004629997103,10**16)
    assert r==Fraction(9379238933544849303500589219895,46251170313103538705905221260376)
    assert r > Fraction(20278922392775849,10**17)
    assert len(small)==11 and len(large)==16
    archive=set(Path('library.txt').read_text().splitlines())
    assert small|large <= archive
    print('All physical checks passed.')
