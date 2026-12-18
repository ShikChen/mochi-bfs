"""The timing option that first preserves the far corner at D=37."""
from compare import *
from verify import audit
old=base('leaves96.txt')
extended=base('only0.txt')
for i,A in enumerate([old,extended]):
    f,h=step({z:v.F for z,(v,_,_) in A.items()})
    states=sorted(v[3:]for v,n in f.items() if v[:3]==(32,20,22) and n==147)
    print('147 in the same frame, (D,mask)',states)
    assert states==[[(37,3),(39,18)],[(37,3),(37,18),(39,18)]][i]
    assert max(n for v,n in f.items() if v[:3]==(32,20,22))==147
    z=(32,20,22,39-2*i,18)
    v,P,c=tree(1,z,[h],A)
    print('join',h[z])
    assert audit(32,20,22,P)[0][:5]==v[:5] and (31,21) not in P
    child=A[(22,16,16,25-2*i,16)]
    levels=audit(22,16,16,child[1])[1]
    print('round 24',levels[23],'peak',max(levels),'peak round',levels.index(max(levels))+1)
    assert levels[23]==[31,79][i]
for i in (0,1):
    rows=Path('one%d-96.txt'%i).read_text().splitlines()
    nodes=[]
    for r in rows[2:]:
        if r.endswith('+'):
            a,b,p,q=map(int,r.split()[:-1])
            nodes.append(join(nodes[a],nodes[b],p,q))
        else:nodes.append(leaf(r)[0])
    if i==0:
        assert (32,20,22,37,147,18) in nodes and (22,16,16,25,79,16) not in nodes
    assert not any(v[:4]==(168,120,124,261)for v in nodes)
    print('route',i,'has 147 at distance 37 with last corner empty:',(32,20,22,37,147,18)in nodes)
