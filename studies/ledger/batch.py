from payment import check_pair,price
from family import *
from hashlib import sha256
@lru_cache(None)
def patches(k):
 if levels[k]==7:return [(k,())]
 return [(m,p+((b,s),))for h,b,s in ch[k]for m,p in patches(h)]
@lru_cache(None)
def borderinfo(k):
 v=tpl[k]
 ext=set()
 mods=[]
 for q,(n,path) in enumerate(getboxes(k)):
    for p in grow(n)[2]:
        x,y=coord(path,p)
        assert 3<=x<=v.W-3 and 1-v.B<=y<=v.C-1
        if y in (1-v.B,v.C-1):ext.add((x,y))
    w,b,r=seeds[n][0][:3]
    ends=[coord(path,(i,j))for i,j in ((0,-b),(w,r))]
    if min(y for x,y in ends)==-v.B or max(y for x,y in ends)==v.C:
        edge=[(i,j,coord(path,(i,j)))for i,j in rimlist(n)if coord(path,(i,j))[1]in(-v.B,v.C)]
        assert edge
        mods.append((q,n,edge))
 return ext,mods
def info(k):
 boxes=patches(k)
 v=tpl[k]
 T=set()
 for m,path in boxes:T.update(coord(path,p) for p in borderinfo(m)[0])
 changes=Counter()
 for m,path in boxes:
    for q,n,edges in borderinfo(m)[1]:
        # Need centres strictly outside the recipient h=7.
        effect=[]
        for i,j,(u,y) in edges:
            x,z=coord(path,(u,y))
            def loc(dx):return coord(path,(u+dx,y+(1 if y>0 else -1)))
            if any(loc(dx)in T for dx in [-1,1]) or min(x,v.W-x,v.B+z,v.C-z)==0:effect.append((i,j))
        changes[m,q,n,tuple(effect)]+=1
 return changes

def raw(k):
 v=tpl[k]
 lab=labels(v,sites(k));boxes=getboxes(k)
 high={p for p,t in lab.items()if t>=10 and p not in [(0,0),(1,-1),(2,0)]}
 banned=high|{u for p in high for u in neighbours(p)}
 a={z:set()for z in (-1,0,2,4,6,8,10)}
 interior=set();own={}
 for idx,(n,p) in enumerate(boxes):
    w,b,c=seeds[n][0][:3]
    interior.update(coord(p,(i,j))for i in range(2,w,2)for j in range(2-b,c,2))
    for i in range(1,w,2):
      for j in range(1-b,c,2):
        u=coord(p,(i,j));assert u not in own
        own[u]=idx
    for z in a:a[z].update(coord(p,q)for q in grow(n)[z])
 for z in (-1,0,2,4,6,8):a[z]-=banned
 def edge(i,j):return min(i,v.W-i,j+v.B,v.C-j)
 assert min(edge(*p) for p in a[2])>=1
 assert min(min(i,v.W-i)for i,j in a[2])>=3
 bmask={z:frozenset(a[z]) for z in (0,-1)}
 for j in (1-v.B,v.C-1):
    for i in range(1,v.W,2):
        if (i,j)not in banned:
            a[0].add((i,j))
            a[-1].update(p for p in neighbours((i,j))if p not in banned)
 seam={p for p in a[-1]-interior if edge(*p)>0}
 sfree=(v.W//2-1)*((v.B+v.C)//2-1)-len(seam)
 def role(p,z):return frozenset(own.get(q,-1)for q in neighbours(p)if q in a[z])
 roles={p:(role(p,0),role(p,2))for p in seam}
 data=[];off=[];charges={}
 miss=set()
 for p,(U,V)in roles.items():
    assert U
    if -1 in U or len(U)>2:miss.add(p)
    else:assert V<=U
 for idx,(n,path) in enumerate(boxes):
    w,b,c=seeds[n][0][:3]
    def inside(x,y):return 0<x<w and -b<y<c
    def at(x,y):return coord(path,(x,y))
    def dom(i,j):
        p=at(i,j)
        if p in a[10]:return 64
        return 1+sum(1<<(1+z//2) for z in (0,2,4,6,8) if p in a[z])
    def gate(i,j):
        p=at(i,j)
        if inside(i,j):return 3 if p in a[-1] else 0
        if p in banned:return 0
        zmax=max([int(p[1]in(-v.B,v.C))]+[z//2 for x,y in neighbours((i,j))if not inside(x,y) for z in (2,4,6,8,10)if at(x,y)in a[z]])
        assert zmax<=2
        if p not in seam or p in miss:return zmax
        U,V=roles[p]
        if idx not in U:return zmax
        if len(U)==1:assert not zmax;role=1
        elif len(V)==0:role=2
        elif len(V)==1:role=3 if idx in V else 4
        else:role=5
        return role*4+zmax
    grid=tuple(dom(i,j)for j in range(1-b,c,2)for i in range(1,w,2))
    face=tuple(gate(i,j)for j in range(-b,c+1,2)for i in range(0,w+1,2))
    for j in range(-b,c+1,2):
        for i in range(0,w+1,2):
            code=face[((j+b)//2)*(w//2+1)+i//2]
            if code>=4:
                point=at(i,j)
                assert point in seam and point not in miss
                lam=price(n,i==0 and -b<j<c,code)
                charges.setdefault(point,[]).append((code,lam))
    data.append((n,bytes(grid+face)))
    grid2=tuple(dom(i,j)&(~2 if at(i,j)not in bmask[0] else -1) for j in range(1-b,c,2)for i in range(1,w,2))
    def shut(i,j):
        p=at(i,j)
        if inside(i,j):return 3 if p in bmask[-1] else 0
        if p[1]in(-v.B,v.C):return 0 if p in banned else max([z//2 for x,y in neighbours((i,j))if not inside(x,y)for z in (2,4,6,8,10)if at(x,y)in a[z]]+[0])
        return gate(i,j)
    face2=tuple(shut(i,j)for j in range(-b,c+1,2)for i in range(0,w+1,2))
    assert all(a==b for a,b in zip(face,face2) if a>=4 or b>=4)
    off.append((n,bytes(grid2+face2)))
 for p in seam-miss:
    U,V=roles[p]
    assert len(charges[p])==len(U)
    if len(U)==2:check_pair(*charges[p])
    else:assert charges[p][0][0]==4
 return data,off,sfree

def batch():
 tables={};counts={};budget={}
 for k,h in enumerate(levels):
    if h==7:
        data,off,budget[k]=raw(k)
        tables[k]=data,off
        sites.cache_clear()
    if h>7:
        (x,u,_),(y,v,_)=ch[k]
        dl,dr=map(int,trees[k][2:4])
        budget[k]=budget[x]+budget[y]+max(u+dl,v+dr)//2-1
    if h==13:
        assert len(patches(k))==64
        row=Counter()
        for m,_ in patches(k):row.update(tables[m][0])
        for (m,q,n,active),tot in info(k).items():
            assert tables[m][0][q][0]==n==tables[m][1][q][0]
            if not active:
                row[tables[m][0][q]]-=tot
                row[tables[m][1][q]]+=tot
        assert min(row.values())>=0 and sum(row.values())==8192
        counts[k]=+row
    elif h>13:counts[k]=counts[ch[k][0][0]]+counts[ch[k][1][0]]
 w,b,_=map(int,Path('pivot96.txt').read_text().splitlines()[0].split())
 return [(counts[k],w*b//2-budget[k],tpl[k].F)for k in roots]
