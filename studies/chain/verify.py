"""Integer upper bounds, including both directions of supply at the gate."""
from tiles import *
from itertools import combinations

def square(x,y,r):
    return set(product(range(x-r,x+r),range(y-r,y+r)))

def exit_bound(n,corner):
    blocked=square(0,0,1)
    nb=[(x,y)for x,y in product(range(-1,2),repeat=2)if x==-1 or (corner and y==-1)]
    def nonempty(A):
        for size in range(1,len(A)+1):
            yield from combinations(A,size)
    def cover(A,r):return set().union(*(square(*u,r)for u in A))
    best=0
    for P in nonempty(nb):
        if n==2: best=max(best,len(cover(P,1)-blocked))
        if n==3: best=max(best,len(cover(P,2)-blocked-cover(P,1)))
        if n==4:
            X={(x+i,y+j) for x,y in P for i,j in product(range(-1,2),repeat=2)}-{(0,0),*P}
            for Q in nonempty(X):
                best=max(best,len(cover(Q,2)-blocked-cover(P,1)-cover(Q,1)))
    return best

def compile_solver(tmp):
    exe=Path(tmp).resolve()/'scan'
    subprocess.run(['g++','-O3','-march=native','-std=c++17','scan.cpp','-o',exe],check=True)
    return exe

def solve(exe,g,scale):
    x=g[:4]+[scale]+g[4:]
    return tuple(map(int,subprocess.check_output([exe],input=' '.join(map(str,x))+'\n',text=True).split()))

def bonus(n):
    return {5:18,15:14}.get(n,0)

def score_pair(T,a,b,j,r,s):
    A,U=T[a,j,s]
    B,V=T[b,r,s]
    return U+B,A+V

def audit(exe):
    assert [exit_bound(r,False)for r in [2,3,4]]==[6,14,26]
    assert [exit_bound(r,True)for r in [2,3]]==[9,19]
    for ix,(n,B)in enumerate(keys):
        g,_=data(n,B)
        h,w=g[:2]
        for j in range(w):
            for i in range(h):
                edge=(i in (0,h-1))+(j in (0,w-1))
                if edge:assert g[4+h*j+i].bit_length()-1<=5-edge
        g[2]=46*caps[ix]+bonus(n)
        ans,_,p,t,m=solve(exe,g,46)
        print('Closed',ix,n,caps[ix],g[2],ans,p,t,m,flush=True)
        assert ans==g[2]
    T={}
    for ix,y,s in tasks():
        g=wing(ix,y,s)
        a,b,p,t,m=solve(exe,g,1)
        print('Gate',ix,y,s,a,b,p,t,m,flush=True)
        T[ix,y,s]=a,b
    assert len(T)==148
    for (a,b),J in sorted(rows().items()):
        c=caps[a]+caps[b]
        for j,r in sorted(J):
            u,v=score_pair(T,a,b,j,r,1)
            x,y=score_pair(T,a,b,j,r,2)
            assert max(x,y)<=c
            assert max(u,v)<=c+1
            print('Pair',a,b,j,r,c,u,v,x,y)
    return T

if __name__=='__main__':
    validate()
    with tempfile.TemporaryDirectory()as tmp:
        T=audit(compile_solver(tmp))
    from replay import check
    check(T)
    print('All bounds and constructions verified.')
