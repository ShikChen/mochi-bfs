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


def search(name,height,rad):
    f={}
    raw={}
    for row in Path(name).read_text().splitlines():
        (w,b,c,d,n,h),_=leaf(row)
        f[w,b,c,d,h]=n
        raw[w,b,c,d,h]=row
    history=[]
    rho=Fraction(20270,100000)
    for j in range(height):
        g,choice=step(f)
        history.append(choice)
        r,roots=pack(g)
        rho=max(rho,r)
        cost={v:(v[0]+1)*((v[1]+v[2]+2)//2)*rho.numerator-n*rho.denominator for v,n in g.items()}
        limit=min(cost.values())+rad*rho.numerator
        f={v:n for v,n in g.items() if cost[v]<=limit}
    ids={}
    out=[]
    def emit(k,v):
        if (k,v) not in ids:
            if k==0:
                row=raw[v]
            else:
                l,r,dl,dr=history[k-1][v]
                row=f"{emit(k-1,l)} {emit(k-1,r)} {dl} {dr} +"
            ids[k,v]=len(out)
            out.append(row)
        return ids[k,v]
    selected=[emit(height,v) for v in roots]
    w,b=roots[0][:2]
    filename='new%d.txt'%height
    Path(filename).write_text(f"{w} {b} {len(out)}\n"+' '.join(map(str,selected))+'\n'+'\n'.join(out)+'\n')
    assert witness(filename,height,5)[0]==r
    print('new search',height,r,flush=True)


if __name__=='__main__':
    search("leaves5.txt",5,12)
    search("leaves96.txt",96,16)
