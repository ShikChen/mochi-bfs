"""Finite sum using equality classes of bits, for either boundary condition.
This check need not loop over the 2**h possible ordinary words. On large
bases the number of possible sets of arrows remains exponential in the area.
"""
from itertools import product
from cube import thue

def count(d,h,one=False):
    N=d*d
    pos=range(N)
    edges=[(x,y) for x in pos for y in range(x)
           if abs(x//d-y//d)+abs(x%d-y%d)==1]
    eligible=[x for x in pos if one or not (x//d+x%d)%2]
    must={x for x in pos if (x!=d//2 if one else 0<x//d<d-1 and 0<x%d<d-1)}
    bits=thue(h)
    W=F=0
    for flags in product(range(2),repeat=N):
        used=[x for x in pos if flags[x]]
        allowed=[x for x in eligible if flags[x]]
        needed=must.intersection(used)
        e=[(x,y) for x,y in edges if flags[x] and flags[y]]
        for mask in product((1,2,3),repeat=len(e)):
            pairs=[[(x,y)] if m==1 else [(y,x)] if m==2 else [(x,y),(y,x)]
                   for (x,y),m in zip(e,mask)]
            arcs=sum(pairs,[])
            if needed.difference(x for x,y in arcs):continue
            # Mobius coefficient of this set of arrows.
            c=0
            for small in product(*[[1,2,3] if m==3 else [m] for m in mask]):
                has=set()
                for (x,y),m in zip(e,small):
                    if m&1:has.add(x)
                    if m&2:has.add(y)
                if needed<=has:
                    c+=(-1)**(mask.count(3)-small.count(3))
            if not c:continue
            parent=list(range(N*h))
            def leader(i):
                while i!=parent[i]:
                    parent[i]=parent[parent[i]]
                    i=parent[i]
                return i
            classes=len(used)*h
            for x,y in arcs:
                for i in range(h-1):
                    a,b=leader(x*h+i+1),leader(y*h+i)
                    if a!=b:
                        classes-=1
                        parent[a]=b
            for stars in product(range(2),repeat=len(allowed)):
                fixed={}
                ok=True
                for x,on in zip(allowed,stars):
                    if not on:continue
                    for i,bit in enumerate(bits):
                        key=leader(x*h+i)
                        if fixed.setdefault(key,bit)!=bit:
                            ok=False
                            break
                    if not ok:break
                if ok:
                    k=sum(stars)
                    value=c<<(classes-len(fixed)+k*h)
                    W+=value
                    F+=k*value
    return W,F

def brute(d,h,one):
    n=d*d
    s=thue(h)
    words=[None]+list(product((0,1),repeat=h))
    def arrow(a,b):
        return a and b and a[1:]==b[:-1]
    W=F=0
    for z in product(words,repeat=n):
        valid=True
        k=0
        for i,u in enumerate(z):
            if not u:continue
            r,c=divmod(i,d)
            k+=u==s and (one or not (r+c)%2)
            out=False
            for v in [z[p] for p in range(n) if abs(p//d-r)+abs(p%d-c)==1]:
                if v:
                    out|=arrow(u,v)
                    if not arrow(u,v) and not arrow(v,u): valid=False
            if not out and (i!=d//2 if one else 0<r<d-1 and 0<c<d-1):valid=False
            if not valid:break
        if valid:
            W+=(1+(1<<h))**k
            if k:F+=k*(1<<h)*(1+(1<<h))**(k-1)
    return W,F

if __name__=='__main__':
    if not __debug__:raise SystemExit('Keep assertions enabled')
    for d,h in [(1,1),(2,1),(2,2),(2,4)]:
        for one in (False,True):
            a=count(d,h,one)
            assert a==brute(d,h,one)
            if not one and d==h:assert a[0]==(5 if d==1 else 1053)
            print(d,h,'one' if one else 'free',*a)
    assert count(1,128,True)==(1+2**129,2**128)
    W,F=count(2,256,True)
    assert W<F<2*W
    print('2x2 height 256, one edge outlet',W,F)
