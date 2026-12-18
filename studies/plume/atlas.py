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
def readside(s,a):
    order=sorted(F[s],key=lambda v:keyof(s,v))
    assert len(order)==len(F[s])
    rows=iter(Path(f'f2/{s}-{a}').read_text().splitlines())
    dd=[None,None]
    for line in rows:
        p,x,y=map(int,line.split())
        if not p:break
        dd.append((bit[order[p-1]],x,y))
    d=defaultdict(list)
    for line in rows:
        z,id=map(int,line.split())
        g=sum(z>>i&15 for i in (0,4,8,12))
        code=[z>>i&63 for i in range(16,52,6)]
        label=tuple(i>>2 for i in code)
        flags=sum((i&3 if i else 3)<<(2*h)for h,i in enumerate(code))
        d[label].append((g-[5,7][s],flags,id,z))
    return d,dd
def keyof(s,v):
    i,j=v
    x=(i+1)//2;y=(abs(j)+1)//2
    if x<=8-s:return 0,x,y
    if x<=9 and y>=4:return 1,x,-y
    return 2,-y,x
def match(i,j):
    x,y=readside(0,i)[0],readside(1,j)[0]
    for label in x.keys()&y.keys():
        for p,l,a,v in x[label]:
            for q,r,b,w in y[label]:
                if p+q<=2 and l|r==4095:
                    assert p+q>=0
                    yield label,(p,a,v),(q,b,w)
def view(s,a):
    rows,dd=readside(s,a)
    base=mask((U-excluded(added(0,a)if s else added(a,0)))&set(F[s]))
    def walk(v,t):
        if v==1:yield t
        elif v:
            p,x,y=dd[v]
            yield from walk(x,t)
            yield from walk(y,t^p)
    return lambda id:walk(id,base)
line={(i,0)for i in range(2,16,2)}

def deficit(s,a,z):
    return [63,68][s]-sum(cost[h]for h in pairs[a])-(z&old).bit_count()
def singles(s,a):
    d,_=readside(s,a)
    decode=view(s,a)
    sets=[set(),set(),set()]
    for p,l,v,z in d[(0,)*6]:
        assert p>=0
        if p>2:continue
        for m in decode(v):
            assert deficit(s,a,m)==p
            sets[p].add(m)
    return sets
def maxima(R):
    maxima=[]
    for level in R:
        here=defaultdict(list)
        for x in sorted(level,key=lambda n:-n.bit_count()):
            u=x&old
            if any(x&~m==0 for m in here[u]):continue
            if any(x&~m==0 for m in maxima):continue
            here[u].append(x)
        maxima.extend(v for r in here.values()for v in r)
    return sorted(maxima)
def cand(s,a):return maxima(singles(s,a))

def seam(i,j):
    ret=set()
    L=view(0,i);R=view(1,j)
    for label,(p,x,v),(q,y,w) in match(i,j):
        if not any(label):
            assert p>=0 and q>=0
            continue
        assert (p,q) in ((-2,4),(-1,3))
        assert label in [(0,0,1,0,1,0),(0,0,1,0,0,1),(0,0,0,1,0,1)]
        assert p+q==2,(label,i,j,p,q)
        for l,r in product(L(x),R(y)):
            assert deficit(0,i,l)==p and deficit(1,j,r)==q
            ret.add(l|r)
    return ret
