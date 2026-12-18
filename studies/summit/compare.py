"""Dynamic programming without the density cutoff through six binary joins."""
from search import step,leaf,Path
from lower import join,unfold,bfs
from collections import Counter

def base(name):
    return {v[:4]+(v.bits,):(v,A,row) for row in Path(name).read_text().splitlines() for v,A in [leaf(row)]}

def encode(v,A):
    s=''.join(str(int((i,j)in A)) for i in range(1,v.W) for j in range(1-v.B,v.C) if not (i-j)%2)
    return '%d %d %d %0*x'%(v.W,v.B,v.C,(len(s)+3)//4,int(s,2))

def tree(h,k,history,raw):
    if not h:
        v,A,row=raw[k]
        return v,A,Counter([v])
    l,r,p,q=history[h-1][k]
    L,a,c=tree(h-1,l,history,raw)
    R,b,d=tree(h-1,r,history,raw)
    v=join(L,R,p,q)
    A=unfold(L,R,p,q,a,b)
    assert v[:4]+(v.bits,)==k and bfs(*v[:3],A)==v
    return v,A,c+d

def compact(f):
    m={}
    for v,n in f.items():m[v[:4]]=max(m.get(v[:4],(0,)),(n,v))
    return m

if __name__=='__main__':
    raw=[base(n) for n in ['leaves96.txt','only0.txt','only1.txt']]
    f=[{k:v.F for k,(v,_,_) in t.items()}for t in raw]
    history=[[],[],[]]
    target=168,120,124,261
    for h in range(1,7):
        for i,j in enumerate(f):
            f[i],trace=step(j)
            history[i].append(trace)
        best=list(map(compact,f))
        a,b,c=best
        gains=lambda y:sorted(k for k in a.keys()&y.keys() if a[k][0]<y[k][0])
        print('level',h,'counts',*map(len,f),'common gains',gains(b),'other route',len(gains(c)))
        assert gains(b)==([] if h<6 else [target])
    for i,m in enumerate(best):
        n,k=m[target]
        v,A,c=tree(6,k,history[i],raw[i])
        assert n==v.F and sum(c.values())==64
        assert n==4211+(i==1)
        print('64 seeds',i,v,'extra copies',sum(t for u,t in c.items() if u[:4]+(u.bits,) not in raw[0]))
        print([(x[:4],n)for x,n in sorted(c.items())])
        Path('small%d.txt'%i).write_text(encode(v,A)+'\n')
