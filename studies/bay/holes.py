"""Validate every position of one missing point per side by physical BFS."""
from common import *
def verify():
    sides=[sorted((i,j)for i,j in outer if j*(2*s-1)>0)for s in range(2)]
    assert list(map(len,sides))==[15,16]
    assert sum(map(len,low))==57
    branches=[set.union(*(near(*v)for v in inc(s,1,3)))&cm for s in range(2)]
    assert list(map(len,branches))==[3,3] and not branches[0]&branches[1]
    for s in range(2):
        for t in inc(s,1,3):
            assert len(near(*t)&branches[s])==2
    count=0
    for x,y in product([0,4,8],repeat=2):
        start=best(x,y)
        full=check(start,x,y,0)
        assert cm-full==set.union(set(),*(branches[s]&set.union(*(near(*t) for t in inc(s,1,pairs[a][1])))for s,a in enumerate([x,y])if a))
        for u,v in product([None]+sides[0],[None]+sides[1]):
            missing={u,v}-{None}
            p=start-missing
            ds=bfs(p)
            ends={z for z in ds if ds[z]==37}
            assert max(ds.values())==37 and ends==full-missing
            assert max(Counter(ds.values()).values())==len(ends)==131-2*((x!=0)+(y!=0))-len(missing)
            count+=1
    assert count==2448
    print(count,'physical BFS checks, all 272 choices of gaps and 9 choices of branches')
if __name__=='__main__':verify()

def corner():
    p=read('jack.txt')
    full=check(best(4,4),4,4,0)
    ds=bfs(p)
    last={t for t,d in ds.items() if d==37}
    assert outer-last=={(29,19)} and len(full-last)==len(last-full)==19
    assert (28,18) not in ds and (29,19) not in ds and ds[27,17]==37
    for gap in [None]+sorted(t for t in outer if t[1]<0):
        dist=bfs(p-{gap})
        assert all(dist[v]<18 for v in trunk-{(16,-4),(14,4)})
        assert {t for t,d in dist.items() if d==18}=={(16,-4),(14,4)}
        assert {t for t,d in dist.items() if d==20}==prior|{(16,6),(18,-6)}
        assert {t for t,d in dist.items() if d==22}=={(14,8),(16,-8),(16,8)}
        assert {t for t,d in dist.items() if d==37}==last-{gap}
        assert max(dist.values())==37 and len(last-{gap})==max(Counter(dist.values()).values())==127-(gap is not None)
    print('16 corner constructions verified by BFS')
if __name__=='__main__':corner()
