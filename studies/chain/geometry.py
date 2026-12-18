"""Derive all usable common non-corner sites and check the domain relaxations."""
from maker import *
from boards import build
def check_geometry(z):
    k=29
    v=tpl[k]
    lab=labels(v,sites(k))
    fixed={p for p,t in lab.items()if t>=10}
    earlier={p for p,t in lab.items()if t>10}
    blank={p for i,p in enumerate(special(v))if z>>i&1}
    blocked=fixed|{q for p in fixed for q in neighbours(p)}|blank
    inner={};border={};domains={};faces=set()
    for idx,((n,path),key)in enumerate(zip(getboxes(k),boxes2(k,z)),1):
        ix=[0,12,7,14,1,17,7,15][idx-1]
        assert keys.index(key)==(13 if z==4 and idx==2 else ix)
        assert n==keys[ix][0]
        dom,legal=grid(ix)
        w,b,c=seeds[n][0][:3]
        for i in range(w+1):
            for j in range(-b+i%2,c+1,2):
                p=coord(path,(i,j))
                if i in (0,w) and j in (-b,c):continue
                if i in (0,w) or j in (-b,c):
                    token=('L',j) if i==0 else ('R',j) if i==w else ('D',i) if j==-b else ('U',i)
                    border.setdefault(p,[]).append((idx,token))
                else:
                    assert p not in inner
                    inner[p]=idx
                    if i%2:
                        if legal[i,j]:faces.add(p)
                    else:domains[p]=dom[i,j]
    assert not inner.keys()&border.keys()
    assert all(inner[q]==a for p,a in inner.items()for q in neighbours(p)if q in inner)
    edges={}
    gates={}
    for p,T in border.items():
        if len(T)<2 or p in blocked:continue
        (a,(c,j)),(b,(d,r))=T
        assert c==d
        assert sorted(inner[q]for q in neighbours(p))==[a,a,b,b]
        edges.setdefault((a,b,c),[]).append((j,r))
        gates[p]=c
    pattern={(1,2,'L'):(4,4,4),(2,4,'D'):(4,4,8),(3,4,'L'):(2,4,7),
             (3,7,'R'):(-10,-10,13),(7,8,'L'):(2,4,7),(6,8,'D'):(2,2,9),(5,6,'L'):(2,4,5)}
    assert set(pattern)==set(edges)
    for e,(a,b,n) in pattern.items():
        assert sorted(edges[e])==[(a+i*2,b+i*2)for i in range(n)]
    assert len(gates)==53
    # Expand walks through ALL 53 gates. At step one a center may touch
    # L(D-10) itself. Later no variable position may touch the fixed prefix.
    valid=set(inner)|set(gates)
    frontier=fixed-earlier
    assert frontier<=set(inner)
    for t in range(1,13):
        ban=blocked if t>1 else fixed|blank|{q for p in earlier for q in neighbours(p)}
        frontier={q for p in frontier for q in neighbours(p)if q in valid and q not in ban}
        for p in frontier:
            if t%2:
                r=(13-t)//2
                if p in gates:
                    assert r<=(1 if gates[p]=='D' else 2)
                else:
                    assert domains[p]>>r&1,(p,inner[p],r,domains[p])
                    if inner[p] in (4,8)and any(gates.get(q)=='L'for f in neighbours(p) for q in neighbours(f)):
                        assert r<=2,(p,r)
            else:assert p in faces,(p,t,inner[p])
    print('Geometry',k,z,'interiors',len(inner),'gates',len(gates))
    return gates
if __name__=='__main__':
    for z in [0,4]:check_geometry(z)
