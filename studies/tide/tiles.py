"""Propagate restrictions on the five corners. Build the internal DP instance."""
from family import *
from joins import bfs
def special(v):
    w,b,c=v[:3]
    return [(1,3),(3,-3),(3,1-b),(w-1,1-b),(w-1,c-1)]
def sub(k,z):
    (l,s,_),(r,t,_)=ch[k]
    a,b=map(int,trees[k][2:4])
    last=max(s+a,t+b)
    def mask(x,u):return int(last==u+2)+2*int(x==-4)
    za=mask(a,s)|((z&14)<<1)
    zb=mask(b,t)|((z&1)<<2)|(z&16)
    assert za&tpl[l].bits==za and zb&tpl[r].bits==zb
    return (l,za),(r,zb)
def patch(k,z):
    v=tpl[k]
    lab=labels(v,sites(k));sp=special(v)
    fixed={p for p,t in lab.items() if t>=10 and p not in [(0,0),(1,-1),(2,0)]}
    B=fixed|{q for p in fixed for q in neighbours(p)}|{p for i,p in enumerate(sp)if z>>i&1}
    boxes=getboxes(k)
    out=[]
    for n,path in boxes:
        w,b,c=seeds[n][0][:3]
        F={u for p,d in timing[n].items()if d>=10 and p not in [(0,0),(1,-1)]for u in [p,*neighbours(p)]}
        active=tuple(sorted((i,j)for i in range(1,w)for j in range(1-b+(1-i%2),c,2) if (i,j)not in F and coord(path,(i,j)) in B))
        assert all(min(i,w-i,j+b,c-j)<=3 for i,j in active)
        out.append((n,active))
    return out
@lru_cache(None)
def hist(k,z):
 if levels[k]==2:return Counter(patch(k,z))
 a,b=sub(k,z)
 return hist(*a)+hist(*b)
def variants():
    return sum((hist(k,0)for k in roots),Counter())
@lru_cache(None)
def pair(k,z,level):
 if levels[k]==level:return Counter([(k,z)])
 a,b=sub(k,z)
 return pair(*a,level)+pair(*b,level)
def groups(level):return sum([pair(k,0,level)for k in roots],Counter())
def boxes2(k,z):
 if levels[k]==2:return patch(k,z)
 a,b=sub(k,z)
 return boxes2(*a)+boxes2(*b)
def data(n,B):
 v,_=seeds[n]
 w,b,c,d,f,_=v

 F={u for p,d in timing[n].items()if d>=10 and p not in [(0,0),(1,-1)] for u in [p,*neighbours(p)]}
 B=set(B)|F
 X=list(range(2,w,2));Y=list(range(2-b,c,2))
 if n in (4,6,10,11,13,14,15,16):Y.reverse()
 H,W=len(X),len(Y)
 def pos(i,j,r=0):
    return X[0]+2*i-r,Y[0]+(1 if Y[1]>Y[0] else -1)*(2*j-r)
 regions=[variable(n)]
 assert len(regions[0])
 for step in range(10):
    A={u for p in regions[-1]for u in neighbours(p) if 0<u[0]<w and -b<u[1]<c and u not in B}
    regions.append(A)
 def dom(u):
    return 1+sum(1<<(6-z//2)for z in range(0,11,2)if u in regions[z])
 g=[H,W,f-2,(H-1)//2]+[dom(pos(i,j))for j in range(W)for i in range(H)]
 for j in range(W+1):
    for i in range(H+1):
        u=pos(i,j,1)
        score=int(u not in B)
        g.append(score)
 return g,pos

keys=sorted(variants())
layouts={}
caps={}
for row in Path('layouts.txt').read_text().splitlines():
    i,n,c,d=row.split()
    assert int(i)==len(layouts) and keys[int(i)][0]==int(n)
    layouts[int(i)]=d
    caps[int(i)]=int(c)
assert len(keys)==len(layouts)==29
def analyze(k,z):
    G=boxes2(k,z)
    mapping={}
    for idx,((n,path),key)in enumerate(zip(getboxes(k),G)):
        ix=keys.index(key)
        w,b,c=seeds[n][0][:3]
        for j in range(-b+2,c,2):
            q=coord(path,(w,j))
            mapping.setdefault(q,[]).append((ix,idx,j))
    Y={}
    for q,t in mapping.items():
        if len(t)!=2:continue
        (a,u,j),(b,v,r)=sorted(t)
        Y.setdefault((a,b,u,v),[]).append((j,r,q))
    assert len(Y)==1
    return Y

@lru_cache(None)
def rows():
 S={}
 for k,z in groups(3):
    for (a,b,u,v),pairs in analyze(k,z).items():
        S.setdefault((a,b),set()).update((j,r)for j,r,q in pairs)
 return S
def wing(ix,y,s,limit=-2):
    key=keys[ix]
    n,B=key
    g,pos=data(n,B);h,w=g[:2]
    g[2]=caps[ix]+limit
    assert all(g[4+h*j+h-1]&2 for j in range(w))
    hits=0
    for j in range(w+1):
        q=4+h*w+j*(h+1)+h
        if abs(pos(h,j,1)[1]-y)==1:
            if g[q]:g[q]=1+s
            hits+=1
    assert hits==2
    return g
def tasks():
    return sorted({(ix,y,s)for (a,b),J in rows().items()for j,r in J for ix,y in [(a,j),(b,r)]for s in (1,2)})
