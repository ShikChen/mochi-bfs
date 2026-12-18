"""A family of legal free-boundary charts on which the same charge recurs.
Coordinates are (x,y). Only a module and a vertical lane need storage.
"""
from collections import deque
from fractions import Fraction as F
import sys
from amplify import square


def adj(x,y):
    return ((x-1,y),(x+1,y),(x,y-1),(x,y+1))


def module(t):
    s=1<<t
    tile,d=square(['#'],t-3)
    assert len(tile)==3*s//4 and d==3*s//2-6
    dist={(0,0):0}
    todo=deque(dist)
    while todo:
        x,y=todo.popleft()
        for a,b in adj(x,y):
            if 0<=a<len(tile) and 0<=b<len(tile) and tile[b][a]=='#' and (a,b) not in dist:
                dist[a,b]=dist[x,y]+1
                todo.append((a,b))
    labels={(8*s+x,4*s+y):d-v for (x,y),v in dist.items() if v<=d}
    assert sum(v==0 for v in labels.values())>=s*s//64
    path=[(4*s,4*s)]
    for _ in range(s):
        for dx,dy,c in [(0,1,s),(1,0,2),(0,-1,s),(1,0,2)]:
            for _ in range(c):
                x,y=path[-1]
                path.append((x+dx,y+dy))
    assert path[-1]==(8*s,4*s) and len(path)==2*s*s+4*s+1
    for i,p in enumerate(reversed(path)):
        if i:
            assert p not in labels
            labels[p]=d+i
    assert labels[path[0]]==d+2*s*s+4*s
    return labels


def chart(t):
    """Two whole strips, or the full width for small tests."""
    s=1<<t
    n=16*s*s
    mod=module(t)
    strips=s if t<=4 else 2
    g={}
    for h in range(strips):
        u=16*s*h
        for i in range(s):
            v=16*s*i
            for (x,y),z in mod.items():
                assert (u+x,v+y) not in g
                g[u+x,v+y]=z
            x0=u+2*s-2*i
            y0=v+4*s
            for x in range(u+4*s-1,x0-1,-1):
                assert (x,y0) not in g
                g[x,y0]=g[x+1,y0]+1
            for y in range(y0-1,-1,-1):
                assert (x0,y) not in g
                g[x0,y]=g[x0,y+1]+1
    for (x,y),z in g.items():
        assert 0<=x<16*s*strips and 0<=y<n and 0<=z<n*n and (x+y-z)%2==0
        near=[g[x1,y1] for x1,y1 in adj(x,y) if (x1,y1) in g]
        assert all(abs(v-z)==1 for v in near)
        assert z+1 in near or y==0
    print('s',s,'n',n,'strips',strips,'cells checked',len(g),
          'targets',sum(z==0 for z in g.values()),'top exits',sum(y==0 for x,y in g))


def count_blocks(t):
    s=1<<t
    n=16*s*s
    p=16*s
    for j in range(t+7,2*t+1):
        k=1<<j
        # Within the middle half of a full block, minimize the number of
        # whole modules in one dimension over every offset modulo the pitch.
        cnt=min((u+3*k//4)//p - ((u+k//4+p-1)//p) for u in range(p))
        assert 64*s*cnt>=k
        blocks=(n//k-1)**2
        assert blocks*k*k*4>=n*n
        cost=blocks*cnt**2*(s*s//64)
        assert F(cost,n*n)>=F(1,2**20)
        print('s',s,'k',k,'full modules per block >=',cnt**2,
              'cost / area >=',F(cost,n*n))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    for j in [3,4,5]:
        chart(j)
    for j in [7,8,10,12]:
        count_blocks(j)
