"""Independent enumeration of small corner, relay and patch problems."""
from chain import *
import random
rng=random.Random(24683)
def internal():
    return rng.choice([[0,1],[0,2],[0,6],[0,5],[0,3],[0,1,2]])
def bit(choices):
    return sum(1<<v for v in choices)
def check(exe,mode):
    h,w=3,3
    if mode=='turn':h,w=4,2
    if mode=='pocket':w=2
    R=range(h)
    low=rng.randint(0,4) if mode!='pocket' else -100
    m=w-1
    flags={};dom={};initial=[(0,0)]
    for i in R:
        for j in range(w):dom[i,j]=internal()
    # For each mode all faces are between two consecutive columns, with
    # empty padding at any open end. The entering and leaving edges differ.
    I=range(h+1)
    J=range(w+1)
    incoming=[]
    if mode=='turn':
        I=range(1,h+1)
        incoming=[(0,j)for j in range(m)]
        for j in range(w):dom[0,j]=[0,1,2] if j<m else [0]
        for i in R:dom[i,w]=[0,1] if i else [0]
        output=[(i,w)for i in reversed(R)]
    else:
        initial=[]
        for _ in range(5):
            init=[rng.choice([0,1,2,9,10])for i in R]
            if mode=='relay':init[-1]=0
            initial.append((sum(d<<4*i for i,d in enumerate(init)),rng.randint(0,3)))
        if mode=='relay':
            I=range(h)
            for j in range(w):dom[h-1,j]=[0,1,2] if j else [0]
            output=[(h-1,j)for j in range(w-1,0,-1)]
        else:
            J=range(w)
            output=[(i,w-1)for i in R]
    for j in J:
        for i in I:flags[i,j]=int(rng.random()<.83)
    allowed=set(output+incoming)
    if mode=='pocket':
        raw=[h,w,len(initial)]+[v for e in initial for v in e]
        for j in J:raw.extend([bit(dom[i,j])for i in R]+[flags[i,j]for i in I])
    else:
        raw=[h,w,low,h-2]+[bit(dom[i,j])for j in range(w+int(mode=='turn'))for i in R]
        raw+=[flags.get((i,j),0 if mode=='turn'else -1)for j in J for i in range(h+1)]
        if mode=='turn':
            pay=[rng.randrange(5)for _ in range(5)]
            raw+=[31]*h+[1,1]+[u for x in pay for u in [0,x]]
        else:raw+=[31]*w+[len(initial)]+[v for e in initial for v in e]
    truth={}
    count=0
    groups=[[(i+a,j+b)for a,b in product([-1,0],repeat=2)]for (i,j),use in flags.items()if use]
    for state,val in initial:
        seed={(i,-1):(state>>(i*4))&15 for i in R}
        for row in product(*dom.values()):
            count+=1
            d=dict(zip(dom,row))
            d.update(seed)
            need={p for p,v in d.items()if 0<v<6}
            score=val
            for group in groups:
                vals={d.get(p,0)&7 for p in group}-{0}
                if vals=={1}:score+=1
                if vals and max(vals)==min(vals)+1:
                    need.difference_update(p for p in group if d.get(p,0)==min(vals))
            if not need<=allowed:continue
            def digit(p):return d[p]+2*int(d[p]!=0 and p not in need)
            if mode=='turn':score+=pay[digit(incoming[0])]
            if score<low:continue
            if mode=='pocket':
                k=sum((d[p]+8*int(0<d[p]<6 and p not in need))<<4*i for i,p in enumerate(output))
            else:k=''.join(str(digit(p))for p in output)
            truth[k]=max(truth.get(k,-1),score)
    if mode=='pocket':
        s=subprocess.check_output([exe[mode]],input=' '.join(map(str,raw))+'\n',text=True,stderr=subprocess.DEVNULL)
        got={int(i):int(j)for i,j in map(str.split,s.splitlines())}
    else:
        A=Words(exe[mode],raw)
        got={s:k for k in sorted(A.roots)for s in words(A,k)}
    assert got==truth,(mode,raw,truth,got)
    return count,len(got)
def test():
    with tempfile.TemporaryDirectory()as tmp:
        exe=compile_all(tmp)
        for mode in ['turn','relay','pocket']:
            cases=[check(exe,mode)for _ in range(28)]
            print('Direct',mode,len(cases),sum(v for v,n in cases),sum(n for v,n in cases),flush=True)
        T=pack(pocket(exe,[(0,0)]))
        g=instance(7,62,[31]*13)
        ext=[10,14,62,4]+[1,1]+[3]*8+g[4:134]+[0]*10+[-1]+g[134:]+[31]
        A=Words(exe['words'],ext)
        B=Words(exe['fold'],fold(62,T,[31]*14))
        @lru_cache(None)
        def same(x,y):
            if x<2 or y<2:return x==y
            return all(same(i,j)for i,j in zip(A.arcs[x],B.arcs[y]))
        assert A.count==B.count and all(same(t,B.roots[k])for k,t in A.roots.items())
        print('Direct and folded tile agree on all words',A.count)
if __name__=='__main__':test()
