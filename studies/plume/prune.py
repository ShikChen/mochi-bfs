from collection import *

def cost(z):
    return sum(max(0,len(r&z)-i) for r,i in zip(patches,(3,3,4,2)))+len(z-set.union(*patches[:4]))
def grid(s,a,budget):
    add=added(a,0) if s==0 else added(0,a)
    roots=prior|add
    other=inc(1-s,0,3)|inc(1-s,1,3)
    targets=U-excluded(add|other)
    fixed={(16,0)}|trunk
    for lo,h in enumerate(pairs[a]):
        if h:fixed|=inc(s,lo,3)-roots
    G={p:near(*p) for p in set().union(*map(set,coords())) if p[0]%2 and (p[0]>1 or p[1]>2) and not near(*p)&trunk}
    avail={(i,j)for i in range(2,30,2)for j in range(-18,20,2)if i>2 or j>2}-fixed
    hits={v:near(*v)&targets for v in avail}
    paths={v:{frozenset()} for v in roots|other}
    K={v:512 if v in roots else 1 for v in avail}
    for k in range(8,0,-1):
        ways={}
        for n in G.values():
            if k<8 and n&roots:continue
            for v in (n&avail)-roots:
                for u in (n&paths.keys())-{v}:
                    for p in paths[u]:
                        q=p|hits[v]if k>1 else p
                        if cost(q)>budget:continue
                        w=ways.setdefault(v,set())
                        if any(m<=q for m in w):continue
                        ways[v]={m for m in w if not q<m}|{q}
        for v in ways:K[v]|=1<<k
        paths=ways
    return K
