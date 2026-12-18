"""Read the necessary centre-line pair by observing only the last layer."""
from tally import *

triple=mask({(25,-3),(27,-3),(27,-1)})
a,b,c,d,e,f=map(bit.get,[(29,-1),(25,-3),(27,-1),(27,-3),(23,1),(27,1)])
pairs36=[(),(22,26),(22,28),(24,28)]
def tag(x):
    if x&triple!=triple:return 0
    return 1 if x&f else 3 if x&e else 2
def decision(x):
    if x&a:
        return 0 if not x&d else 3 if x&e else 2
    return 1 if x&b and x&c else 0

def required():
    # Recheck the precise mandatory pair on every compatible nonempty
    # seam, including arbitrary deletions of new last-layer centres.
    census=Counter()
    for i,j in product(range(12),repeat=2):
        L=view(0,i);R=view(1,j)
        for label,(p,k,_),(q,t,_) in match(i,j):
            if not any(label):continue
            pair=tuple(18+2*m for m,n in enumerate(label) if n)
            assert (p,q)==((-1,3)if pair==(22,26)else(-2,4))
            code=pairs36.index(pair)
            assert code>0
            for x,y in product(L(k),R(t)):
                z=x|y
                assert tag(z)==code and (triple|e|f)&~old==0
    # validate.py checks that ordinary maximal sets miss a triple member.
    readside.cache_clear()
    J=data()
    for w in J.values():census.update(tag(x)for x in w)
    assert census=={1:6084,2:6084,3:9204}
    print('Necessary pairs',census)
    return [min(x for x in J[0,4] if tag(x)==u)for u in (1,2,3)]

# ZDD of all final-layer sets, from index.cpp.
nodes=[None,None]
for line in Path('nodes').read_text().splitlines():
    k,i,j=map(int,line.split())
    if not k:
        root=i
        break
    nodes.append((1<<(k-1),i,j))

@lru_cache(None)
def projection(t):
    """All pairs (true type, answer bits on t)."""
    keep=t|triple|e|f
    result=set()
    seen=set()
    def visit(k,x):
        if not k or (k,x)in seen:return
        if k==1:
            result.add((tag(x),x&t))
            return
        seen.add((k,x))
        r,i,j=nodes[k]
        visit(i,x)
        visit(j,x|(r&keep))
    visit(root,0)
    seen.clear()
    return result

def separates(t,binary):
    v=projection(t)
    return len({(bool(u)if binary else u,x)for u,x in v})==len({x for u,x in v})

def differences(v):
    """Nearby counterexamples suffice to give necessary conditions.
    Every candidate left over is tested on the entire ZDD."""
    def walk(h,x):
        if not h:return
        if h==1:
            if (x^v).bit_count()<=4 and tag(x)!=tag(v):yield (x^v,tag(x))
            return
        p,i,j=nodes[h]
        if ((x^v)&-p).bit_count()<=4:yield from walk(i,x)
        if ((x^v^p)&-p).bit_count()<=4:yield from walk(j,x|p)
    return set(walk(root,0))

def hits(required,n):
    """All sets of <= n queries hitting each difference, stopping as
    soon as all differences are hit. A larger set can extend such a hit."""
    ls=[]
    for x in sorted(required,key=int.bit_count):
        if not any(x&y==y for y in ls):ls.append(x)
    def dfs(left,y):
        if not left:yield y
        elif y.bit_count()<n:
            x=left[0]
            while x:
                p=x&-x;x-=p
                yield from dfs([i for i in left if not i&p],y|p)
    return set(dfs(ls,0))

def positions(t):return sorted(cells(t))
if __name__=='__main__':
    refs=required()
    assert all(decision(x)==u for u,x in projection(a|b|c|d|e))
    family=[differences(z)for z in refs]
    # Any 2-query procedure, even adaptive, follows one fixed path on
    # the first reference. Its probes would have to hit each difference
    # between it and a type-0 board. The only candidate fails.
    assert hits({x for x,u in family[0] if u==0},2)=={b|c}
    assert (0,b|c)in projection(b|c)
    fixed=hits({x for w in family for x,u in w},4)
    print('Fixed candidates',list(map(positions,fixed)))
    assert all(x.bit_count()==4 for x in fixed)
    best={x for x in fixed if separates(x,False)}
    assert best=={b|c|e|f,mask({(23,1),(23,3),(25,1),(27,1)})}
    assert all(sum(1 for p in [(23,1),(23,3),(25,1),(27,1)] if x&bit[p])>=2 for u,x in projection(mask({(23,1),(23,3),(25,1),(27,1)})) if u==0)
    for t in best:
        print('Exact fixed probes',positions(t),sorted((i,positions(x))for i,x in projection(t) if i))
    h=hits({x for w in family for x,u in w if u==0},3)
    for x in h.copy():
        assert 2<=x.bit_count()<=3
        if x.bit_count()==2:
            h.update(x|p for p in bit.values())
    ok=[positions(t)for t in h if separates(t,True)]
    assert sorted(ok)==sorted(positions(b|c|bit[t])for t in
       [(23,3),(25,1),(27,-3),(29,-7),(29,-5),(29,-3)])
    print('Exact binary probes',sorted(ok))
    # On a reference of each mandatory type, any correct depth-3
    # strategy must end with a set of observations unique to that type.
    allowed=[]
    for v,w in zip(refs,family):
        choices=hits({x for x,u in w},3)
        assert all(x.bit_count()==3 for x in choices)
        allowed.append([k for k in choices if all(u==tag(v)or z!=v&k for u,z in projection(k))])
    def roots(ix,used):
        if not ix:return [0]
        if used.bit_count()==3:return [0] if len(ix)==1 else []
        good=[]
        for p in bit.values():
            if p&used:continue
            new=used|p
            if all(any(t&new==new for t in allowed[i])for i in ix):
                if all(roots([i for i in ix if bool(refs[i]&p)==sign],new) for sign in (False,True)):
                    good.append(p)
        return good
    first=roots([0,1,2],0)
    assert first==[a]
    print('Only optimal first probe',positions(a))
