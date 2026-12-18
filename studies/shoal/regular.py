"""Recompute allowed labels. Check all supplied orders before scanning."""
import subprocess, sys, tempfile
from pathlib import Path
from itertools import product
from io import StringIO
if not __debug__: raise RuntimeError('Enable assertions')
pts=list(product(range(1,15),range(1,20)))
allfaces={(x,y):[(i,j)for i in (x-1,x)for j in (y-1,y)if(i,j)in pts]for x in range(1,16)for y in range(1,21)if x>1 or y>11}
wall={(i,10):19-i for i in range(1,8)}
for t in range(1,4):
    wall[8,10-t]=wall[7,10+t]=12-t
def around(s):
 r=8-s;q=2*s-1
 return [(r,10+4*q),(r-1,10+4*q),(r+1,10+4*q),(r-1,10+3*q),(r+1,10+3*q)]
def geo(q):
    side=q//2;lower=q%2
    sign=2*side-1
    r=8-side
    w=[(r,10+sign*j)for j in range(5,10)]
    seam=[(i,9+2*side)for i in range(r+1,15)] if lower else []
    X=range(1,r+1)if not lower else range(r+1,16)
    Y=range(1,11)if not side else range(20,10,-1)
    return side,lower,r,w,seam,X,(Y if lower else Y[::-1])
def prepare(q,a,cm):
    side,lower,r,w,seam,X,Y=geo(q)
    fixed=dict(wall)
    A=around(side)
    if not missing:fixed[A[0]]=8
    ban={(1,i)for i in range(1,12)if i!=10}
    if missing:ban.add(A[0])
    for j,t in enumerate([A[1+lower],A[3+lower]]):
        if a>>j&1:fixed[t]=8
        elif a:ban.add(t)
    g={k:v for k,v in allfaces.items()if k[0]in X and k[1]in Y and (not lower or k[1]!=10+side)}
    gates=sorted(f for f,v in g.items()if max(fixed.get(t,0)for t in v)==8)
    if cm>=1<<len(gates):return
    targets=set()
    for j,f in enumerate(gates):
        if cm>>j&1:targets.update(g[f])
    pre=targets-set(fixed)-ban
    p={t:{fixed.get(t,0)}for t in pts}
    for i,j in w+seam:
        if (i,j)in pre:continue
        kmax=min(4,8-max(4,i-9))if abs(j-10)==1 else 12-abs(j-10)
        p[i,j].update(range(kmax+1))
    for t in pre:p[t].add(7)
    for k in range(6,0,-1):
        for v in g.values():
            if all(p[t]&{0,k,k+1}for t in v):
                for t in v:
                    if t in fixed or t in ban or t in pre:continue
                    if any(k+1 in p[u]for u in v if u!=t):p[t].add(k)
    free={t for t in pts if len(p[t])>1}
    G={r:[t for t in v if t in free]for r,v in g.items()if all(t not in fixed for t in v)and any(t in free for t in v)}
    assert all(any(t in v for v in G.values())for t in w+seam)
    return p,G,pre,gates
def kinds(q,a):
  seen=set()
  order=[]
  for mask in range(16):
    h=prepare(q,a,mask)
    if h is None:break
    p,G,pre,gates=h
    key=tuple(sorted(pre))
    if key in seen:continue
    seen.add(key)
    s=str(q)+str(a)+str(mask)
    order.append(s)
  return order
def gen(q,a,cm,permutation):
    stream=StringIO()
    def write(*row):print(*row,file=stream)
    side,lower,r,w,seam,X,Y=geo(q)
    p,G,pre,gates=prepare(q,a,cm)
    order=[(int(v)//20+1,int(v)%20+1)for v in permutation]
    assert sorted(order)==sorted(G)
    initial=w if lower else []
    last=seam if lower else w
    write(q,len(order),len(initial),len(last))
    for t in pts:write(min(p[t]),sum(1<<v for v in p[t]),int(t in pre))
    for x,y in initial+last+order:write(x,y)
    return stream.getvalue()

