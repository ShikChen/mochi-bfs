"""Build the DAG, check the 128-leaf pieces and propagate possible suffixes."""
from collections import Counter, deque
from fractions import Fraction
from itertools import product
from pathlib import Path
import os
from functools import lru_cache
import subprocess
import tempfile
from joins import leaf, join, unfold, witness, neighbours

if not __debug__:
    raise RuntimeError('Assertions must be enabled')
os.chdir(Path(__file__).resolve().parent)

def labels(v,sites):
    d={(0,0):v.D}
    q=deque(d)
    while q:
        p=q.popleft()
        for z in neighbours(p):
            if z in sites and z not in d:
                d[z]=d[p]-1
                q.append(z)
    assert len(d)==len(sites)+1 and min(d.values())==0
    assert list(d.values()).count(0)==v.F
    return d

leaves=Path('leaves96.txt').read_text().splitlines()
seeds={i:leaf(row) for i,row in enumerate(leaves,1)}
timing={i:labels(*v) for i,v in seeds.items()}

trees=[s.split() for s in Path('pivot96.txt').read_text().splitlines()[2:]]
tpl=[];levels=[];ch={}
for k,row in enumerate(trees):
 if len(row)==4:
    tpl.append(leaf(' '.join(row))[0]);levels.append(0)
 else:
    l,r,a,b=map(int,row[:4]);tpl.append(join(tpl[l],tpl[r],a,b));levels.append(levels[l]+1)
    ch[k]=[(l,tpl[l].B+2,-1),(r,tpl[r].B,1)]
def coord(path,p):
    i,j=p
    for u,s in path:i,j=u+j,s*i
    return i,j
@lru_cache(maxsize=256)
def sites(k):
 if not k in ch:return leaf(' '.join(trees[k]))[1]
 l,r,a,b=map(int,trees[k][:4])
 return unfold(tpl[l],tpl[r],a,b,sites(l),sites(r))
def getboxes(k):
 if not k in ch:return [(leaves.index(' '.join(trees[k]))+1,())]
 return [(n,p+((u,s),)) for l,u,s in ch[k] for n,p in getboxes(l)]
def check(k):
 v=tpl[k];lab=labels(v,sites(k));boxes=getboxes(k)
 high={p for p,t in lab.items() if t>=10 and p not in {(0,0),(1,-1),(2,0)}}
 origin=set()
 for idx,(n,p) in enumerate(boxes):
    w,b,c=seeds[n][0][:3]
    for xy,t in timing[n].items():
        if t>=10 and xy not in ((1,-1),(0,0)):
            f=coord(p,xy)
            assert f in high and lab[f]==t
            if t==10:origin.add(f)
    assert all(coord(p,(0,j)) in high for j in range(4-b,0,2)),(k,idx,n)
    if n in (1,3,9):assert coord(p,(0,0)) in high
    for j in range(3-b,0,2):assert any(x in high for x in neighbours(coord(p,(1,j))))
 assert {coord(p,q) for n,p in boxes for q in old(n)}=={q for q,t in lab.items() if t==0}
 assert origin=={p for p,t in lab.items()if t==10}
def variable(n):
    w,b,c=seeds[n][0][:3]
    t=timing[n]
    old={p for p in t if t[p]==9}
    def edge(x,y):return min(x,w-x,y+b,c-y)
    assert all(edge(*p)>=7 for p in t if t[p]==10)
    assert all(edge(*p)>=8 for p in old)
    can={u for p in t if t[p]==10 for u in neighbours(p)
           if t.get(u,-1)<10 and not any(t.get(r,-1)>10 for r in neighbours(u))}
    assert old<=can and min(edge(*u) for u in can)>=6
    return can

@lru_cache(None)
def rings(n):
    d=10
    x=timing[n]
    front={p for p in x if x[p]==d}
    fixed={p for p in x if x[p]>=d and p not in [(0,0),(1,-1)]}
    forbid={u for p in fixed for u in neighbours(p)}|fixed
    allowed={d:front}
    for step in range(d-1,-2,-1):
        fs={u for p in allowed[step+1] for u in neighbours(p)}
        allowed[step]=variable(n) if step==9 else fs-forbid
    return allowed


@lru_cache(None)
def old(n):
    return frozenset(p for p,t in timing[n].items() if t==0)


roots=list(map(int,Path('pivot96.txt').read_text().splitlines()[1].split()))
grow=rings
def rimlist(n):
    w,b,c=seeds[n][0][:3]
    return [(i,j) for i in range(0,w+1,2) for j in range(-b,c+1,2)
            if min(i,w-i,j+b,c-j)==0]

def validate():
    exact,_=witness('pivot96.txt',96,5)
    assert exact==Fraction(9379238933544849303500589219895,46251170313103538705905221260376)
    for k,h in enumerate(levels):
        if h==7:
            check(k)
            sites.cache_clear()
        if h>0:
            l,r,x,y=map(int,trees[k][:4])
            assert levels[l]==levels[r]==h-1
            if h==1:assert min(x,y)>=-2
            a,b=ch[k]
            assert a[1]==tpl[l].B+2 and b[1]==tpl[r].B
            assert tpl[k].D-max(a[1]+x,b[1]+y)>10
        if h>7:assert min(tpl[k][:3])>=12
