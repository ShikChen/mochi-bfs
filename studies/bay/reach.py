from common import *
from itertools import combinations
def data(s):
    r=16-2*s
    targets=sorted({t for a in cols[s] for t in a if t[0]<r and (t[0]!=r-1 or abs(t[1])<7)})
    sources=prior|set.union(*(inc(x,j,3) for x,j in product(range(2),repeat=2)))
    pts=sorted({(i,j)for i in range(2,30,2)for j in range(-18,20,2)if i>2 or j>2}-trunk)
    n={v:1<<i for i,v in enumerate(pts)}
    face={v:{t for t in near(*v) if (t[0]>1 or t[1]>2)and not near(*t)&trunk}for v in pts}
    at={t:sum(n.get(v,0)for v in near(*t))for t in targets}
    def move(v):return (set().union(*(near(*t)for t in face[v])) & n.keys())-{v}
    ways={v:sum(n[z] for z in move(v)) for v in pts}
    par={v:sum(n.get(z,0)for z in near(*v))for v in targets}
    sources=sum(n[z]for z in sources)
    gap={z:0 for z in par.values()}
    for z in gap:
        for t in pts:
            if n[t]&z:gap[z]|=ways[t]
    def check(lost):
        m=0
        for t in targets:
            if t not in lost:m|=at[t]
        keep=sources
        for _ in range(7):
            rest=keep;v=0
            while rest:
                i=rest&-rest;rest-=i
                v|=ways[pts[i.bit_length()-1]]
            z=keep|(v&~m)
            if z==keep:break
            keep=z
        return all(t in lost or keep&gap[par[t]]for t in targets)
    return targets,check
def verify():
    U=frozenset.union(*(frozenset.union(*a) for a in cols))
    assert len(U)==143
    used=set()
    for side in range(2):
        targets,check=data(side)
        r=16-side*2
        assert len(targets)==[29,30][side]
        assert set(targets)<=U and not used.intersection(targets)
        assert all(i<r and (i!=r-1 or abs(j)<7)for i,j in targets)
        used.update(targets)
        count=0
        for d in range(3):
            for vs in combinations(targets,d):
                assert not check(vs)
                count+=1
        print(len(targets),'old upper sites,',count,'patterns with at most 2 omissions eliminated')
if __name__=='__main__':verify()
