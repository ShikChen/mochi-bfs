"""Exhibit all the old arrangements for all 144 choices of branches."""
from cover import *
from shapes import groups
def key(lost):
    opts=[list(map(lambda a:set(map(tuple,a)),groups[i]))for i in (1,2,3,0)]
    code=tuple(g.index(set.union(*g)-lost) for g,region in zip(opts,patches[:4]))
    assert len(lost)==12
    return code
def family():
    picks={}
    for l,r in product(P[0],P[1]):
        p,t=half(0,l);q,u=half(1,r)
        base=p|q|{(1,-1)}|{(i,0)for i in range(2,16,2)}
        idx=key(U-(t|u))
        assert idx not in picks
        picks[idx]=(base,t|u)
    assert len(picks)==96
    return picks
def added(a,b):
    return set().union(*(inc(j//2,j%2,h)for j,h in enumerate(pairs[a]+pairs[b])))
def excluded(add):
    return set().union(*(near(*v)&U for v in add))
def instance(p,t,a,b):
    add=added(a,b)
    gone=excluded(add)
    assert gone<=cm and len(gone)==sum(cost[j]for j in pairs[a]+pairs[b])
    k=getk(bfs(p));k.update(dict.fromkeys(add,9))
    board=make(k)
    d=bfs(board)
    def layer(r):return {v for v in d if d[v]==r}
    assert max(d.values())==37 and layer(37)==t-gone
    assert layer(18)=={(16,-4),(14,4)} and all(d[v]<18 for v in trunk-layer(18))
    assert layer(20)==prior|add and layer(22)==tips
    return board,t-gone
def verify_boards():
    seen=set();picks=family()
    assert len(pairs)==12
    for a,b in product(range(12),repeat=2):
        gone=frozenset(excluded(added(a,b)))
        assert gone not in seen
        seen.add(gone)
        R={instance(p,t,a,b)[1]for p,t in picks.values()}
        assert len(R)==96 and all(cm-r==gone for r in R)
    print('13824 distinct end sets checked by BFS')
if __name__=='__main__':verify_boards()
