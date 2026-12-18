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
    fixed[A[0]]=8
    ban={(1,i)for i in range(1,12)if i!=10}
    for j in range(2):
        if a>>j&1:fixed[r+2*lower-1,10+(2*side-1)*(3-j)]=9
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
    if seam and a>=2:
        f=(r+1,9 if not side else 12)
        assert max(fixed.get(t,0)for t in g[f])>=10
        G[f]=[t for t in g[f]if t in free]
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
def gen(q,a,cm,permutation,entry):
    stream=StringIO()
    def write(*row):print(*row,file=stream)
    side,lower,r,w,seam,X,Y=geo(q)
    p,G,pre,gates=prepare(q,a,cm)
    order=[(int(v)//20+1,int(v)%20+1)for v in permutation]
    assert sorted(order)==sorted(G)
    initial=w if lower else []
    last=seam if lower else w
    write(q,len(order),len(initial),len(last))
    def cell(j):return (r+2*lower-1,10+(2*side-1)*j)
    zeros=set()
    if a:zeros.update({cell(2),cell(3)}) # the predecessor at distance 19
    if entry==lower:zeros.update({cell(3),cell(4)}) # predecessor at 21
    for t in pts:
        force=t in zeros and len(p[t])>1
        assert not force or (t not in w+seam and 0 in p[t])
        write(min(p[t]),sum(1<<v for v in p[t]),2 if force else int(t in pre))
    for x,y in initial+last+order:write(x,y)
    return stream.getvalue()

def compute(folder,entry):
    patterns=[tag for q in range(4)for a in range(4)for tag in kinds(q,a)]
    order={tag:seq for tag,*seq in (s.split()for s in Path('line.txt').read_text().splitlines())}
    assert set(order)==set(patterns)
    for tag in patterns:
        q,a,k=int(tag[0]),int(tag[1]),int(tag[2:])
        specification=gen(q,a,k,order[tag],entry)
        top=folder/('upper'+str(q//2)+'-'+str(entry))
        out=folder/('side'+str(q//2)+str(a)) if q%2 else top
        print('sector',entry,tag,end=' ',flush=True)
        subprocess.run(['./force',str(out),str(top),str(a)],input=specification,text=True,check=True)

if __name__=='__main__':
    with tempfile.TemporaryDirectory()as p:
        for e in range(2):compute(Path(p),e)
        result=subprocess.check_output(['./reward',p,p,'0','0'],text=True)
        print(result,end='')
        assert result.splitlines()[-1]=='tight 144'
        assert [row.split()for row in result.splitlines()[-13:-1]]==[['131']*12]*12

