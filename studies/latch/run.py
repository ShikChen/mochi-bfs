"""Generate the domains from the theorem and run the C++ verifier.
order.txt supplies permutations only. Each is checked against the face set."""
from pathlib import Path
from itertools import product
import subprocess, sys, io
if not __debug__:raise RuntimeError('Enable assertions')
points=list(product(range(1,15),range(1,20)))
wall={(i,10):19-i for i in range(1,8)}
for t in range(1,5):
    wall[8,10-t]=wall[7,10+t]=12-t
gates=[(8,6),(9,6),(7,15),(8,15)]
gate_sites={(8,5),(9,5),(7,15),(8,15)}
def generate(tag,path):
    half=tag in ('left','right')
    # Values 9 and above stand for any site strictly earlier than distance 22.
    early=dict(wall)
    zero={(1,j)for j in range(1,12)if j!=10}
    if half:
        early.update(dict.fromkeys(gate_sites,7))
        zero.update({(i,10)for i in range(8,15)}|{(9,6),(8,14)})
    free=set(points)-early.keys()-zero
    p={u:{early.get(u,0)}for u in points}
    g={(x,y):[(i,j) for i in (x-1,x)for j in (y-1,y)if (i,j)in p]
       for x in range(1,16)for y in range(1,21)if x>1 or y>11}
    limit=6 if half else 7
    cut=set()
    if not half:
        ports={r for r,v in g.items()if max(early.get(u,0)for u in v)==8}
        assert ports==set(gates)
        for i,r in enumerate(gates):
            if int(tag[i//2])&(1<<(i%2)):cut.update(g[r])
    for k in range(limit,0,-1):
        for v in g.values():
            if not all(p[t]&{0,k,k+1}for t in v):continue
            for t in v:
                if t not in free or (t in cut)!=(k==7):continue
                if any(k+1 in p[u]for u in v if u!=t):p[t].add(k)
    needed={(x-1)*20+y-1 for (x,y),v in g.items()
            if (not half or (y>10)==(tag=='right'))
            and all(t not in early or early[t]<=7for t in v)
            and any(len(p[t])>1 for t in v)}
    assert sorted(path)==sorted(needed)
    out=io.StringIO()
    print(14,19,limit,len(path),file=out)
    for t in points:print(*t,min(p[t]),sum(1<<k for k in p[t]),file=out)
    for u in path:print(u//20+1,u%20+1,file=out)
    return out.getvalue()
def run():
    order={name:list(map(int,seq))for name,*seq in (s.split()for s in Path('order.txt').read_text().splitlines())}
    alltags=[str(i)+str(j)for i in range(4)for j in range(4)]+['left','right']
    assert set(order)==set(alltags)
    for name in sys.argv[1:] or alltags:
        text=generate(name,order[name])
        if name in ('left','right'):
            r=subprocess.run(['./proof',name],input=text,stdout=subprocess.PIPE,text=True,check=True)
            Path(name+'.txt').write_text(r.stdout)
        else:subprocess.run(['./proof',name],input=text,text=True,check=True)
if __name__=='__main__':run()
