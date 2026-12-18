"""Check the two-contact lemma on actual BFS boards (including the cut gap)."""
from collections import deque,Counter
from random import Random

def near(p):
    x,y=p
    return {(x+1,y),(x-1,y),(x,y+1),(x,y-1)}

def trim(n,rng):
    rate=rng.randrange(54,86)
    a={(i,j) for i in range(n) for j in range(n) if rng.randrange(100)<rate}
    src=(rng.randrange(n),rng.randrange(n))
    d={src:0}
    q=deque([src])
    while q:
        p=q.popleft()
        for u in sorted(near(p)&a):
            if u not in d:
                d[u]=d[p]+1
                q.append(u)
    if max(d.values())<7:return None
    D=rng.randint(7,max(d.values()))
    lev=[set() for i in range(D+1)]
    for p,v in d.items():
        if v<=D:lev[D-v].add(p)
    for k in range(1,D+1):
        for p in sorted(lev[k]):
            if all(len(near(child)&lev[k])>1 for child in near(p)&lev[k-1]):
                lev[k].remove(p)
    assert lev[-1]=={src}
    return lev

def test():
    rng=Random(2718)
    hist=Counter()
    boards=cuts=0
    for n in (8,11,16,19):
        for _ in range(350):
            lev=trim(n,rng)
            if not lev: continue
            boards+=1
            D=len(lev)-1
            for s in range(7,D+1,2):
                cuts+=1
                r=s-4
                W=set().union(*lev[:r+1:2])
                X=set().union(*lev[3:r+1:2])
                Y=lev[0]|set().union(*(near(p) for p in X))
                assert W<=Y
                P=set().union(*lev[s:])
                B=set().union(*lev[s::2])
                assert not (P&Y)
                for w in Y-W:
                    h=len(B&near(w))
                    assert h<=2
                    hist[h]+=1
                E=sum(len(near(p)&P) for p in B)
                assert E<=len(P)+len(lev[s])-2
                # Exact count including the one-cell exterior halo.
                cells=sum((i+j-sum(next(iter(lev[0]))))%2==0
                          for i in range(-1,n+1) for j in range(-1,n+1))
                assert 4*cells>=4*len(P)-E+2*len(Y)+2*len(W)
    assert hist[2]>0
    print('boards',boards,'cuts',cuts,'histogram',sorted(hist.items()))

if __name__=='__main__':
    if not __debug__: raise SystemExit('Keep assertions enabled.')
    test()
