"""Direct enumeration with neither frontier states nor strip bounds."""
from verify import *
import random
def brute(g,scale):
    h,w,threshold,_=g[:4]
    domains=[[x for x in range(7)if d>>x&1]for d in g[4:4+h*w]]
    cells=[(i,j)for j in range(w)for i in range(h)]
    A=[]
    for k,l in enumerate(g[4+h*w:]):
        if l:
            i,j=k%(h+1),k//(h+1)
            A.append(([t for t,(p,q)in enumerate(cells) if i-1<=p<=i and j-1<=q<=j],l-1))
    best=helped=threshold
    tries=valid=0
    for row in product(*domains):
        need={i for i,x in enumerate(row)if 1<=x<=5}
        score=0
        hit=False
        tries+=1
        for corners,label in A:
            t=({row[x]for x in corners}|{label})-{0}
            if t=={1}:score+=scale
            if t and len(t)==2 and max(t)-min(t)==1:
                v=min(t)
                if v==label:hit=True
                for x in corners:
                    if row[x]==v:need.discard(x)
        if need:continue
        valid+=1
        if scale==46:
            for (i,j),x in zip(cells,row):
                side=(i in (0,h-1))+(j in (0,w-1))
                score+=[{}, {2:6,3:14,4:26},{2:9,3:19}][side].get(x,0)
        best=max(best,score)
        if hit:helped=max(helped,score)
    return (best,helped),tries,valid
def test(exe):
    rng=random.Random(8126)
    cases=count=feasible=hit=0
    for z in range(150):
        scale=1 if z%3 else 46
        h,w=3+rng.randrange(3),4+rng.randrange(2)
        slots=[1]*(h*w)
        for t in rng.sample(range(h*w),8):
            i,j=t%h,t//h
            side=(i in (0,h-1))+(j in (0,w-1))
            top=5-side if scale==46 and side else 6
            slots[t]=1+sum(1<<v for v in rng.sample(range(1,top+1),rng.choice([1,1,2])))
        gate=rng.randrange(w)
        q=1+z%2
        if scale==1:
            if z%4!=1:
                # A zigzag with labels q+1 through 6 ending at an accepted source.
                gate=0
                path=[(h-1,0),(h-2,0),(h-2,1),(h-2,2),(h-1,2)]
                for t,(i,j) in enumerate(path[:6-q]):slots[h*j+i]=1|(1<<(q+t+1))
            else:
                slots[h-1+h*gate]|=1<<(q+1)
        faces=[1+q if scale==1 and i==h and gate<=j<=gate+1 else int(rng.random()>.15 or scale==1 and z%4!=1)
              for j in range(w+1)for i in range(h+1)]
        g=[h,w,-1,h//2]+slots+faces
        ans,n,v=brute(g,scale)
        assert solve(exe,g,scale)[:2]==ans
        low=ans[0]//2
        g[2]=low
        g[3]=(h-1)//2
        assert solve(exe,g,scale)[:2]==tuple(max(x,low)for x in ans)
        count+=n;feasible+=v;cases+=1;hit+=ans[1]>=0
    print('Direct enumeration passed',cases,count,feasible,hit)
    assert hit>=60
if __name__=='__main__':
    with tempfile.TemporaryDirectory()as tmp:test(compile_solver(tmp))
