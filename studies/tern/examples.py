"""Check all 1,024 subsets with only the Python standard library."""
from collections import Counter,deque
from itertools import product
from pathlib import Path
if not __debug__:raise RuntimeError('Enable assertions')
pairs=[(a,b)for b in range(4)for a in range(4)if min(a,b)<2]
cost=[0,1,2,2]
tips={(16,-8),(14,8)}
prior={(16,-6),(14,6)}
trunk={(i,0)for i in range(2,16,2)}|{(16,-j)for j in (2,4)}|{(14,j)for j in (2,4)}
slots=[(i,j)for x,y in [(16,-1),(14,1)] for i in (x-2,x+2)for j in (8*y,6*y)]
def origins(pattern):
    return {v for k,v in enumerate(slots) if pattern[k//2]>>(k%2)&1}
def coords():
    return [[(i,j)for j in range(-19,20)if not (i+j)%2]for i in range(1,30)]
def show(p):
    return ''.join(''.join('#'if z in p else '.'for z in r)+'\n'for r in coords())
def read(path):
    s=Path(path).read_text()
    p={z for line,row in zip(s.splitlines(),coords())for z,c in zip(row,line)if c=='#'}
    assert show(p)==s
    return p
def bfs(p):
    assert all(0<i<30 and -20<j<20 and not (i+j)%2 for i,j in p)
    assert {v for v in p if v[0]<=2 and v[1]<=2}=={(1,-1),(2,0)}
    sites={((i+j)//2,(i-j)//2)for i,j in p}
    q=deque([(0,0)])
    d={(0,0):0}
    while q:
        x,y=q.popleft()
        for z in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if z in sites and z not in d:d[z]=1+d[x,y];q.append(z)
    assert len(d)==len(p)+1
    return {(x+y,x-y):v for (x,y),v in d.items()}
def near(i,j):
    return {(i+a,j+b)for a,b in product((-1,1),repeat=2)}
# Each upper inner tip frees one more score if we reroute a nearby branch.
fixes=[{(12,-6):2,(10,-8):3,(10,-6):0,(4,-4):1,(6,-6):2},
       {(4,6):2,(10,6):2,(8,6):0,(8,8):3,(2,4):1,(10,8):0}]
def edit(d,pattern,improve=True,absent=()):
    k={z:(38-v)//2 for z,v in d.items()if v and v%2==0}
    k.update(dict.fromkeys(origins(pattern),8))
    for z in absent:k.pop(z)
    if improve:
        for s in range(2):
            if pattern[s*2]&2:k.update(fixes[s])
    p={t for t in k if k[t]}|{(1,-1)}
    for i in range(1,30,2):
        for j in range(-19,20,2):
            if i==1 and j<=2:continue
            v={k.get(t,0)for t in near(i,j)}-{0}
            if v and (v=={1}or max(v)-min(v)==1):p.add((i,j))
    return p
def penalty(pat):
    return sum((int(v!=0)if i%2==0 else cost[v])for i,v in enumerate(pat))
def checked(p,expected):
    d=bfs(p)
    assert max(d.values())==37
    assert all(d[t]<20 for t in trunk)
    assert {t for t in d if d[t]==20}==prior
    assert {t for t in d if d[t]==22}==expected
    return d
ends=[(16,-8),(14,8)]
def configurations():
    for left,right in product([None]+pairs,repeat=2):
        pat=(left or (0,1))+(right or (0,1))
        missing={t for t,r in zip(ends,(left,right))if r is None}
        yield pat,missing

def feasible_board(base,targets):
    # Keep the reachable prefix through distance 22, then grow a path
    # from that layer without touching anything at distance 21 or less.
    data={v:u for v,u in base.items()if 0<u<22 and
          not(u==19 and near(*v)&targets)}
    p=set(data)|targets
    d=bfs(p)
    assert all(d[t]==u for t,u in data.items())
    assert {z for z in d if d[z]==22}==targets
    blocked={q for z,u in d.items()if u<=21 for q in near(*z)}
    taken=set(p)|{(0,0)}
    def extend(z,left):
        if left==0:return True
        for q in sorted(near(*z),key=lambda p:(-abs(p[1]),p[0])):
            if q in taken or q in blocked:continue
            if not (0<q[0]<30 and abs(q[1])<20 and (q[0]>2 or q[1]>2)):continue
            if (near(*q)&taken)-{z}:continue
            taken.add(q)
            if extend(q,left-1):return True
            taken.remove(q)
        return False
    for t in sorted(targets,key=lambda z:-abs(z[1])):
        if extend(t,15):return taken-{(0,0)}
    return None

import json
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

def previous():
    s=json.loads(Path('halves.json').read_text())
    seen=set()
    for a,b in product(*s):
        board=half(0,a)[0]|half(1,b)[0]|{(1,-1)}|{(i,0) for i in range(2,16,2)}
        d=checked(board,tips)
        seen.add(frozenset(t for t,v in d.items()if v==37))
    assert len(seen)==96 and all(len(s)==131 for s in seen)
    print('All 96 terminal sets still attained under the new hypotheses')

def main():
    previous()
    base=read('base.txt');d=checked(base,tips)
    assert sum(a==37 for a in d.values())==131
    count=Counter();top=Counter();achieved=Counter()
    for pat,absent in configurations():
        must=(tips-absent)|origins(pat)
        p=edit(d,pat,True,absent)
        new=checked(p,must)
        n=sum(v==37 for v in new.values())
        assert n==131-penalty(pat)
        plain=checked(edit(d,pat,False,absent),must)
        assert sum(v==37 for v in plain.values())==131-sum(cost[a]for a in pat)
        assert max(Counter(new.values()).values())==n
        count[n]+=1
        achieved[len(must),n]+=1
        top[len(must)]=max(top[len(must)],n)
    assert sum(count.values())==169
    print('BFS',sorted(count.items()))
    lone=checked(read('one.txt'),{(16,8)})
    assert sum(v==37 for v in lone.values())==75==max(Counter(lone.values()).values())
    top[1]=75
    assert [top[i]for i in range(1,9)]==[75,131,130,130,129,129,128,127]
    print('Attained',sorted(top.items()))
    possible=Counter();bounds=Counter();good=Counter();exact=0
    ties=Counter()
    for pat in product(range(4),repeat=4):
        for selected in (set(),{ends[0]},{ends[1]},tips):
            must=selected|origins(pat)
            if not must:continue
            ok=all(any(near(*u).isdisjoint(must)for u in near(*v))for v in prior)
            # The two inner tips block the two inward neighbours. When
            # both are present, they also block both outward neighbours.
            assert ok==(pat[:2]in pairs and pat[2:]in pairs)
            if not ok:continue
            p=feasible_board(d,must)
            assert p is not None,must
            checked(p,must)
            t=len(must)
            possible[t]+=1
            weight=0;strict=False
            for j,center in enumerate(ends):
                a,b=pat[2*j:2*j+2]
                if center in selected:weight+=int(a!=0)+cost[b]
                else:
                    weight+=1
                    strict|=(a,b)!=(0,1)
            if not strict:exact+=1
            upper=131-weight-int(strict)
            if upper>=130:good[upper]+=1
            if t>1:
                assert upper<=131-max((t-1)//2,t-4)
                bounds[t]=max(bounds[t],upper)
                if upper==top[t]:
                    assert not strict and selected==tips
                    assert pat[1]<=1 and pat[3]<=1
                    ties[t]+=1
    print('Feasible layers by size',sorted(possible.items()))
    assert sum(possible.values())==575 and exact==169
    assert good==Counter({130:10,131:1})
    bounds[1]=75 # additional singleton upper bound in seam.cpp
    print('Bounds',sorted(bounds.items()),'at least 130',sorted(good.items()))
    assert top==bounds
    assert all(ties[t]==achieved[t,top[t]] for t in range(2,9))
    ties[1]=1 # seam.cpp checks the sole singleton that can attain 75
    print('Optimal layer counts',sorted(ties.items()))
    assert [ties[t]for t in range(1,9)]==[1,1,6,2,8,1,2,1]
if __name__=='__main__':main()
