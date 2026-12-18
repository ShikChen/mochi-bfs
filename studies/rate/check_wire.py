"""Independent BFS checks of compact constructions and arithmetic checks at large scales."""
from random import Random
from wire import edge, trace, verify, plan, connect, demo
from pathlib import Path
from subprocess import check_output
import sys

def boxes(exe):
    for n in range(1,9):
        vals=list(map(int, check_output([exe,str(n)]).split()))
        assert len(vals)==2+n*n
        assert vals[:2]==[n,[0,1,2,5,8,12,16,20,25][n]]
        q={(i,j):v for p,v in enumerate(vals[2:]) if v>=0 for i,j in [divmod(p,n)]}
        assert len({(i+j+t)%2 for (i,j),t in q.items()})==1
        assert sum(v==0 for v in q.values())==vals[1]
        for (i,j),t in q.items():
            near=[q[u] for u in [(i-1,j),(i+1,j),(i,j-1),(i,j+1)] if u in q]
            assert all(abs(v-t)==1 for v in near)
            assert min(i,j,n-1-i,n-1-j)==0 or t+1 in near
        if n>=3:
            R,D,_,z=connect(n,q,depth=55)
            print('relaxed',n,'retained',len(z),'round',D+1)
    print('verified all box certificates')


def tests():
    rng=Random(31415927)
    cells=0
    for it in range(140):
        n=rng.randrange(12,65)
        m=rng.randrange(1,12)
        a=[[] for _ in range(4)]
        for j in range(m):
            for _ in range(200):
                s=rng.randrange(4)
                x=rng.randrange(1,n-1)
                if all(abs(x-u)>=2 for u,t in a[s]):
                    break
            else:
                raise AssertionError
            v=rng.randrange(5*n)
            a[s].append((x,v+(sum(edge(n,s,x,0))+it+v)%2))
        for row in a:
            row.sort()
        R,D,g=trace(n,a,unit=rng.randint(1,n),depth=72)
        verify(n,a,R,D,g)
        cells+=len(g)
    print('checked 140 compact exterior trees,',cells,'vertices')
    # Adjacent boundary exits with different ages. Only the local maximum gets a wire.
    q={(i,2):2-i for i in range(3)}
    q.update({(i,3):3-i for i in range(4)})
    _,_,_,z=connect(8,q,depth=60)
    assert len(z)==2
    R,D,g,z=connect(*demo(),unit=3,depth=40)
    assert len(z)==9 and D==1958
    print('checked adjacent exits and four-sided example')
    # Stress-test very large coordinates.
    # Compute every delay and check parity, space and capacity, without rasterizing.
    for it in range(600):
        n=10**14+rng.randrange(100)
        a=[[] for _ in range(4)]
        for i in range(rng.randrange(1,32)):
            s=rng.randrange(4)
            x=1+2*i if it%2 else n-2-2*i
            t=rng.randrange(1,10**4)*n+rng.randrange(n)
            a[s].append((x,t+(sum(edge(n,s,x,0))+it+t)%2))
        for row in a:
            row.sort()
        R,D,h,cmds=plan(n,a,theorem=True)
        assert R==4*sum(map(len,a))+h+6 and R*3<=n
        for s,kind,x,y,X,Y in cmds:
            if kind=='coil':
                assert abs(x-X)%4==0 and 0<=Y<=h*(abs(x-X)//4)
    print('checked 600 sparse plans without expanding their paths')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Keep assertions enabled.')
    tests()
    if len(sys.argv)>1:
        boxes(str(Path(sys.argv[1]).resolve()))
