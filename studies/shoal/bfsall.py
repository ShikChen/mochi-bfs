"""Independently verify all constructed examples in ordinary coordinates."""
from panels import *
def check():
    coords_all=[(0,0)]+[v for row in coords() for v in row]
    ids={v:k for k,v in enumerate(coords_all)}
    xy={((i+j)//2,(i-j)//2):k for k,(i,j)in enumerate(coords_all)}
    adj=[tuple(xy[v] for v in [(i-1,j),(i+1,j),(i,j-1),(i,j+1)]if v in xy) for i,j in xy]
    def nums(cells):return [ids[t]for t in cells]
    def full(s):
        results={}
        for j,a,m in codes():
            for n in range(3-s):
                p,t=part(s,j,a,m,n)
                assert {v for v in p if v[0]<=2 and v[1]<=2}==({(1,-1)}if s==0 else set())
                assert t-U==new_sites(s,m)
                h,b=pairs[a];add=inc(s,0,h)|inc(s,1,b)
                assert len(t&U)==[63,68][s]-len(excluded(add))
                results[j,a,m,n]=nums(p),nums(t),nums(inc(s,0,h)|inc(s,1,b)|{[ (16,-6),(14,6) ][s]})
        assert len({tuple(sorted(w[1])) for w in results.values()})==len(results)
        return results
    sides=full(0),full(1)
    assert list(map(len,sides))==[234,156]
    stem=nums(line)
    trunk18={(16,-4),(14,4)}
    trunk_early=nums(trunk-trunk18)
    fixed=sorted(nums(trunk18))
    hist=Counter();high={};pats=set()
    for ((j,a,m,n),(left,score1,add1)),((k,b,r,t),(right,score2,add2)) in product(sides[0].items(),sides[1].items()):
        data=[-1]*len(ids)
        queue=[0];data[0]=0
        active=left+right+stem
        for u in active:data[u]=100
        for u in queue:
            for v in adj[u]:
                if data[v]==100:data[v]=data[u]+1;queue.append(v)
        assert len(queue)==1+len(active) and data[queue[-1]]==37
        assert all(0<data[z]<18 for z in trunk_early)
        assert sorted(z for z in queue if data[z]==18)==fixed
        assert sorted(z for z in queue if data[z]==20)==sorted(add1+add2)
        assert sorted(z for z in queue if data[z]==37)==sorted(score1+score2)
        f=len(score1)+len(score2)
        hist[f]+=1
        high[a,b]=max(high.get((a,b),0),f)
        pats.add((j,k,t,n,a,b))
    assert len(pats)==13824
    assert sum(hist.values())==36504
    print('Verified 36504 distinct terminal sets by BFS',sorted(hist.items()),flush=True)
    print('Best scores by branch pattern',sorted(Counter(high.values()).items()),flush=True)
if __name__=='__main__':check()
