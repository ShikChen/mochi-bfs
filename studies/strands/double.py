from arcs import *
from certify import coordinates
def decode(i,f,r,s,side):
    # r and s encode the word and centers in the standard orientation
    n,B=keys[i]
    w,b,c=seeds[n][0][:3]
    g,pos=data(n,B);h,m=g[:2]
    if side=='R':
        assert len(s)==(h+1)*m
        order=sorted(range(m),key=lambda j:-pos(h,j)[1])
        C={pos(x,j):int(s[a*(h+1)+x])for a,j in enumerate(order)for x in range(h)}
        edge=[(w,y)for y in coordinates(i)]
        assert s[h::h+1]==''.join(str(int(e!='0'))for e in r)
    else:
        assert side=='U' and len(s)==h*m
        order=sorted(range(m),key=lambda j:pos(0,j)[1])
        C={pos(x,j):int(s[a*h+x])for a,j in enumerate(order)for x in range(h)}
        edge=[(u,c)for u in range(w-2,0,-2)]
        assert r.endswith('0');r=r[:-1]
    assert len(r)==len(edge) and set(r)<=set('013')
    for a in range(h*m):
        assert g[4+a]>>C[pos(a%h,a//h)]&1
    C={p:d for p,d in C.items()if d>0}
    gates={p for p,d in zip(edge,r)if d!='0'}
    C.update({p:1 for p in gates})
    rel={p:2*v-3 for p,v in C.items()}
    for u,v in enumerate(g[4+h*m:]):
        if v:
            p=pos(u%(h+1),u//(h+1),1)
            X={C[q]for q in neighbours(p)if q in C}
            if X=={1}:rel[p]=-2
            if X and max(X)==min(X)+1:rel[p]=2*max(X)-4
    assert list(rel.values()).count(-2)==f
    for p,d in C.items():
        if d==6:assert p in variable(n)
        elif p not in gates or r[edge.index(p)]=='3':
            assert any(rel.get(q)==2*d-2 for q in neighbours(p))
    return rel
upper={(int(a),int(l)):(r,s)for a,l,r,s in (t.split()for t in Path('u.txt').read_text().splitlines())}
def uppair(a,b,d):
    if (a,b,d)==(0,22,0):return (48,56)
    if (a,b,d)==(0,1,0):return (47,47)
    if (a,b,d)==(0,0,0):return (47,44)
    if (a,b,d)==(0,0,-2):return (48,44)
def alter(k,z,v,A,rewrite):
    p=getboxes(k);K=boxes2(k,z)
    added={};old=set();gain=0
    for idx,(f,r,s,side)in rewrite.items():
        i=keys.index(K[idx]);n,path=p[idx]
        gain+=f-caps[i]
        old.update(coord(path,q)for q in tile(i))
        for q,d in decode(i,f,r,s,side).items():
            u=coord(path,q)
            if u in added:assert added[u]==d
            added[u]=d
    assert old<=A
    B=(A-old)|added.keys()
    sh,lab=check_board(k,z,B,v.F+gain)
    assert all(lab[p]==d+2 for p,d in added.items())
    return sh,B
def stage4(k,z):
    sh,A=combine(k,z)
    for (u,v,a,t,b,s),L in crossings(k,z).items():
        assert t==s=='U'
        p=uppair(a,b,L[0][2]-L[0][1])
        if p:
            assert u==4 and v==12
            return alter(k,z,sh,A,{x:(f,*upper[i,f],'U')for x,i,f in [(u,a,p[0]),(v,b,p[1])]})
    return sh,A
