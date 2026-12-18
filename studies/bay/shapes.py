"""Enumerate terminal sets, then independently test 96 physical boards by BFS."""
from pathlib import Path
from collections import deque, Counter
from itertools import product
import json
if not __debug__:raise RuntimeError('Enable assertions')

# Each row contains the alternatives for one group, in diagonal coordinates.
groups=[
 [[[25,-3],[27,-3]],[[27,-3],[27,-1]],[[27,-1],[29,-1]]],
 [[[3,-3],[5,-13],[5,-3]],[[3,-3],[5,-9],[5,-3]],
  [[5,-13],[5,-5],[5,-3]],[[5,-13],[5,-5],[7,-5]]],
 [[[1,3],[3,3],[3,9]],[[1,3],[3,3],[3,13]],
  [[3,3],[3,5],[3,13]],[[3,5],[3,13],[5,5]]],
 [[[9,17],[17,15],[17,17],[19,13]],[[11,13],[13,15],[13,17],[21,17]]]]
trunk={(i,0)for i in range(2,16,2)}|{(16,-j)for j in (2,4,6)}|{(14,j)for j in (2,4,6)}
tips={(16,-8),(14,8)}
forks={(16,-10),(18,-10),(14,10),(16,10)}
assert len(trunk)==13

def half(s,row):
    assert len(row)==126
    k={(2*i,2*j):int(row[(i-1)*9+a],20)for i in range(1,15)
       for a,j in enumerate(range(-9,0) if s==0 else range(1,10))}
    p={v for v in k if k[v]}
    for i in range(1,8):k[2*i,0]=19-i
    terminal=set()
    for i in range(1,30,2):
        for j in range(-19+20*s,20*s,2):
            if i==1 and j<=2:continue
            c={k.get((i+u,j+v),0)for u in (-1,1)for v in (-1,1)}-{0}
            if c=={1}:p.add((i,j));terminal.add((i,j))
            if len(c)==2 and max(c)-min(c)==1:p.add((i,j))
    return p,frozenset(terminal)

def bfs(p):
    assert all(0<i<30 and -20<j<20 and (i+j)%2==0 for i,j in p)
    assert {v for v in p if v[0]<=2 and v[1]<=2}=={(1,-1),(2,0)}
    sites={((i+j)//2,(i-j)//2)for i,j in p}
    q=deque([(0,0)])
    d={(0,0):0}
    while q:
        x,y=q.popleft()
        for v in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if v in sites and v not in d:d[v]=1+d[x,y];q.append(v)
    assert len(d)==len(p)+1
    return {(x+y,x-y):v for (x,y),v in d.items()}

def coords():
    return [[(i,j)for j in range(-19,20)if not (i+j)%2]for i in range(1,30)]
def pack(p):
    return [''.join('#'if z in p else '.' for z in r)for r in coords()]
def unpack(rows):
    assert len(rows)==29
    assert all(len(r)==len(t)and set(r)<={'.','#'}for r,t in zip(rows,coords()))
    return {z for r,t in zip(rows,coords())for c,z in zip(r,t)if c=='#'}

def run(full=True):
    sel=json.loads(Path('examples.json').read_text())
    sets=[]
    for s,tag in enumerate(('left','right')):
        rows=Path(tag+'.txt').read_text().splitlines()if full else sel[s]
        assert len(set(rows))==len(rows)==(2772 if full else (12,8)[s])
        patterns={}
        for row in rows:
            _,T=half(s,row)
            assert len(T)==(63,68)[s]
            patterns.setdefault(T,row)
        common=frozenset.intersection(*patterns)
        total=frozenset.union(*patterns)
        print(tag,'patterns',len(patterns),'common',len(common),'possible',len(total))
        assert len(common)==(58,61)[s]and len(total)==(68,75)[s]
        if s==1:assert {(i,1)for i in range(17,30,2)}<=common
        options=list(product(*groups[s*2:s*2+2]))
        terminals=[common|frozenset(map(tuple,a+b))for a,b in options]
        assert len(set(terminals))==len(terminals)and set(terminals)==set(patterns)
        assert [half(s,r)[1] for r in sel[s]]==terminals
        sets.append([(p,t)for p,t in map(lambda e:half(s,e),sel[s])])
    patterns=set()
    for (p,t),(q,u) in product(*sets):
        S={(1,-1)}|{(i,0)for i in range(2,16,2)}|p|q
        d=bfs(unpack(pack(S)))
        assert max(d.values())==37 and sum(v==37 for v in d.values())==131
        assert {z for z in d if d[z]==37}==t|u
        assert all(d[z]<22 for z in trunk)
        assert {z for z in d if d[z]==22}==tips
        assert {z for z in d if d[z]==24}==forks
        assert not any((i,0)in S for i in range(16,30,2))
        assert max(Counter(d.values()).values())==131
        patterns.add(t|u)
    assert len(patterns)==96 and len(frozenset.intersection(*patterns))==119
    assert len(frozenset.union(*patterns))==143
    print('96 distinct terminal sets verified by 4-neighbour BFS, 119 common, 143 possible.')
    # An edge replaces one terminal position, with no constraint on earlier sites.
    one={a:{b for b in patterns if len(a-b)==1}for a in patterns}
    def distances(a):
        d={a:0};q=deque([a])
        while q:
            u=q.popleft()
            for b in one[u]:
                if b not in d:d[b]=d[u]+1;q.append(b)
        return d
    halves=[{a for a in patterns if set(map(tuple,z))<=a}for z in groups[3]]
    assert halves[0].isdisjoint(halves[1])and set.union(*halves)==patterns
    for part in halves:
        assert len(part)==48 and all(set(distances(a))==part for a in part)
        assert max(max(distances(a).values())for a in part)==8
    assert min(len(a-b)for a in halves[0]for b in halves[1])==4
    print('Single replacements: two components, sizes 48, 48, diameters 8, 8, minimum cross replacement 4.')
    # Test the four entrance blanks and all 119 one-site deletions.
    forced=frozenset.intersection(*patterns)
    assert {(3,-19),(29,-19),(29,19)}<=forced
    q=unpack(Path('flexible.txt').read_text().splitlines())
    assert (3,-1)in q and not q&{(1,3),(3,-3),(3,1),(4,2)}
    assert q==S-{(3,1)}
    for u in [None]+sorted(forced):
        d=bfs(q-{u})
        assert max(d.values())==37 and sum(v==37 for v in d.values())==131-int(u is not None)
        assert all(d[z]<22 for z in trunk)
        assert {z for z in d if d[z]==22}==tips
    print('Flexible entrance 131, all 119 single deletions 130.')
    return sets

if __name__=='__main__':
    import sys
    run('--examples'not in sys.argv)
