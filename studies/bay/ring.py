from itertools import product
import math,sys
from functools import lru_cache
pts=list(product(range(1,15),range(1,20)))
allfaces={(x,y):[(i,j)for i in (x-1,x)for j in (y-1,y)if(i,j)in pts]for x in range(1,16)for y in range(1,21)if x>1 or y>11}
wall={(i,10):19-i for i in range(1,8)}
for t in range(1,3):
    wall[8,10-t]=wall[7,10+t]=12-t
import math,sys
from pathlib import Path
def geo(q,b):
    side=q//2;lower=q%2
    sign=2*side-1
    r=8-side
    w=[(r,10+sign*j)for j in ((4,6,7,8,9)if b==2 else range(5,10))]
    seam=[(i,9+2*side)for i in range(r+1,15)] if lower else []
    X=range(1,r+1)if not lower else range(r+1,16)
    Y=range(1,11)if not side else range(20,10,-1)
    return side,lower,r,w,seam,X,(Y if lower else Y[::-1])

def limits(t,r):
    x,y=t
    if x==14 and abs(y-10)>=2 or abs(y-10)==9 and x>r:return 1
    return 8
def prepare(q,a=0,cm=0):
    side,lower,r,w,seam,X,Y=geo(q,cm//16)
    fixed=dict(wall)
    A=(r,10+(side*2-1)*3)
    targets=[(r+2*lower-1,10+(side*2-1)*j)for j in (3,2)]
    c=9
    fixed[A]=c
    for j,v in enumerate(targets):
        if a&(1<<j):fixed[v]=9
        elif a:fixed[v]=0
    ban={(1,i)for i in range(1,12)if i!=10}
    g={k:v for k,v in allfaces.items()if k[0]in X and k[1]in Y and (not lower or k[1]!=10+side)}
    top=(r,10+(side*2-1)*4)
    gates=sorted(f for f,v in g.items()if max(fixed.get(t,0)for t in v)==9)
    b=cm//16
    if b<2:fixed[top]=8 if b==0 else 0
    if b==2:ban.add((r,10+(2*side-1)*5))
    p={t:{fixed.get(t,0)}for t in pts}
    for i,j in w+seam:
        cap=min(6,9-max(3,i-9))if abs(j-10)==1 else min(7,12-abs(j-10))
        p[i,j].update(range(min(limits((i,j),r),cap)+1))
    for k in range(8,0,-1):
        for v in g.values():
            if all(p[t]&{0,k,k+1}for t in v):
                for t in v:
                    if t in fixed or t in ban or t==top or k>limits(t,r):continue
                    if any(k+1 in p[u]for u in v if u!=t):p[t].add(k)
    free={t for t in pts if len(p[t])>1}
    G={r:[t for t in v if t in free]for r,v in g.items()if max(fixed.get(t,0) for t in v)<=9 and any(t in free for t in v)}
    assert all(any(t in v for v in G.values())for t in w+seam)
    return p,G,set(),gates

def specification(q,a,cm,order):
    side,lower,r,w,seam,X,Y=geo(q,cm//16)
    p,G,pre,_=prepare(q,a,cm)
    faces=[(int(v)//20+1,int(v)%20+1)for v in order]
    assert sorted(faces)==sorted(G)
    before,after=(w,seam) if lower else ([],w)
    data=[(q,len(faces),len(before),len(after))]
    for t in pts:
        pass
        data.append((min(p[t]),sum(1<<v for v in p[t]),int(t in pre)))
    return ''.join(' '.join(map(str,row))+'\n'for row in data+before+after+faces)
