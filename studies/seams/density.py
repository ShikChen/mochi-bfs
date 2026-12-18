"""Exact upper bounds, with natural logs. Use Python 3.8+ and leave assertions on."""
from fractions import Fraction as Q
import sys
if not __debug__:
    raise SystemExit("Keep assertions on")
U=Q(6347,25000)
with open("proof.txt") as f:
    A,L,cap,B,delta=map(int,next(f).split())
    for i in range(256+16+256+256+4096+256+32+256+256+4096):
        next(f)
    depth=int(next(f))
    rate=0
    for i in range(depth+1):
        rate+=int(next(f))
        for j in range(24):
            next(f)
    for j in range(1,depth+1):
        for k in range(j+1):next(f)
    for j in range(depth):rate+=sum(map(int,next(f).split()))
    for _ in range(2*4*(324+18)):
        assert len(next(f).split())==16
    for d in [4,5]:
        for _ in range(int(next(f))):
            assert len(next(f).split())==d
    for d in [16,36]:
        for _ in range(8):assert len(next(f).split())==d
    assert not f.read().strip()
    print("sum of weights",rate)
    assert Q(L-A-B-delta-rate,2*L)==U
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
for s in sys.argv[1:] or ['1','1.5','2','2.439','3','3.949','5','10','13','20','54.840','100']:
    c=Q(s)
    x=cap(c)
    print(s,percent(x))
    for a,b in [('2.439',6),('3.949',5),('54.840',4)]:
        if c<=Q(a):assert x<Q(1,b)
