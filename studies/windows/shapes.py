"""Finite geometry part of the bound 144/541. Run with Python 3, assertions on.
A main center is exceptional if its final neighbor mask is not one of
057, 0127, 0178, 0138 (up to symmetry). A tip is exceptional unless it
has just one neighbor, a diagonal main center. Call other tips isolated.
For each isolated tip, rotate its diagonal to (1,-1), without reflecting.
Read the true masks in a deterministic order, stopping at an exceptional
center or disconnected window. Here we explore all possible transcripts.
"""
from itertools import product
from collections import Counter

if not __debug__:
    raise RuntimeError('Keep assertions enabled.')


def add(p,q):
    return p[0]+q[0],p[1]+q[1]


def sub(p,q):
    return p[0]-q[0],p[1]-q[1]


def key(p):
    return tuple(sorted(map(abs,p)))


def twice(p):
    return 2*p[0],2*p[1]


dirs = set(product(range(-1,2),repeat=2)) - {(0,0)}


def ball(p):
    return {add(p,d) for d in dirs}


def masks(s):
    points = [(int(i)//3-1,int(i)%3-1) for i in s]
    return {frozenset((a*p[j],b*p[1-j]) for p in points)
            for a,b,j in product((-1,1),(-1,1),(0,1))}


good = set.union(*(masks(s) for s in ['057','0127','0178','0138','0']))
S = {(1,2),(1,1),(0,3),(2,2),(1,3)}
W = {(3,9),(1,3)}
events = []
counts = Counter()


def walk(on,off,done):
    # on and off are forced present and absent centers, respectively.
    # done contains centers already examined, all nonexceptional.
    assert not on & off and done <= on
    if len(on)<=8 and all(ball(t)<=on|off for t in on):
        counts['closed'] += 1   # impossible in a connected set with >8 centers
        return
    for u in sorted(done):
        assert ball(u) <= on|off
        z = on & ball(u)
        if len(z)!=1:
            continue
        p = next(iter(z))
        for d in product((-3,-1,1,3),repeat=2):
            f = add(twice(u),d)
            if key(f) not in W:
                continue

            def inside(v):
                return max(map(abs,sub(twice(v),f)))<=3

            if not inside(p) and any(inside(v) for v in on-{u}):
                # u is alone in the window and a different component exists.
                events.append(('window',f,on,off,done))
                counts['window'] += 1
                return
    candidates = []
    for t in on-done:
        if key(t) not in S:
            continue
        need = {sub(p,t) for p in ball(t)&on}
        ban = {sub(p,t) for p in ball(t)&off}
        opts = [m for m in good if need<=m and not m&ban]
        candidates.append((len(opts),max(map(abs,t)),t,opts))
    assert candidates, (on,off,done)
    _,_,t,opts = min(candidates)
    # Always include stopping at t. It could be an exceptional tip
    # even if its geometric mask coincides with that of a regular main.
    events.append(('center',twice(t),on,off,done))
    counts['center'] += 1
    for m in sorted(opts,key=sorted):
        x = {add(t,v) for v in m}
        walk(on|x,off|(ball(t)-x),done|{t})


def rot(p,j):
    x,y = p
    for _ in range(j):
        x,y = -y,x
    return x,y


def records(kind):
    # Coordinates are doubled and translated so the witness is the origin.
    rows = []
    for k,c,on,off,done in events:
        if k!=kind:
            continue
        for j in range(4):
            def go(x):
                return rot(sub(twice(x),c),j)
            rows.append((go((0,0)),set(map(go,on)),set(map(go,off)),set(map(go,done))))
    return rows


inner = set(product((-1,1),repeat=2))
outer = set(product((-3,-1,1,3),repeat=2)) - inner


def upper(kind):
    rows = records('window' if kind=='window' else 'center')
    if kind in ('strong','weak'):
        # The only neighbor of the initiating isolated tip is a main.
        rows = [e for e in rows if key(e[0])!=(2,2)]
    if kind=='weak':
        # A previously examined neighbor of a tip must be a main.
        # A weak tip has just one main neighbor, along a diagonal.
        for p in twice_dirs:
            if key(p)!=(2,2):
                continue
            possible = {r for r,u,v,d in rows if p in u and d&twice_dirs <= {p}}
            assert len(possible)<=1
        return 1

    def visit(ids,on,n):
        if kind=='strong':
            # A tip needs a private inner cell, and any other center's
            # inner cells are unavailable as targets.
            taken = {add(x,y) for x in on-{(0,0)} for y in inner}
            if inner<=taken:
                return 0
            score = 9*n+len(outer-taken)
        else:
            score = n
        for j,i in enumerate(ids):
            r,u,v,_ = rows[i]
            new = [k for k in ids[j+1:] if rows[k][0]!=r
                   and not u&rows[k][2] and not v&rows[k][1]]
            score = max(score,visit(new,on|u,n+1))
        return score
    return visit(list(range(len(rows))),set(),0)


twice_dirs = set(map(twice,dirs))
walk({(0,0),(1,-1)},ball((0,0))-{(1,-1)},{(0,0)})
print(counts)
for kind,limit in [('main',4),('window',2),('weak',1),('strong',36)]:
    value = upper(kind)
    print(kind,value)
    assert value<=limit
