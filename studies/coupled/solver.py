"""Verify the joint bound. Python >= 3.10 and g++ with C++17, no other packages."""
from deeper import *
import random
from payment import fee,price
from edge22 import lowerK

def problem(n,d):
    w,b,c=seeds[n][0][:3]
    H,W=w//2,(b+c)//2
    def pos(i,j,z):
        if n in (4,6,10,11,13,14,15,16): j=W-1+z-j
        return z*H*W+j*(H+z)+i
    assert len(d)==H*W+(H+1)*(W+1)
    offset=0
    g=[H,W,offset,(H-1)//2]+[d[pos(i,j,0)]for j in range(W)for i in range(H)]
    for j in range(W+1):
        for i in range(H+1):
            x=d[pos(i,j,1)]
            if 0<i<H and 0<j<W:assert x in [0,3]
            else:assert x%4<=2
            lam=price(n,i==0 and 0<j<W,x)
            r=(i in (0,H))!=(j in (0,W))
            iso=i in (0,H) and 2<=j<=W-2 and all(d[pos(i,k,1)] in (17,21,22)for k in (j-1,j,j+1))
            offset,f=fee(x,lam,r,bonus(n,i,j,H,W,x),iso)
            g[2]+=offset
            g.extend(f)
    return g

def solve(exe,g):
    raw=subprocess.check_output([exe],input=' '.join(map(str,g))+'\n',text=True)
    return tuple(map(int,raw.split()))

