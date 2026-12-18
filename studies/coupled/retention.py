"""Path optimization for the number of old positions that must leave layer D."""
from deeper import *
from collections import defaultdict

def incidents(n,d):
    w,b,c=seeds[n][0][:3]
    base=w*(b+c)//4
    for i,j in rimlist(n):
        x=d[base+((j+b)//2)*(w//2+1)+i//2]
        p=bonus(n,i//2,(j+b)//2,w//2,(b+c)//2,x)
        if not p and x!=8:continue
        corners=[(s,t) for s,t in neighbours((i,j)) if 0<s<w and -b<t<c]
        prev=frozenset(u for u in corners if u in old(n))
        early=frozenset((s,t)for s,t in corners if d[(t+b-1)//2*(w//2)+(s-1)//2]>=4) if p else frozenset()
        assert early<=prev and len(prev)<=2
        yield prev,early,2*p if p else 4

def curve(n,d,weights=range(2,13)):
    edges=defaultdict(list)
    graph=defaultdict(set)
    base=0
    # Start with half the mandatory penalty on each side.
    # Refund a full penalty whenever this side can break the condition.
    for a,b,r in incidents(n,d):
        base+=r//2
        edges[a].append((b,r))
        for u in a:graph[u].update(a-{u})
    def refund(pair,missing):
        return sum(r for b,r in edges[pair] if pair<=missing or b&missing)
    base-=refund(frozenset(),set())
    counter=Counter({k:base for k in weights})
    sizes=[]
    while graph:
        u=next(u for u in graph if len(graph[u])<=1)
        path=[]
        while True:
            path.append(u)
            s=graph.pop(u)
            if not s:break
            assert len(s)==1
            v=s.pop()
            graph[v].remove(u)
            u=v
        sizes.append(len(path))
        for k in weights:
            best={frozenset():0}
            prev=None
            for x in path:
                new={}
                for gone in (frozenset(),frozenset([x])):
                    now=refund(frozenset([x]),gone)-k*len(gone)
                    new[gone]=now+max(v+(refund(frozenset([prev,x]),z|gone) if prev else 0)for z,v in best.items())
                prev=x
                best=new
            counter[k]-=max(best.values())
    return counter,max(sizes,default=0)

def unmatched(n,d):
    # Match one old corner per incidence of a two-source, no-help face.
    w,b,c=seeds[n][0][:3]
    req=[]
    for i,j in rimlist(n):
        if d[w*(b+c)//4+((j+b)//2)*(w//2+1)+i//2]==8:
            req.append(sorted(u for u in neighbours((i,j)) if u in old(n)))
    owner={}
    def visit(t,seen):
        for x in req[t]:
            if x in seen:continue
            seen.add(x)
            if x not in owner or visit(owner[x],seen):
                owner[x]=t
                return True
        return False
    for i in range(len(req)):visit(i,set())
    assert len(set(owner.values()))==len(owner)
    assert all(x in req[t]for x,t in owner.items())
    return len(req)-len(owner)
