"""Cover the entire node-29 frame, including all residual reachable cells."""
from geometry import *
def frame(z):
 k=29
 G=check_geometry(z)
 b=tpl[k]
 lab=labels(b,sites(k))
 fixed={p for p,t in lab.items()if t>=10}
 earlier={p for p,t in lab.items()if t>10}
 blank={p for i,p in enumerate(special(b))if z>>i&1}|{(3,1),(4,2)}
 mk=lambda T:T|{q for p in T for q in neighbours(p)}
 full={(i,j) for i in range(1,b.W)for j in range(1-b.B,b.C)if (i-j)%2==0 and(i>2 or j>2)}
 inner={};domains={};faces=set()
 for idx,(n,path) in enumerate(getboxes(k),1):
    d,g=grid(keys.index(boxes2(29,0)[idx-1]))
    for key,v in d.items():domains[coord(path,key)]=v
    for key,v in g.items():
        if v:faces.add(coord(path,key))
    for key in [*g,*d]:inner[coord(path,key)]=idx
 R=fixed-earlier
 rem={};use=set()
 for t in range(1,13):
  R={q for p in R for q in neighbours(p)if q in full}-(mk(fixed if t>1 else earlier)|fixed|blank)
  for p in R:
    if p in G:
        use.add(p)
        r=(13-t)//2
        assert t%2 and r<=(1 if G[p]=='D' else 2)
    elif p in inner:
        if t%2:
            r=(13-t)//2
            assert domains[p]>>r&1,(p,t,r)
            if inner[p] in (4,8)and any(G.get(q)=='L'for f in neighbours(p) for q in neighbours(f)):
                assert r<=2,(p,r)
        else:assert p in faces
    else:rem.setdefault(p,set()).add(t)
 assert b[:5]==(56,40,40,73,474)
 assert len(inner)==1898 and len(fixed)==216
 assert set(inner)<=full|fixed and not blank&fixed
 extras={(i,2):{9,11}for i in range(6,23,2)}
 extras.update({(28,j):{11}for j in range(-14,15,2)})
 assert use==set(G) and rem==extras and not fixed & (use|rem.keys())
 # Every additional site can only communicate through the listed tiles.
 for p in rem:
    x,y=p
    adj=[q for q in neighbours(p) if q not in mk(fixed) and q not in blank and q in full]
    assert len(adj)==2
    assert sorted(inner[q] for q in adj)==([5,5] if x<28 else [3,3] if y<0 else [3,7] if y==0 else [7,7])
 for idx,(n,path) in enumerate(getboxes(k),1):
    w,B,C=seeds[n][0][:3]
    X={(i,j) for i in range(0,w+1,2)for j in range(-B,C+1,2) if coord(path,(i,j)) in rem}
    assert X==({(18,j)for j in range(-10,7,2)} if idx==5 else
               {(i,-12)for i in range(6,21,2)} if idx in (3,7) else set())
    if idx in (3,7):
        assert all(coord(path,(20,j))==(40+j,0) for j in range(-12,15,2))
 print('Frame',z,'new sites',len(rem),'interior',len(inner),'prefix',len(fixed))
 return set(G)|set(rem),set(inner),fixed
if __name__=='__main__':
 for z in [0,4]:frame(z)
