"""Test both directions of port motion with an independent BFS of the drawn cells."""
from wire import edge, plan, verify, trace, connect
from random import Random

def main():
    rng=Random(248134)
    cnt=0
    left=right=0
    for it in range(36):
        n=rng.randrange(2600,5250)
        a=[[] for _ in range(4)]
        m=rng.randrange(2,n//380)
        for i in range(m):
            s=0 if not it%3 else rng.randrange(4)
            x=[1+2*i,n-2-2*i][i%2] if it%4 else rng.randint(1,n-2)
            while any(abs(x-X)<2 for X,_ in a[s]):
                x=rng.randint(1,n-2)
            t=rng.randrange(0,n//4)
            a[s].append((x,t+(sum(edge(n,s,x,0))+it+t)%2))
        for b in a:
            b.sort()
        E=(m+1)*n+sum(t for b in a for _,t in b)
        assert 256*E<=n*n
        R,D,h,cmds=plan(n,a,theorem=True)
        assert R*n<=70*E and R*3<=n
        for side,k,x,y,X,Y in cmds:
            if k=='line' and y==Y and 0<y<=2*m:
                left+=X<x
                right+=X>x
        _,_,g=trace(n,a,theorem=True)
        assert len(verify(n,a,R,D,g))==len(g)
        cnt+=len(g)
    assert left and right
    print('36 full checks', cnt, 'vertices, left',left,'right',right)
    n=4096
    inside={}
    for s in range(4):
        for x in [1,n-2]:
            t=10+(sum(edge(n,s,x,0))%2)
            # A shorter outlet at a neighboring corner could clash. Move
            # the runs away from each corner before constructing the core.
            u=x+16 if x==1 else x-16
            for d in range(t+1):
                inside[edge(n,s,u,-d)]=t-d
    R,D,g,z=connect(n,inside,theorem=True)
    assert len(z)==8
    print('interior',n,'extended', n+2*R,'D',D,'cells',len(g), 'targets',len(z))
if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Keep assertions enabled.')
    main()
