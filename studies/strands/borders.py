"""Check the join conditions for every R replacement inside a 16-tile context.
Before the two halves meet we permit target faces to rely on a future gate.
No earlier point may rely on it. Distances are stored as D+2 minus distance.
"""
from totals import *

def test():
    possibilities={}
    for (a,b,d),(v,w) in moves.items():
        for i,s in [(a,v),(b,w)]:possibilities.setdefault(i,set()).add(s)
    tried=0
    covered=set()
    for k,z in sorted(groups(4)):
        cases=[combine(k,z),stage4(k,z)]
        geom=getboxes(k)
        for sh,V in cases:
            before=labels(sh,V)
            for j in (5,7,9,11,13,15):
                i=keys.index(boxes2(k,z)[j])
                n,path=geom[j]
                w,b,c=seeds[n][0][:3]
                frame={coord(path,(x,y))for x in range(1,w) for y in range(1-b,c) if (x+y)%2==0}
                old={coord(path,u):d+2 for u,d in tile(i).items()}
                assert all(before[u]==v for u,v in old.items())
                assert all(before[u]>=12 for u in (before.keys()&frame)-old.keys())
                for spec in possibilities.get(i,()):
                    covered.add((i,spec))
                    data=decode(i,*spec)
                    A={coord(path,p):t+2 for p,t in data.items() if p[0]<w}
                    G={coord(path,p) for p in data if p[0]==w}
                    assert A.keys()<=frame and all(u[0]==(0 if j in (9,11)else sh.W)for u in G)
                    assert not G&before.keys()
                    assert not (A.keys()-old.keys())&before.keys()
                    for u in G:
                        assert all(p in frame or p not in before for p in neighbours(u))
                    def at(p):return A.get(p)if p in old or p in A else before.get(p)
                    for p,t in A.items():
                        H=[at(u)for u in neighbours(p)if at(u)!=None]
                        assert all(abs(d-t)==1 for d in H)
                        assert t+1 in H or t==0 and any(u in G for u in neighbours(p))
                    for p in old:
                        for u in neighbours(p):
                            assert u in frame or u not in before
                    assert all(p[0]>2 or p[1]>2 for p in A)
                    assert all(at(p)==before.get(p)for p in [(3,-1),(3,1),(4,2)])
                    assert all(at(p)==None for l,p in enumerate(special(sh))if z>>l&1)
                    tried+=1
    assert len(covered)==sum(map(len,possibilities.values()))
    print('R replacements',len(covered),'context checks',tried)
if __name__=='__main__':test()
