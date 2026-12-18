"""Check the 144 panels with only the Python standard library."""
from collections import Counter,deque
from itertools import product
from pathlib import Path
if not __debug__:raise RuntimeError('Enable assertions')
pairs=[(a,b)for b in range(4)for a in range(4)if min(a,b)<2]
cost=[0,2,2,3]
tips={(16,-8),(14,8)}
prior={(16,-6),(14,6)}
trunk={(i,0)for i in range(2,16,2)}|{(16,-j)for j in (2,4)}|{(14,j)for j in (2,4)}
def coords():
    return [[(i,j)for j in range(-19,20)if not (i+j)%2]for i in range(1,30)]
def show(p):
    return ''.join(''.join('#'if z in p else '.'for z in r)+'\n'for r in coords())
def read(path):
    s=Path(path).read_text()
    p={z for line,row in zip(s.splitlines(),coords())for z,c in zip(row,line)if c=='#'}
    assert show(p)==s
    return p
def bfs(p):
    assert all(0<i<30 and -20<j<20 and not (i+j)%2 for i,j in p)
    assert {v for v in p if v[0]<=2 and v[1]<=2}=={(1,-1),(2,0)}
    sites={((i+j)//2,(i-j)//2)for i,j in p}
    q=deque([(0,0)])
    d={(0,0):0}
    while q:
        x,y=q.popleft()
        for z in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if z in sites and z not in d:d[z]=1+d[x,y];q.append(z)
    assert len(d)==len(p)+1
    return {(x+y,x-y):v for (x,y),v in d.items()}
def near(i,j):
    return {(i+a,j+b)for a,b in product((-1,1),repeat=2)}
base=read('base.txt');d=bfs(base)
def make(k):
 p={t for t in k if k[t]}|{(1,-1)}
 for i in range(1,30,2):
    for j in range(-19,20,2):
        if i==1 and j<=2:continue
        v={k.get(t,0)for t in near(i,j)}-{0}
        if v and (v=={1}or max(v)-min(v)==1):p.add((i,j))
 return p
def getk(d):return {z:(38-v)//2 for z,v in d.items()if v and v%2==0}
def inc(side,lo,a):
    r=16-2*side;i=r+4*lo-2;s=side*2-1
    return {(i,j*s) for u,j in enumerate((6,4)) if (a>>u)&1}
