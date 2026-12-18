from ten import *

def grid(n,marks,inc,den,bonus,mirror,force):
    count=False
    points=sorted(set(marks)|set(inc))
    assert len(points)<=64
    bits={p:1<<q for q,p in enumerate(points)}
    assert marks.keys().isdisjoint(inc)
    w,b,c=seeds[n][0][:3]
    t=timing[n]
    active=rings(n)
    assert min(min(i,w-i,b+j,c-j) for i,j in active[9])>=6
    def domain(i,j):
        if i and t.get((i,j),-1)>=10:return 64
        if i==0 and (2-b<j<=-2 or (n in (1,3,9) and j==0)):return 1<<6
        return 1+sum(1<<((s+1)//2) for s in range(1,10,2) if (i,j) in active[s])
    def pay(i,j):
        return int(0<i<w and -b<j<c and not (i==1 and 1-b<j<0))
    # At t=1, only sites touching a credited goal are needed.
    active[1]={p for p in active[1] if any(pay(*u) or u in marks for u in neighbours(p))}
    x=sorted(set(range(2,w,2))|{i for i,j in active[1]|active[3]})
    y=sorted(set(range(2-b,c,2))|{j for i,j in active[1]|active[3]})
    assert len(x)*2==x[-1]-x[0]+2 and len(y)*2==y[-1]-y[0]+2
    H,W=len(x),len(y)
    if n in (4,6,10,11,13,14,15,16):y.reverse()
    if mirror:x.reverse()
    def axis(a,i,d):return a[0]+(1 if a[1]>a[0] else -1)*(2*i-d)
    def at(i,j,d=0):return axis(x,i,d),axis(y,j,d)
    z=[domain(*at(i,j)) for j in range(W) for i in range(H)]
    found=set()
    for j in range(W+1):
        for i in range(H+1):
            p=at(i,j,1)
            base=pay(*p)

            zero=inc.get(p,0)
            one=marks.get(p,0)+base*(den+(bonus if p in old(n) else 0))
            assert (not zero or base) and not (base and p in marks)
            if p in bits:found.add(p)
            if count:
                tag0,tag1=0,int(one>0)
            else:
                tag0,tag1=(bits.get(p,0),0) if base else (0,bits.get(p,0))
            z.extend([zero,one,tag0,tag1])
    assert found==set(points)
    assert all(i in x and j in y for a in (1,3,5,7,9) for i,j in active[a])
    if bonus:assert sum(z[q]==den+bonus for q in range(H*W+1,len(z),4))==len(old(n))
    if count:assert len(old(n))<128
    if force:
        assert n==15
        for i in range(H):
            for j in range(W):
                if at(i,j) in set(neighbours((19,-11))):
                    assert z[j*H+i]&1
                    z[j*H+i]=1
    cut=(H-1)//2
    return [H,W,(den+bonus)*len(old(n))-1,cut if not mirror else H-1-cut,int(count)]+z,points

