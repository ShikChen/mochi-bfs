from examples import *
from shapes import half,groups
import json
P=json.loads(Path('examples.json').read_text())
cols=[[half(i,r)[1] for r in section]for i,section in enumerate(P)]
U=frozenset.union(*(frozenset.union(*a) for a in cols))
cm=frozenset.union(*(frozenset.intersection(*a) for a in cols))
bottom={(25,-3),(25,1),(27,-3),(27,-1),(27,1),(29,-3),(29,-1),(29,1)}
small=[{t for t in U if t[0]<=7-2*s and t[1]*(2*s-1)>0 and abs(t[1])<=13}for s in range(2)]
tip={t for t in U if t[0]>=7 and t[1]>=13}
patches=small+[tip,bottom]
def key(lost):
    opts=[list(map(lambda a:set(map(tuple,a)),groups[i]))for i in (1,2,3,0)]
    code=tuple(g.index(set.union(*g)-lost) for g,region in zip(opts,patches[:4]))
    assert len(lost)==12
    return code
def family():
    picks={}
    for l,r in product(P[0],P[1]):
        p,t=half(0,l);q,u=half(1,r)
        base=p|q|{(1,-1)}|{(i,0)for i in range(2,16,2)}
        idx=key(U-(t|u))
        assert idx not in picks
        picks[idx]=(base,t|u)
    assert len(picks)==96
    return picks
def added(a,b):
    return set().union(*(inc(j//2,j%2,h)for j,h in enumerate(pairs[a]+pairs[b])))
def excluded(add):
    return set().union(*(near(*v)&U for v in add))
