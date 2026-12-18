"""Check a periodic witness and the local capacity bound for a 4-state clock."""
from collections import Counter
from fractions import Fraction
from itertools import product

tile = (
    "2301",
    "10.0",
    "0.0.",
    ".010",
    "0123",
    ".010",
    "0.0.",
    "10.0",
)
deltas = [(0, 1), (1, 0), (0, -1), (-1, 0)]

def adj(p):
    y, x = p
    return {(y+dy, x+dx) for dy, dx in deltas}

def at(p):
    y, x = p
    return tile[y % len(tile)][x % len(tile[0])]

def main():
    if not __debug__: raise SystemExit("Run with assertions enabled")
    center = (0, 0)
    for lost in adj(center):
        reachable = set().union(*(adj(u) for u in adj(center) - {lost})) - {center}
        assert len(reachable) == 7
    h,w = len(tile),len(tile[0])
    assert h % 2 == w % 2 == 0
    c = Counter()
    for p in product(range(h), range(w)):
        t = at(p)
        c[t] += 1
        if t == '.':continue
        assert int(t) % 2 == sum(p) % 2
        s = [at(u) for u in adj(p) if at(u) != '.']
        assert str((int(t)+1)%4) in s
        assert all((int(t)-int(x))%4 in (1,3) for x in s)
        if t=='2':
            assert len({f for u in adj(p) if at(u)=='1'
                        for f in adj(u) if at(f)=='0'})==7
    print(w,h,sorted(c.items()),Fraction(c['0'],w*h))
    assert Fraction(c['0'],w*h)==Fraction(7,16)
    for r in range(0,65,2):
        assert sum(1 for y in range(-r,r+1) for x in range(-r,r+1)
            if abs(x)+abs(y)<=r and (x+y)%2==0)==(r+1)**2


def inspect_eight():
    trial=("0123210.010.010.0123210.4567",
           ".0.4.0.01210.0.0.01210.0.4.0")
    assert all(len(row)==28 for row in trial)
    cells = ((0,1,2,3,None,None),
             (-1,0,None,4,5,6),
             (0,1,2,3,None,None),
             (None,0,1,2,1,0),
             (-8,None,0,1,0,None),
             (-7,-8,None,0,None,0),
             (-6,-7,-8,None,0,1))
    def clock(p):
        y,x=p
        q,j=divmod(y,2)
        a=trial[j][(x-6*q)%28]
        return None if a=='.' else int(a)
    def lifted(p):
        y,x=p
        q,j=divmod(y,7)
        s,i=divmod(x-3*q,6)
        v=cells[j][i]
        return None if v is None else v+8*s
    for fun,w,h,needed in [(clock,28,2,18),(lifted,6,7,13)]:
        c=Counter()
        for p in product(range(h),range(w)):
            t=fun(p)
            if t is None:continue
            c[t]+=1
            assert t%2==sum(p)%2
            nb={fun(u) for u in adj(p)}-{None}
            assert (t+1)%8 in {v%8 for v in nb}
            assert all((t-v)%8 in (1,7) for v in nb)
            if fun==lifted:
                assert t+1 in nb and all(abs(v-t)==1 for v in nb)
        zeros=sum(count for t,count in c.items() if t%8==0)
        assert zeros==needed
        print(fun.__name__, sorted(c.items()),Fraction(zeros,h*w))

        x=y=0
        steps="RRRDDRRR" if fun==clock else "RRRDRRRR"
        path=[fun((y,x))]
        for step in steps:
            x+=int(step=="R")
            y+=int(step=="D")
            path.append(fun((y,x)))
        assert [t%8 for t in path]==[i%8 for i in range(9)]
        if fun==lifted:assert path==list(range(9))

if __name__=='__main__':
    main()
    inspect_eight()
    print("All checks passed")
