"""Build both physical witnesses from seed masks, without consulting their joins."""
from collections import defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
from lower import fork, leaf, witness


def can_use(gap,dl,dr,l,r):
    try:
        fork(12+gap,12,dl,dr,l,r)
        return True
    except AssertionError:
        return False


rules = {(l,r):[(gap,dl,dr) for gap,dl,dr in product([0,2],[0,-2,-4],[0,-2,-4])
                if can_use(gap,dl,dr,l,r)] for l,r in product(range(4),repeat=2)}


def step(f):
    idx=defaultdict(list)
    for v,n in f.items():
        x,b,c,d,r=v
        idx[b,c,d].append((v,n))
    g,choice = {},{}
    for v,n in f.items():
        x,b,c,d,l=v
        s=b+2
        w=s+c
        for gap in (0,2):
            t=s-gap
            if t<12:continue
            for diff in range(-4,5,2):
                for u,k in idx.get((t,w-t,d+gap+diff),()):
                    r=u[4]
                    m=((r&4)>>2)|((l&4)>>1)|((l&24)>>1)|(r&16)
                    for a,dl,dr in rules[l&3,r&3]:
                        if a!=gap or dl-dr!=diff:
                            continue
                        z=w,x,u[0],d+s+dl,m
                        if n+k>g.get(z,0):
                            g[z]=n+k
                            choice[z]=(v,u,dl,dr)
    by_shape=defaultdict(list)
    for v,n in g.items():
        by_shape[v[:4]].append((v[4],n))
    keep={v:n for v,n in g.items() if not any(m|v[4]==m and m!=v[4] and k>=n
               for m,k in by_shape[v[:4]])}
    return keep,choice


def pack(g):
    opt={}
    for v,n in g.items():
        if n>opt.get(v[:4],(0,))[0]:
            opt[v[:4]]=n,v
    best,roots=Fraction(0),None
    for w,b,c,d in opt:
        if b!=c:
            continue
        keys=[(w-2*(m&1),b-(m&2),b-2*(m>>2),d) for m in range(8)]
        if all(z in opt for z in keys):
            r=Fraction(sum(opt[z][0] for z in keys),8*w*b)
            if r>best:
                best,roots=r,[opt[z][1] for z in keys]
    return best,roots


