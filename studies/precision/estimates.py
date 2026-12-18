"""Exact rational checks for the reported estimates and necessary sizes."""
from fractions import Fraction as F
from pathlib import Path

lo = F(5968189,33030144)
with Path(__file__).with_name("proof.txt").open() as stream:
    A,L,cap,older,extra=map(int,stream.readline().split())
K = A+extra+older+sum([166472010294,3,15,2,1,629482245,4845282018,
                        7991677734,1,32605568749])
hi=F(L-K,2*L)
assert K==612544017688 and hi==F(2978156813,11735030774)
assert hi<F(6347,25000)
mid=(lo+hi)/2
err=(hi-lo)/2
for name,x in [('lo',lo),('hi',hi),('mid',mid),('err',err)]:
    print(name,x,'percent',format(float(x*100),'.12f'))
assert F('0.217236')-F('0.036548')<=lo<=hi<=F('0.217236')+F('0.036548')
for e,n in [(F(1,1000),1076),(F(1,10000),10834)]:
    assert lo*(1-F(n-2,n+4)**2)>2*e
    print('DP width, necessary', e,n)
# Use only a partial sum rounded down. No evaluation of pi needed.
z=sum(10**12//(j*j) for j in range(1,4097))
for i,m in [(3,16),(4,72),(5,232),(6,752)]:
    b=lo*F(z,10**12)/(F(2149,4114)*(m+1)**2+36)
    assert b>F(1,10**i)
    print('raw sync upper, necessary', F(1,10**i),m, 'witness gap >',b)
