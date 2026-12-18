"""Use the table inequalities checked by verify.py to obtain the final ratios."""
from verify import *
from decimal import Decimal,getcontext
from edge22 import lowerK as extra

def refine():
    getcontext().prec=45
    cuts=extra(22)
    R=batch()
    caps={(int(n),h):int(v) for n,h,v in (line.split() for line in Path('bounds.txt').read_text().splitlines())}
    def q(n,d):return caps[n,sha256(d).hexdigest()]
    def double(n,d):
        w,b,c=seeds[n][0][:3]
        return d[w*(b+c)//4:].count(8)
    def show(a,b):return Decimal(a)/Decimal(b)
    mass=0
    for k,(c,K,F),cut in zip(roots,R,cuts):
        K-=cut
        E2=sum(cnt*double(n,d) for (n,d),cnt in c.items())
        assert E2%2==0
        total=4*K+sum(cnt*q(n,d) for (n,d),cnt in c.items())
        D=total-4*F
        print('Root F K 4Ncap 2E',k,F,K,total,E2)
        print('N / F',show(total,4*F),'K / F',show(K,F))
        print('E / F',show(E2,2*F),'A / F',show(E2-D,2*F),'A / E',show(E2-D,E2))
        assert total*10**8<102464139*4*F
        assert K*10**8<30635674*F
        assert (E2-D)*10000>3591*E2
        assert (E2-D)*10**7>276167*2*F
        mass+=total
    w,b,_=map(int,Path('pivot96.txt').read_text().splitlines()[0].split())
    scale=32*w*b
    print('Density',Fraction(mass,scale),show(100*mass,scale))
    original=sum(tpl[k].F for k in roots)
    assert 200*(mass-4*original)<scale
    assert mass*10**8<20778624*scale
    print('Difference (pp)',show(100*(mass-4*original),scale))
if __name__=='__main__':
    validate()
    refine()
