from collection import *
from functools import lru_cache
W=[[(9,-5),(11,-5),(11,-7)],[(7,5),(9,5),(9,7)]]
def options(j,h):
    return [0]+([1]if j<2 and h in (1,3)else[])+([2,4,6]if j<3 and h==3 else[])
def new_sites(s,m):
    return {v for a,v in enumerate(W[s])if m>>a&1}
def later(s,j,h,m,k):
    if not m:return
    r,sg=16-s*2,2*s-1
    if m==1:
        x={(10,4):0,(10,6):2,(8,4):1,(8,6):0,(6,4):int(h==3),(6,6):0,(6,8):3,(4,4):int(h!=3),(4,6):2,(4,8):0}
    else:
        x={(8,4):0,(8,6):2,(6,4):1,(6,6):1,(4,4):0,(4,6):0,(4,8):0}
        if s==1 and j==0:x[10,4]=1
    for (a,b),c in x.items():k[r-a,sg*b]=c
def codes():
    return [(j,a,m)for j in range(4)for a,(h,_)in enumerate(pairs)for m in options(j,h)]
picks=family()
@lru_cache(None)
def part(s,j,a,m,n):
    idx=(0,j,n,0)if s else(j,0,0,n)
    p,t=picks[idx]
    k=getk(bfs(p))
    h,b=pairs[a]
    add=inc(s,0,h)|inc(s,1,b)
    k.update(dict.fromkeys(add,9))
    later(s,j,h,m,k)
    drops=new_sites(s,6-m)if m in (2,4)else set()
    z=make(k)-drops
    ss=lambda p:frozenset(v for v in p if v[1]*(2*s-1)>0)
    target=ss(t-excluded(add))|new_sites(s,m)
    return ss(z),target
line={(i,0)for i in range(2,16,2)}
def both(a,b):
    p,t=part(0,*a)
    q,u=part(1,*b)
    return p|q|line,t|u
def test():
    print(len(codes()))
    for s in range(2):
     for j,a,m in codes():
      for n in range(3-s):
        A=[(0,0,0,0)]*2;A[s]=(j,a,m,n)
        p,t=both(*A)
        try:ds=bfs(p)
        except AssertionError:print('bfs error',s,j,a,m,n);continue
        q={v for v in ds if ds[v]==37}
        if q!=t:print('diff',s,j,a,m,n,'missing',sorted(t-q),'plus', sorted(q-t))
if __name__=='__main__':test()
