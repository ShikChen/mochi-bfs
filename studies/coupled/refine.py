"""Combine the checked tables, recheck settled positions and price old sites."""
from retention import *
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
    weights=[4,5,8]
    features={}
    largest=0
    for n,e in X:
        v,z=curve(n,e,weights)
        largest=max(largest,z)
        J=len(set(u for a,b,r in incidents(n,e)for u in a))
        W,B,C=seeds[n][0][:3]
        features[n,e]=(caps[n,sha256(e).hexdigest()],e[W*(B+C)//4:].count(8),J,*[v[t]for t in weights],unmatched(n,e))
    print('Tables / longest path',len(X),largest)
    assert largest==39
    assert len(R)==len(roots)==len(cuts)==8
    def show(a,b):return Decimal(a)/b
    mass=0
    for k,(c,K,F),cut in zip(roots,R,cuts):
        assert sum(c.values())==2**96
        K-=cut
        T,E2,J,*scores,missing=[sum(cnt*features[n,e][z]for (n,d,e),cnt in c.items())for z in range(7)]
        assert E2%2==0
        E=E2//2
        U=8*K+T
        L=U-8*F
        mass+=U
        B=E-missing
        print("Pairs B, B/F, fraction broken",B,show(B,F),show(4*B-L,4*B))
        assert B*10**8>7836045*F and (4*B-L)*10**5>72378*4*B
        print('Root F K U E J',k,F,K,U,E,J)
        print('N/F',show(U,8*F),'K/F',show(K,F))
        print('E/F',show(E,F),'A/F',show(4*E-L,4*F),'A/E',show(4*E-L,4*E),'J/F',show(J,F))
        assert 0<K and K*10**8 < 30635674*F
        assert U*10**9<1010822339*8*F
        assert (4*E-L)*10**6>753002*4*E and (4*E-L)*10**7>659865*4*F
        assert 28740246*F<J*10**8<28740247*F
        for t,P,intercept in zip(weights,scores,[956061911,952444046,948490670]):
            print('Weight, P, intercept, required M/F, required M/J',t,P,show(U-P,8*F),show(P-L,t*F),show(P-L,t*J))
            assert (U-P)*10**9<intercept*8*F
            if t==4:
                assert (P-L)*10**8>8787617*4*F
                assert (P-L)*10**6>305759*4*J
    w,b,_=map(int,Path('pivot96.txt').read_text().splitlines()[0].split())
    scale=64*w*b
    prev=8*sum(tpl[k].F for k in roots)
    print('Density',Fraction(mass,scale),show(100*mass,scale))
    print('Difference (pp)',show(100*(mass-prev),scale))
    assert mass*10**9 < 204983878*scale
    assert (mass-prev)*10**9<2194654*scale
if __name__=='__main__':
    validate()
    total()
    print('Coupled seam and retention bounds verified.')
