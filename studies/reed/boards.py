"""Check the two families of boards directly in the original grid."""
from examples import *
from shapes import half
outer={(29,j)for j in range(-19,20,2) if abs(j)>1}|{(i,-19)for i in range(17,30,2)}|{(i,19)for i in range(15,30,2)}
extra=json.loads(Path('plus.json').read_text())
def gain(x,y):
    return int(y==11 or (x in (10,11) and y in (5,6,7,10)))
def best(x,y):
    key=f'{x}-{y}'
    if key not in extra:return witness(x,y)
    r=extra[key]
    p={z for line,row in zip(r,coords())for z,c in zip(row,line)if c=='#'}
    assert show(p).splitlines()==r
    return p
def check(p,x,y,g):
    pat=pairs[x]+pairs[y]
    ds=bfs(p)
    def layer(d):return {v for v,t in ds.items()if t==d}
    assert max(ds.values())==37
    assert all(ds[v]<18 for v in trunk-{(16,-4),(14,4)})
    assert layer(18)=={(16,-4),(14,4)}
    assert layer(20)==prior|set().union(*(inc(j//2,j%2,a)for j,a in enumerate(pat)))
    assert layer(22)==(tips if not g else {(16,-8),(16,8)}|({(18,8)}if y==10 else set()))
    assert ds[14,8]==22+2*g
    end=layer(37)
    assert outer<=end and max(Counter(ds.values()).values())==len(end)==simple(pat)+g
    return end
def past():
    P=json.loads(Path('examples.json').read_text())
    A,B=[[half(i,r)for r in section]for i,section in enumerate(P)]
    sets=set()
    for (a,t),(b,u) in product(A,B):
        ds=bfs(a|b|{(1,-1)}|{(i,0)for i in range(2,16,2)})
        assert max(ds.values())==37 and {z for z in ds if ds[z]==37}==t|u
        assert len(t|u)==131
        sets.add(t|u)
    common=frozenset.intersection(*sets)
    assert len(sets)==96 and len(common)==119 and len(outer)==31 and outer<=common
    for s in [0,1]:
        for t in inc(s,1,3):assert len(near(*t)&(common-outer))==2
    print('96 earlier terminal sets. All 31 outer sites and both neighbours per added lower site checked.')
if __name__=='__main__':
    past()
    table=Counter()
    improvement=Counter()
    for x,y in product(range(12),repeat=2):
        g=gain(x,y)
        assert g==int(f'{x}-{y}' in extra)
        left=check(witness(x,y),x,y,0)
        right=check(best(x,y),x,y,g)
        t=2+sum(v.bit_count()for v in pairs[x]+pairs[y])
        table[t,len(right)]+=1
        if g:improvement[len(left-right)]+=1
    assert sum(improvement.values())==len(extra)==20
    print('144 x 2 BFS checks passed. Improvements by removed terminal count',sorted(improvement.items()))
    for t in range(2,9):
        n=max(k for i,k in table if i==t)
        assert n==131-max((t-1)//2,2*t-10)
        print(t,n,table[t,n])
