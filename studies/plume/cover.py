from collection import *
from itertools import combinations
def data(region,extra=None):
    targets=sorted(region)
    sources=prior|(extra if extra is not None else set.union(*(inc(x,j,3) for x,j in product(range(2),repeat=2))))
    pts=sorted({(i,j)for i in range(2,30,2)for j in range(-18,20,2)if i>2 or j>2}-trunk)
    n={v:1<<i for i,v in enumerate(pts)}
    face={v:{t for t in near(*v) if (t[0]>1 or t[1]>2)and not near(*t)&trunk}for v in pts}
    def move(v):return (set().union(*(near(*t)for t in face[v])) & n.keys())-{v}
    ways={v:sum(n[z] for z in move(v)) for v in pts}
    roots=sum(n[z]for z in sources)
    at={t:sum(n.get(v,0)for v in near(*t))for t in targets}
    gap={}
    for t in targets:
        gap[t]=0
        for v in near(*t):gap[t]|=ways.get(v,0)
    def check(lost):
        need=[t for t in targets if t not in lost]
        m=0
        for t in need:m|=at[t]
        keep=rest=roots&~m
        for _ in range(7):
            v=0
            while rest:
                i=rest&-rest;rest-=i
                v|=ways[pts[i.bit_length()-1]]
            rest=v&~m&~keep
            if not rest:break
            keep|=rest
        return all(keep&gap[t]for t in need)
    return check

if __name__=='__main__':
    assert (len(U),len(cm))==(143,119)
    D=excluded(set.union(*(inc(s,j,3)for s,j in product(range(2),repeat=2))))
    assert len(D)==12 and D<=cm and len(set.union(D,*patches))==78
    for a,b in product(range(12),repeat=2):
        assert len(excluded(added(a,b)))==sum(cost[h]for h in pairs[a]+pairs[b])
    for r,size,k in zip(patches,[14,14,30,8],[3,3,4,2]):
        assert len(r)==size
        valid=data(r)
        for i in range(k):
            for om in combinations(r,i):assert not valid(om)
        print('patch',len(r),'must lose at least',k)
