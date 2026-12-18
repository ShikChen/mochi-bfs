"""Integer grid trees for the strip theorem and the sharp deletion bound.
Coordinates of a top strip are (x, outward distance). General test routines
convert them to (row, column) before joining the rest of the square.
"""
from wire import trace, verify, bfs, near, variation
from random import Random


def segment(g,x,y,X,Y):
    assert x==X or y==Y
    for u in range(min(x,X),max(x,X)+1):
        for v in range(min(y,Y),max(y,Y)+1):
            g.add((u,v))


def tree(ports):
    """Input is an ordered, nonempty list of (column, time) pairs."""
    assert ports and len({(x+a)%2 for x,a in ports})==1
    for (x,a),(y,b) in zip(ports,ports[1:]):
        assert y-x>=max(2,abs(a-b))
    g=set()
    H=2*(len(ports)-1).bit_length()+2
    def join(l,r,h):
        x,a=ports[l]
        y,b=ports[r]
        c=(x+y+b-a)//2
        w=(a+b+y-x)//2
        if l==r:
            segment(g,x,0,x,h)
        else:
            m=(l+r)//2
            left,L=join(l,m,h-2)
            right,R=join(m+1,r,h-2)
            assert left<=c<=right and left+2<=right
            assert w==L+c-left==R+right-c
            segment(g,left,h-2,left,h)
            segment(g,right,h-2,right,h)
            segment(g,left,h,right,h)
        return c,w
    x,w=join(0,len(ports)-1,H-2)
    segment(g,x,H-2,x,H)
    return g,(x,H),w+H


def timing(m,hard):
    assert m%4==0 and m>=4
    return [2,6]*(m//4)+[4]*(m//2) if hard else [2,4,6,4]*(m//4)


def adjust(ports,skip,ceiling):
    """Make output times equal to ceiling or ceiling+1, plus common overhead."""
    gap=ceiling-min(t for x,t in ports)
    assert gap>=0 and all(t<=ceiling for x,t in ports)
    run=cap=0
    for i in range(len(ports)):
        run=0 if i in skip else run+1
        cap=max(cap,run)
    pitch=2*gap+6
    J=pitch*cap+2
    g=set()
    j=0
    nxt=[]
    for i,(x,t) in enumerate(ports):
        if i in skip:
            j=0
            continue
        goal=ceiling+(ceiling-t)%2
        nxt.append((x-2,goal+J+2))
        assert j<cap
        y=pitch*j+2
        segment(g,x,0,x,y)
        for _ in range((goal-t)//2):
            segment(g,x,y,x-1,y)
            segment(g,x-1,y,x-1,y+2)
            segment(g,x-1,y+2,x,y+2)
            segment(g,x,y+2,x,y+4)
            y+=4
        segment(g,x,y,x-2,y)
        segment(g,x-2,y,x-2,J)
        j+=1
    top,(X,H),time=tree(nxt)
    g.update((x,y+J) for x,y in top)
    return g,(X,H+J),time,[p for i,p in enumerate(ports) if i not in skip]


def strip(m,hard,lost=0):
    a=timing(m,hard)
    assert 0<=lost<=m//4
    # Each sacrificed contact leaves room for the next run to start.
    skip={i*m//(lost+1) for i in range(1,lost+1)}
    assert len(skip)==lost
    points=[(2*i+2,t) for i,t in enumerate(a) if i not in skip]
    if not hard:
        g,root,T=tree(points)
        return g,root,T,points
    return adjust([(2*i+2,t) for i,t in enumerate(a)],skip,6)

def check(g,root,T,ports):
    d=bfs(g,root)
    assert {(x,y)for x,y in g if y==0}=={(x,0)for x,t in ports}
    assert all(y>=0 and y<=root[1] for x,y in g)
    assert sum(w in g for v in g for w in near(v))==2*(len(g)-1)
    assert all(d[x,0]+a==T for x,a in ports)
    assert [v for v in g if v[1]==root[1]]==[root]


def square_test(m,hard,lost):
    # Use one monotone path in the bottom seed in this finite test.
    # The theorem instead takes all targets at the same distance in
    # an optimal corner seed. This changes no exterior wire or port time.
    k=1024*m
    u=k-12
    g,(X,H),T,points=strip(m,hard,lost)
    K=k+2*H
    bottom=K-1-(H+1)
    p=[[(X+H,T)],[],[(bottom,2*u+H)],[]]
    P,D,ext=trace(K,p)
    verify(K,p,P,D,ext)
    ext.update((H-y,H+x) for x,y in g)
    for x,a in points:
        segment(ext,H,H+x,H+a,H+x)
    segment(ext,K-1,H+1,H+k-3,H+1)
    segment(ext,H+k-3,H+1,H+k-3,H+u)
    segment(ext,H+k-3,H+u,H+10,H+u)
    dist=bfs(ext,(-P,-P))
    assert dist[H+10,H+u]==D
    assert all(dist[H+t,H+x]==D for x,t in points)
    assert sum(w in ext for v in ext for w in near(v))==2*(len(ext)-1)
    print('k',k,'alternating',hard,'lost',lost,'tree vertices',len(ext),
          'specified hits',len(points)+1,'distance',D)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Please enable assertions.')
    rng=Random(202712)
    for case in range(500):
        x,t=2,1000
        p=[(x,t)]
        for i in range(rng.randrange(40)):
            r=rng.randrange(2,12)
            x+=r
            t+=rng.randrange(-r,r+1,2)
            p.append((x,t))
        check(*tree(p),p)
    print('500 bounded-difference trees passed')
    for case in range(100):
        p=[]
        x=1
        for i in range(rng.randrange(1,18)):
            t=rng.randrange(9)+100000
            p.append((x,t+(t+x)%2))
            x+=rng.randrange(2,8)
        length=rng.randrange(2,7)
        w=[rng.randrange(1,1000)for item in p]
        lost=min(range(length),key=lambda j:sum(w[j::length]))
        assert length*sum(w[lost::length])<=sum(w)
        skip=set(range(lost,len(p),length))
        check(*adjust(p,skip,max(t for x,t in p)+rng.randrange(5)))
    print('100 delay tests passed')
    count=0
    for m in range(4,69,4):
        A,B=timing(m,False),timing(m,True)
        t=2*(1024*m-12)
        assert sorted(A)==sorted(B)
        assert variation(A+[t])==variation(B+[t])
        for lost in range(m//4+1):
            for hard in (False,True):
                check(*strip(m,hard,lost))
                count+=1
    print(count,'strip tests passed')
    for m in (4,8,16):
        square_test(m,False,0)
        square_test(m,True,0)
        square_test(m,True,m//4)
