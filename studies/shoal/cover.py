"""Independent necessary conditions for retaining a set of targets."""
from account import *
from itertools import combinations
small=[{t for t in U if t[0]<=7-2*s and t[1]*(2*s-1)>0 and abs(t[1])<=13}for s in range(2)]
tip={t for t in U if t[0]>=7 and t[1]>=13}
patches=small+[tip,bottom,tip&division(1)[0]]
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
def verify():
    assert len(U)==143 and len(purple)==6
    assert set.union(*patches[:4],purple)<=U and len(set.union(*patches[:4],purple))==72
    for s in range(2):
        a,h,c,e=division(s)
        assert small[s]<=a-h and a|c|e=={p for p in U-bottom-purple if (2*s-1)*p[1]>0}
        if s:assert tip<=a|c|e
    choices=[]
    for r,size,k in zip(patches,[14,14,30,8,10],[3,3,4,2,1]):
        assert len(r)==size
        valid=data(r)
        n=0
        for i in range(k):
            for om in combinations(r,i):
                assert not valid(om),(i,om)
                n+=1
        opts=[set(om)for om in combinations(sorted(r),k) if valid(om)]
        print(len(r),'lose at least',k,'excluded',n,'at equality',len(opts))
        choices.append(opts)
    return choices[:4]
if __name__=='__main__':verify()
