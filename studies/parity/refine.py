"""Combine the checked tables, recheck settled positions and add the outer boundary allowance."""
from deeper import *
from edge22 import lowerK,profile,merge
from decimal import Decimal,getcontext

def geometry():
    live={}
    prev={}
    for h in range(7,14):
        now={}
        for k,v in enumerate(levels):
            if v!=h:continue
            if h==7:
                now[k]=profile(k)
            else:
                assert max(tpl[k][:3])<40000
                live[k]=set()
                l,r=(a for a,b,c in ch[k])
                now[k]=merge(k,prev[l],prev[r],live[k])
        prev=now
    hits=Counter()
    def audit(k,p):
        i,j=p
        while levels[k]>7:
            h=levels[k]
            if i*100000+j in live[k]:
                hits[h]+=1
                return True
            for child,u,s in ch[k]:
                w,b,c=tpl[child][:3]
                if 0<s*j<w and -b<i-u<c:
                    k,i,j=child,s*j,i-u
                    break
            else:return False
        return False
    R=batch2(audit)
    print('Charged positions checked at height 13, by settlement height',sorted(hits.items()))
    return R

def total():
    getcontext().prec=46
    cuts=lowerK(22)
    R=geometry()
    caps={(int(n),h):int(v) for n,h,v in (line.split() for line in Path('bounds.txt').read_text().splitlines())}
    X={(n,e)for c,K,F in R for n,d,e in c}
    assert len(X)==len(caps)==299
    w,b,_=map(int,Path('pivot96.txt').read_text().splitlines()[0].split())
    margin=34*(max(w,b)+2)+495
    print('Boundary allowance per root',margin)
    assert len(R)==len(roots)==len(cuts)==8
    mass=0
    def show(a,b):return Decimal(a)/b
    for k,(c,K,F),cut in zip(roots,R,cuts):
        assert sum(c.values())==2**96
        K-=cut
        assert 0<K and K*10**8<30635674*F
        U=8*K+sum(cnt*caps[n,sha256(e).hexdigest()]for(n,d,e),cnt in c.items())
        mass+=U
        print('Root F K U',k,F,K,U)
        print('N/F',show(U,8*F),'unrestricted frame',show(U+8*margin,8*F))
        print('Loss',show(8*F-U-8*margin,8*F),'prefix error minimum',show(8*F-U-8*margin,8*144*F))
        assert (U+8*margin)*1000<997*8*F
        print("Strict upper in billionths",(U+8*margin)*10**9//(8*F)+1)
    scale=64*w*b
    prev=8*sum(tpl[k].F for k in roots)
    print('Density',Fraction(mass,scale),show(100*mass,scale))
    print('Difference (pp)',show(100*(prev-mass),scale))
    print('Boundary/area tends to zero by alternating sides.')
if __name__=='__main__':
    validate()
    total()
    print('Strict late bound verified.')
