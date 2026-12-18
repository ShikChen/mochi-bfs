from family import *
from hashlib import sha256
def fold(k,allow):
 v=tpl[k]
 lab=labels(v,sites(k));boxes=getboxes(k)
 high={p for p,t in lab.items()if t>=10 and p not in [(0,0),(1,-1),(2,0)]}
 banned=high|{u for p in high for u in neighbours(p)}
 a={z:set()for z in (-1,0,2,4,6,8,10)}
 interior=set()
 for n,p in boxes:
    w,b,c=seeds[n][0][:3]
    interior.update(coord(p,(i,j))for i in range(2,w,2)for j in range(2-b,c,2))
    for z in a:
        a[z].update(coord(p,q)for q in grow(n)[z])
 for z in (-1,0,2,4,6,8):a[z]-=banned
 def edge(i,j):return min(i,v.W-i,j+v.B,v.C-j)
 assert min(edge(*p) for p in a[2])>=1
 assert min(edge(*p) for p in a[0])>=-1
 # Check how far a candidate can extend.
 outer={p for p in a[-1]if edge(*p)<0}
 assert all(edge(*p)==-2 for p in outer)
 assert min(min(i,v.W-i)for i,j in a[2])>=3
 # Free every last centre on one of the two long sides.
 for j in ((1-v.B,v.C-1) if allow else ()):
    for i in range(1,v.W,2):
        if (i,j)not in banned:
            a[0].add((i,j))
            a[-1].update(p for p in neighbours((i,j))if p not in banned)
 inside={p for p in a[-1]if edge(*p)>0}
 # even positions in this height-7 frame which can never be a seam goal
 sfree=(v.W//2-1)*((v.B+v.C)//2-1)-len(inside-interior)
 data=[]
 for n,path in boxes:
    w,b,c=seeds[n][0][:3]
    def inside(x,y):return 0<x<w and -b<y<c
    def at(x,y):return coord(path,(x,y))
    def dom(i,j):
        p=at(i,j)
        if p in a[10]:return 64
        return 1+sum(1<<(1+z//2) for z in (0,2,4,6,8) if p in a[z])
    def gate(i,j):
        if inside(i,j):return 3 if at(i,j)in a[-1] else 0
        if at(i,j)in banned:return 0
        zmax=max([int(allow and jj in (-v.B,v.C)) for ii,jj in [at(i,j)]]+[z//2 for x,y in neighbours((i,j)) if not inside(x,y) for z in (2,4,6,8,10)if at(x,y) in a[z]]+[0])
        assert zmax<=2
        return zmax
    grid=tuple(dom(i,j)for j in range(1-b,c,2)for i in range(1,w,2))
    face=tuple(gate(i,j)for j in range(-b,c+1,2)for i in range(0,w+1,2))
    assert max(face)<=3
    data.append((n,grid+face))
 return data,sfree
def simple(n):
 w,b,c0=seeds[n][0][:3]
 h=w//2;t=(b+c0)//2
 a=grow(n)
 assert min(x for x,y in a[10])>=7
 def dom(i,j):
    if(i,j)in a[10]:return 64
    if i==1 and 1-b<j<0:return 1
    return 1+sum(1<<(z//2+1)for z in (0,2,4,6,8)if(i,j)in a[z])
 return tuple(dom(i,j)for j in range(1-b,c0,2)for i in range(1,w,2))+tuple(3*int(0<i<w and -b<j<c0 and(i,j)in a[-1])for j in range(-b,c0+1,2)for i in range(0,w+1,2))

def crop(n,d):
 w,b,r=seeds[n][0][:3];h=w//2;t=(b+r)//2
 z=simple(n)
 return tuple((x&y if j<h*t else (x if y==3 else 0)) for j,(x,y)in enumerate(zip(z,d)))

def leq(A,B):
 n,a=A;m,b=B
 if n!=m:return False
 w,z,r=seeds[n][0][:3]
 t=w*(z+r)//4
 return all((x|y==y if j<t else x<=y)for j,(x,y) in enumerate(zip(a,b)))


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

def read_caps(keys):
    digest={(n,sha256(bytes(d)).hexdigest()):(n,d) for n,d in keys}
    assert len(keys)==len(digest)
    E={}
    for line in Path('caps.txt').read_text().splitlines():
        n,h,v=line.split()
        t=digest[int(n),h]
        assert t not in E
        E[t]=int(v)
    assert set(E)==keys
    # A larger table with an equal or better bound suffices.
    use=[a for a in sorted(keys) if not any(a!=b and leq(a,b) and E[b]<=E[a] for b in keys)]
    assert all(any(leq(a,b) and E[b]<=E[a] for b in use)for a in keys)
    return E,use

def prepare():
    a={};b={};local={};dead={}
    for k,l in enumerate(levels):
        if l!=7:continue
        a[k],dead[k]=fold(k,True)
        b[k],_=fold(k,False)
        assert len(b[k])==128 and all(leq(o,p)for o,p in zip(b[k],a[k]))
        local[k]=[(n,crop(n,d))for n,d in b[k]]
        sites.cache_clear()
    keys=[{p for r in t.values()for p in r}for t in (b,a,local)]
    print('Distinct local tables',*[len(z) for z in keys])
    E,use=read_caps(set.union(*keys))
    print('Union and tables after dominance',len(E),len(use))
    print('Local caps by type',[max(E[n,d]for m,d in keys[2]if m==n)for n in seeds])
    # C is the number of clean targets. U is the interior cap and X the
    # number of distinct even positions removed from the seam budget.
    C={};U={};X={};groups=0
    for k,l in enumerate(levels):
        if l<7:continue
        if l==7:
            C[k]=sum(E[t]for t in local[k])
            X[k]=dead[k]
        else:
            (x,u,_),(y,v,_)=ch[k]
            dl,dr=map(int,trees[k][2:4])
            C[k]=C[x]+C[y]
            X[k]=X[x]+X[y]+max(u+dl,v+dr)//2-1
        if l==13:
            assert len(patches(k))==64
            cap=sum(E[t] for m,path in patches(k)for t in a[m])
            for (m,q,n,received),z in info(k).items():
                assert a[m][q][0]==b[m][q][0]==n
                if not received:cap-=(E[a[m][q]]-E[b[m][q]])*z
            U[k]=cap
            groups+=1
        if l>13:U[k]=U[ch[k][0][0]]+U[ch[k][1][0]]
    print('Level 7 and 13 groups',len(a),groups)
    w,b0,_=map(int,Path('pivot96.txt').read_text().splitlines()[0].split())
    for k in roots:
        g=tpl[k].F
        cap=w*b0//2-X[k]
        print('Root F C I S',k,g,C[k],U[k],cap)
        assert C[k]*10**8<77893420*g
        assert U[k]*10**8<83298484*g
        assert cap*10**8<31938662*g
        assert (g-U[k])*10000>5229*cap
    print('Ratios',C[k]/g,U[k]/g,cap/g,(g-U[k])/cap)
    return E,use
