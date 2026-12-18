from collection import *
from functools import lru_cache
from collections import defaultdict
def positions(s):
    G={p for p in set().union(*map(set,coords())) if p[0]%2 and (p[0]>1 or p[1]>2) and not near(*p)&trunk and p[1]*(2*s-1)>0}
    return sorted(G,key=lambda v:(v[0],(1 if v[0]<=15-2*s else -1)*abs(v[1])))
F=[positions(s)for s in range(2)]
flat=F[0]+F[1]
bit={t:1<<i for i,t in enumerate(flat)}
def mask(w):return sum(bit[v]for v in w)
def cells(m):
    ret=set()
    while m:
        u=m&-m;m^=u;ret.add(flat[u.bit_length()-1])
    return ret
old=mask(U)
@lru_cache(None)
def collect(s,a,budget=1):
    rows=iter(Path(f'f{budget}/{s}-{a}').read_text().splitlines())
    base=mask((U-excluded(added(0,a)if s else added(a,0)))&set(F[s]))
    dd=[frozenset(),frozenset({base})]
    for row in rows:
        p,x,y=map(int,row.split())
        if not p:break
        dd.append(dd[x]|frozenset(z^bit[F[s][p-1]]for z in dd[y]))
    groups=defaultdict(list)
    for line in rows:
        z,id=map(int,line.split())
        g=sum(z>>i&15 for i in (0,4,8,12))
        code=[z>>i&63 for i in range(16,52,6)]
        label=tuple(i>>2 for i in code)
        flags=sum((i&3 if i else 3)<<(2*h)for h,i in enumerate(code))
        for r in dd[id]:assert (r&old).bit_count()==base.bit_count()-g
        groups[label].append((g,flags,dd[id]))
    return groups
def paired(i,j,e=1):
    x,y=collect(0,i,e),collect(1,j,e)
    for label in x.keys()&y.keys():
        for p,l,a in x[label]:
            for q,r,b in y[label]:
                if p+q<=12+e and l|r==4095:
                    assert p+q>=12
                    yield label,p+q-12,a,b
