"""Exact upper bounds, with natural logs. Use Python 3.8+ and leave assertions on."""
from fractions import Fraction as Q
import sys
if not __debug__:
    raise SystemExit("Keep assertions on")
U=Q(703,2709)
L1,K1=5201280000000,1228800000000+240768000000+1032192000000
L2,K2=211682380000,99999998644+6222219640
assert Q(L1-K1,2*L1)==U and Q(L2-K2,2*L2)==Q(2491,10000)
weight=10647666427180*43**2
combined=Q(weight*(L1-K1)+L2-K2,2*(weight*L1+L2))
assert combined<U
print("strict upper",combined)
def cap(c):
    assert c>0
    t=max(Q(13863,10000),2/c)
    term=total=Q(1)
    for i in range(1,101):
        term*=t/i
        total+=term
    # exp(-t) < 1/total
    return U*(1-(2/c)/(t+4/total))
def percent(x):
    y=-((-x*10**9)//1)
    return f'{y//10000000}.{y%10000000:07d}%'
for s in sys.argv[1:] or ['1','1.5','2','2.342','3','3.655','5','10','13','20','22.881','100']:
    c=Q(s)
    x=cap(c)
    print(s,percent(x))
    for a,b in [('2.342',6),('3.655',5),('22.881',4)]:
        if c<=Q(a):assert x<Q(1,b)
