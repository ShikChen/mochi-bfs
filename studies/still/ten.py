"""Independent checker for the ten-step tradeoff. Only integer arithmetic."""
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

def rings(n):
    d=10
    x=timing[n]
    front={p for p in x if x[p]==d}
    fixed={p for p in x if x[p]>=d and p not in [(0,0),(1,-1)]}
    forbid={u for p in fixed for u in neighbours(p)}|fixed
    allowed={d:front}
    for step in range(d-1,-1,-1):
        fs={u for p in allowed[step+1] for u in neighbours(p)}
        allowed[step]=variable(n) if step==9 else fs-forbid
    return allowed


@lru_cache(None)
def old(n):
    return frozenset(p for p,t in timing[n].items() if t==0)

@lru_cache(None)
def exterior(n):
    w,b,c=seeds[n][0][:3]
    return frozenset((i,j) for i,j in rings(n)[0] if not (0<i<w and -b<j<c))

def frame(k):
    v=tpl[k];lab=labels(v,sites(k));boxes=getboxes(k)
    high={p for p,t in lab.items() if t>=10 and p not in {(0,0),(1,-1),(2,0)}}
    owner={coord(p,(x,y)):(idx,x,y) for idx,(n,p) in enumerate(boxes) for w,b,c in [seeds[n][0][:3]]for x in range(1,w,2) for y in range(1-b,c,2)}
    assert len(owner)==sum(seeds[n][0].W*(seeds[n][0].B+seeds[n][0].C)//4 for n,p in boxes)
    X=set();Z=set()
    for idx,(n,p) in enumerate(boxes):
        w,b,c=seeds[n][0][:3]
        for x,y in exterior(n):
            u,j=coord(p,(x,y))
            if any(q in high for q in neighbours((u,j))):continue
            if (u,j) not in owner:
                delta=min(u,v.W-u,j+v.B,v.C-j)
                if delta<0:assert delta==-1
                X.add((n,x,y,0,0,0));continue
            r,a,e=owner[u,j];m=boxes[r][0]
            X.add((n,x,y,m,a,e))
        for i,j in old(n):
            u,a=coord(p,(i,j))
            if min(u,v.W-u,a+v.B,v.C-a)==1:Z.add((n,i,j))
    return X,Z
def produce():
    X=set();Z=set()
    for k,l in enumerate(levels):
        if l==7:
            check(k)
            E,A=frame(k);X.update(E);Z.update(A)
    return sorted(X), sorted(Z)


def run(binpath,payload):
    inp=' '.join(map(str,payload))+'\n'
    lines=subprocess.check_output([binpath],input=inp,text=True).splitlines()
    table={}
    for line in lines[1:]:
        i,v,*m=map(int,line.split())
        assert i not in table
        table[i]=(v,tuple(m))
    return tuple(map(int,lines[0].split())),table

def prepare():
    ratio,rows=witness('pivot96.txt',96,5)
    assert ratio==Fraction(9379238933544849303500589219895,46251170313103538705905221260376)
    assert len(leaves)==16 and set(leaves)==rows
    assert levels.count(7)==15
    for k,l in enumerate(levels):
        if l==1:assert min(map(int,trees[k][2:4]))>=-2
        if l>0:
            left,right,dl,dr=map(int,trees[k][:4])
            assert tpl[k].D-max(tpl[left].B+2+dl,tpl[right].B+dr)>10
    arcs,border=produce()
    print('Seven-level groups',levels.count(7),'arcs',len(arcs),'boundary types',len(border))
    assert all((u,v) in old(n) for n,u,v in border)
    return arcs,border

def small(binpath):
    import random
    rng=random.Random(13827)
    trials=200
    assignments=0
    for case in range(trials):
        last=5 if case<120 else 1+(case%4)
        H,W=3+case%2,2+(case//2)%2
        if case%4==0:H=W=3
        faces=[(i,j)for j in range(W+1)for i in range(H+1)]
        cells=[(i,j)for j in range(W)for i in range(H)]
        domains=[rng.choice([(0,1),(0,2),(0,3),(0,4),(0,1,2),(0,5),(6,),(0,1,2)])for _ in cells]
        if case%4==0:
            domains=[(5,),(0,4),(0,3),(0,),(0,),(0,2),(0,),(0,),(0,1)]
        adj=[[k for k,(a,b) in enumerate(cells) if 0<=i-a<=1 and 0<=j-b<=1] for i,j in faces]
        gains=[(rng.randrange(12),rng.randrange(15)) for _ in faces]
        counted=[(rng.randrange(2),rng.randrange(2)) for _ in faces]
        flags=[(1<<rng.randrange(64),1<<rng.randrange(64)) for _ in faces]
        results=[]
        for x in product(*domains):
            assignments+=1
            required={i for i,h in enumerate(x)if 1<=h<last}
            total=bands=signal=0
            for f,idx in enumerate(adj):
                s={x[i] for i in idx}-{0}
                h=max(s,default=0)
                if s=={h-1,h}:required.difference_update(i for i in idx if x[i]==h-1)
                if h<=1:
                    total+=gains[f][h]
                    bands+=counted[f][h]
                    signal|=flags[f][h]
            if not required:results.append((total,bands,signal))
        opt=max(t for t,b,s in results)
        for mode,tags in enumerate([flags,counted]):
            payload=[H,W,opt-10,rng.randrange(1,H-1),mode+2*(5-last)]
            payload+=[sum(1<<h for h in d)for d in domains]
            for g,t in zip(gains,tags):payload.extend(g+t)
            if mode:
                brute={}
                for t,b,s in results:
                    if t>=opt-9:brute[b]=max(brute.get(b,(-1,())),(t,()))
            else:
                near=[0]*10
                for t,b,s in results:
                    for gap in range(opt-t,10):near[gap]|=s
                brute={0:(opt,tuple(near))}
            assert run(binpath,payload)[1]==brute
    print('Tiny grids',trials,'assignments',assignments,'modes 2')

