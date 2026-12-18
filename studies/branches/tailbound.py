"""Enumerate the terminal six levels under one age-6 vertex."""
from itertools import combinations
from fractions import Fraction as F
from math import isqrt

def neighbors(point):
    x,y=point
    return {(x+1,y),(x-1,y),(x,y-1),(x,y+1)}

def adj(points):
    return set().union(*(neighbors(p) for p in points))

def subsets(points):
    for size in range(1,len(points)+1):
        for subset in combinations(points,size):
            yield set(subset)

def six():
    root,up={(0,0)},{(0,-1)}
    best={}
    for s5 in subsets(adj(root)-up):
        for s4 in subsets(adj(s5)-adj(up)):
            blocked1=adj(s4|root)
            for s3 in subsets(adj(s4)-adj(root)):
                blocked0=adj(s3|s5|up)
                choices=adj(s3)-adj(s5|up)
                # For each age-2 site take all reachable goal positions.
                # For equal unions only the least cost is relevant.
                dp={frozenset():0}
                for q in choices:
                    goals=frozenset(adj(neighbors(q)-blocked1)-blocked0)
                    for t,b in list(dp.items()):
                        u=t|goals
                        if b+1<dp.get(u,100):
                            dp[u]=b+1
                for t,b in dp.items():
                    if not t:continue
                    k=len(s4)+1+b
                    best[k]=max(best.get(k,0),len(t))
    return best

if __name__=='__main__':
    if not __debug__: raise SystemExit('Keep assertions enabled.')
    b=six()
    print('retained table',sorted(b.items()))
    assert max(F(t,k) for k,t in b.items())==F(13,5)
    assert max(b.values())==25
    c=F(18,13)
    for j in range(4,10):
        block=j+1+isqrt(4*j-1)+1
        c*=1+F(1,(2*j+1)**2-block)
    c*=F(41,40)
    print('white factor',c,float(c))
