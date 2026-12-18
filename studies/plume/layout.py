from collection import *
import sys
def job(s,a,budget,mode):
    sg=2*s-1
    strip=lambda w:{(i,j)for i,j in w if j*sg>=0}
    add=added(a,0) if s==0 else added(0,a)
    targets=strip(U)-excluded(add)
    G={p:near(*p) for p in strip(set().union(*map(set,coords()))) if p[0]%2 and (p[0]>1 or p[1]>2) and not near(*p)&trunk}
    assert targets<=G.keys()
    def kind(v):
        if v not in targets:return 0
        return next((i+1 for i,t in enumerate((small[s],tip,bottom))if v in t),4)
    from prune import grid
    K=grid(s,a,budget)
    def order(v):
        i,j=v
        x=(i+1)//2;y=(abs(j)+1)//2
        if x<=8-s:return 0,x,y
        if x<=mode and y>=4:return 1,x,-y
        return 2,-y,x
    print(s,a,budget)
    print(*(K.get((i,sg*j),1) for i in range(2,30,2) for j in range(0,20,2)))
    print(len(G))
    for v in sorted(G,key=order):print((v[0]+1)//2,(abs(v[1])+1)//2,kind(v))
if __name__=='__main__':job(*map(int,sys.argv[1:]))
