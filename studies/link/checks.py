"""Exact checks for exterior trees and two ways of ordering the same port times."""
from wire import edge, trace, verify, plan, budget, variation, bfs, near
from random import Random
from amplify import square
from fractions import Fraction

def wiring():
    rg=Random(20142027)
    ct=0
    for t in range(8):
        k=8192
        p=[[] for _ in range(4)]
        for i in range(6):
            d=rg.randrange(4)
            x=2*i+1 if t%2 else k-2-2*i
            a=10**9+rg.randrange(k*(5 if t<4 else 1))
            a+=(sum(edge(k,d,x,0))+t-a)%2
            p[d].append((x,a))
        for row in p:row.sort()
        P,D,g=trace(k,p)
        verify(k,p,P,D,g)
        V=variation([z for row in p for x,z in row])
        assert 2*(len(g)-1-sum(map(len,p)))>=V
        ct+=len(g)
    print('BFS checked',8,'exterior trees, total vertices',ct)
    for t in range(600):
        k=10**12+rg.randrange(1000)
        p=[[] for _ in range(4)]
        for i in range(rg.randrange(1,50)):
            d=rg.randrange(4)
            x=k-2-2*i if t%2 else 2*i+1
            a=10**21+rg.randrange(1+10**4*(t%3))*k+rg.randrange(k)
            a+=(sum(edge(k,d,x,0))+t-a)%2
            p[d].append((x,a))
        for row in p:row.sort()
        P,D,h,commands=plan(k,p)
        for s,kind,x,y,X,Y in commands:
            if kind=='coil':
                assert abs(x-X)%4==0 and 0<=Y<=h*(abs(x-X)//4)
    print('600 arithmetic plans checked')

def module(b,mode,j,i):
    s=b*b
    tile,d=square(['#'],s.bit_length()-4)
    assert len(tile)==3*s//4 and d==3*s//2-6
    base={(x,y)for y,r in enumerate(tile)for x,c in enumerate(r)if c=='#'}
    dist=bfs(base,(0,0))
    u,v=16*s*j,16*s*i
    g={(u+8*s+x,v+4*s+y)for (x,y),t in dist.items() if t<=d}
    f={(u+8*s+x,v+4*s+y)for (x,y),t in dist.items() if t==d}
    assert len(f)==s*s//64
    x0=u+2*s-2*i
    a=s*s+(j%2 if mode==0 else i%2)*s*s//4
    delta=a-(d+4*s+2*s+2*i+v+4*s)
    assert 0<=delta<=2*s*s and delta%2==0
    h=delta//2
    x=u+4*s
    y=v+4*s
    g.update((x0,w)for w in range(y))
    g.update((w,y)for w in range(x0,x))
    for _ in range(s):
        z=min(s,h)
        h-=z
        for w in range(z+1):
            g.add((x,y+w));g.add((x+2,y+w))
        g.add((x+1,y+z));g.add((x+3,y))
        x+=4
    assert not h
    return (x0,0),a,g,f

def order_test():
    # At b=16 sample the first three rows. The proof for all rows uses b>=128.
    b=16
    s=b*b
    for mode in (0,1):
        previous=set()
        for j,i in [(0,0),(0,1),(0,2),(1,0),(1,1)]:
            port,a,g,f=module(b,mode,j,i)
            assert not previous.intersection(g)
            assert all(w not in previous for v in g for w in near(v))
            dist=bfs(g,port)
            assert all(dist[v]==a for v in f)
            assert [v for v in g if min(*v,16*s*b-1-v[0],16*s*b-1-v[1])==0]==[port]
            previous=g
    print('10 module BFS checks passed')
    for b in (128,256,512,1024):
        s=b*b;k=16*s*b;m=b*b
        delta=s*s//4
        E=[]
        for runs in (b,1):
            V=(m//runs)*delta
            upper=(2*m+1)*k+Fraction(V,4)
            assert 256*upper<=k*k
            assert V//2-m+1>0
            E.append((Fraction(V,2*k*k),Fraction(upper,k*k)))
        print('b',b,'grouped and alternating V/(2k^2), budget/k^2',E)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Please enable assertions.')
    wiring()
    order_test()
