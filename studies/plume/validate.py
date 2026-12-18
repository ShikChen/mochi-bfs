from tally import *
import base64,struct
origin=(0,0)
points=[v for row in coords() for v in row]
allpoints=[origin]+points
ids={v:i for i,v in enumerate(allpoints)}
xy={((i+j)//2,(i-j)//2):k for (i,j),k in ids.items()}
adj=[tuple(xy[t]for t in ((x-1,y),(x+1,y),(x,y-1),(x,y+1))if t in xy)for x,y in xy]

special={(25,-3),(27,-3),(27,-1)}
def decode(b):
    z=int.from_bytes(base64.b64decode(b,validate=True),'little')
    assert not z>>len(points)
    return {v for i,v in enumerate(points)if z>>i&1}
def test(p,i,j):
    assert {v for v in p if v[0]<=2 and v[1]<=2}=={(1,-1),(2,0)}
    d=[-1]*len(allpoints)
    for t in p:d[ids[t]]=100
    d[0]=0;q=[0]
    for v in q:
        for t in adj[v]:
            if d[t]==100:d[t]=d[v]+1;q.append(t)
    assert len(q)==len(p)+1 and d[q[-1]]==37
    def layer(r):return {allpoints[t]for t in q if d[t]==r}
    assert layer(18)=={(16,-4),(14,4)} and all(0<d[ids[t]]<18 for t in trunk-layer(18))
    assert layer(20)==prior|added(i,j)
    assert all(d[ids[t]]==t[0] for t in line)
    return layer(37),d
db=json.loads(Path('boards.json').read_text())
pool=[decode(x) for x in db['pool']]
def halfcheck():
    data=db['singles']
    pred=[Counter(),Counter()]
    n=0
    for s in (0,1):
        sg=2*s-1
        other={v for v in base if v[1]*sg<=0}
        for a in range(12):
            batch=data[f'{s}-{a}']
            t=cand(s,a);readside.cache_clear()
            assert len(batch)==len(t)
            for k,b in zip(t,batch):
                p=pool[b]
                assert all(v[1]*sg>0 for v in p)
                hits,d=test(p|other,0 if s else a,a if s else 0)
                assert k==mask({v for v in hits if v[1]*sg>0})
                assert mask(special)&k!=mask(special)
                pred[s][deficit(s,a,k),frozenset(v for v in line if any(t in p and d[ids[t]]==v[0]-1 for t in near(*v)))]+=1
                n+=1
    print('predecessor sets',[len(x)for x in pred],flush=True)
    for (g,a),(h,b) in product(*pred):
        if g+h>2:continue
        assert a|b==line
    assert n==2961
    print('BFS verified',n,'half templates')
def jointcheck():
    data=db['both']
    n=0;stats=Counter();allkeys={}
    for i,j in product(range(12),repeat=2):
        z=seam(i,j)
        assert bool(z)==bool(pairs[j][1]&1)
        if not z:continue
        t=maxima([z])
        batch=list(struct.iter_unpack('<HHH',base64.b64decode(data[f'{i}-{j}'],validate=True)))
        assert len(batch)==len(t)
        allkeys[f'{i}-{j}']=t
        for k,b in zip(t,batch):
            p=set.union(*(pool[idx]for idx in b));hits,d=test(p,i,j)
            assert k==mask(hits) and special<=hits
            middle=tuple(sorted(v[0]for v in p if v[1]==0 and v[0]>14))
            assert middle in [(22,28),(22,26),(24,28)]
            assert all(d[ids[v,0]]==36 for v in middle)
            stats[middle]+=1;n+=1
    assert data.keys()==allkeys.keys()
    Path('joint.json').write_text(json.dumps(allkeys))
    assert n==8944
    print('BFS verified',n,'central templates',stats)
if __name__=='__main__':halfcheck();jointcheck()
