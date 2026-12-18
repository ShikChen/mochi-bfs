"""First synchronization failure of a periodic marked mod-8 clock."""
from collections import deque
from fractions import Fraction
from math import inf

def check(tile,shift,omit=()):
    w,h=len(tile[0]),len(tile)
    assert w%2==0 and (h+shift)%2==0 and all(len(r)==w for r in tile)
    a=[-1 if c=='.' else int(c) for c in ''.join(tile)]
    def get(x,y):
        q,r=divmod(y,h)
        return (x-shift*q)%w+r*w
    graph=[[] for t in a]
    for i,t in enumerate(a):
        if t<0:
            continue
        y,x=divmod(i,w)
        assert t<8 and (x+y+t)%2==0
        for dx,dy in ((0,1),(1,0),(-1,0),(0,-1)):
            j=get(x+dx,y+dy)
            if a[j]>=0:
                delta=(a[j]-t)%8
                assert delta in (1,7)
                graph[i].append((j,1 if delta==1 else -1))
        assert any(s==1 for j,s in graph[i])
    assert all(a[i]==0 for i in omit)
    marks=[i for i,t in enumerate(a) if t==0 and i not in omit]
    d,tau=[inf]*len(a),[0]*len(a)
    for i in marks:
        d[i]=0
    q=deque(marks)
    while q:
        i=q.popleft()
        for j,s in graph[i]:
            if d[j]==inf:
                d[j]=d[i]+1
                tau[j]=tau[i]+s
                q.append(j)
    bad=min((d[i]+1+d[j] for i,row in enumerate(graph) for j,s in row
             if tau[i]+s!=tau[j]),default=inf)
    # Cross-check by enumerating reachable (vertex,signed sum) pairs by length.
    reach={(i,0) for i in marks}
    M=set(marks)
    for length in range(1,min(24,bad)+1):
        reach={(j,t+s) for i,t in reach for j,s in graph[i]}
        assert any(t and j in M for j,t in reach) == (length==bad)
    return Fraction(len(marks),w*h),bad

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Keep assertions enabled.')
    for tile,shift,omit in [
        (['01210.67.3210.654.0.0.4.0.0123210.01210.0.010..10.0.'],7,[0]),
        (['0123210.010.', '..34.0.0.0.0','23456.010.01','12.67..210.0'],4,[0]),
        (['012.210.010.', '..343210.0.0','2345.10.0.01','12.67..010.0'],4,[0]),
        (['012.010.01210.67','..34.210.010.456','0..543210.0.0.4.','10.6...0.0.01232'],4,[0])]:
        print(len(tile[0]),len(tile),*check(tile,shift,omit))
