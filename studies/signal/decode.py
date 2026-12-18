"""Cross-check the shift coding, one-source wiring, fourfold replication and row clock."""
from cube import thue
from wire import near, connect, demo
from amplify import square, profile
from itertools import product
from fractions import Fraction

def decode(k, columns, marked):
    """Nonempty columns in one k x k patch, encoded as bytes. Use any
    one matching outgoing edge. The input may have extraneous components.
    """
    n=len(next(iter(columns.values())))
    assert n >= 6*k*k+1
    target=bytes(thue(n))
    labels={}
    def boundary(p):
        return min(*p,k-1-p[0],k-1-p[1])==0
    def fwd(p,q):
        return columns[p][1:]==columns[q][:-1]
    for p in columns:
        assert len(columns[p])==n
        assert all(fwd(p,q) or fwd(q,p) for q in near(p) if q in columns)
        assert boundary(p) or any(fwd(p,q) for q in near(p) if q in columns)
    for v in marked:
        assert columns[v]==target
        p=v
        for a in range(k*k):
            if p in labels:
                assert labels[p]==a
                break
            labels[p]=a
            if boundary(p):break
            p=next(q for q in near(p) if q in columns and fwd(p,q))
        else:raise AssertionError("no exit")
    assert {p for p,t in labels.items() if t==0}==set(marked)
    assert len({(x+y+t)%2 for (x,y),t in labels.items()})<=1
    for p,t in labels.items():
        assert all(abs(t-labels[q])==1 for q in near(p) if q in labels)
        assert boundary(p) or any(labels.get(q)==t+1 for q in near(p))
    return labels

def small():
    n=64
    s=bytes(thue(n+12))
    words=[None]+[s[i:i+n] for i in range(4)]+[bytes(n)]
    # Enumerate a subalphabet including a constant signal admitting loops.
    def arrow(a,b):return a and b and a[1:]==b[:-1]
    def compatible(a,b):return not a or not b or arrow(a,b) or arrow(b,a)
    a=[None]*9
    def visit(i):
        if i==9:
            if a[4] and not any(arrow(a[4],a[t]) for t in (1,3,5,7)):return 0
            cols={divmod(t,3):w for t,w in enumerate(a) if w}
            mark={p for p,x in cols.items() if x==s[:n] and sum(p)%2==0}
            if not mark:return 0
            decode(3,cols,mark)
            return 1
        total=0
        for v in words:
            if i%3 and not compatible(a[i-1],v):continue
            if i>=3 and not compatible(a[i-3],v):continue
            a[i]=v
            total+=visit(i+1)
        return total
    print("three by three",visit(0))

def clock(n):
    a=Fraction(1)
    for t in range(n):
        p,q=(2,1) if a<=3 else (1,3)
        b=a*p/q
        assert 1<=b<=6
        v=[i*a//1 for i in range(n+1)]
        w=[i*b//1 for i in range(n+1)]
        c=[q*y-p*x for x,y in zip(v,w)]
        assert min(c)>=-2 and max(c)<=1
        for i in range(n):
            d=v[i+1]-v[i]
            assert 1<=d<=6
            assert q*(w[i+1]-w[i])-p*d==c[i+1]-c[i]
        a=b
    print("clock",n*n)

def test():
    # Compare each pair of length-(d+1) factors at lag d by bitwise XOR.
    n=8192
    a=int("".join(map(str,thue(n)))[::-1],2)
    for d in range(1,n//2):
        b=a^(a>>d)
        q=b
        k=1
        while 2*k<=d+1:
            q|=q>>k
            k*=2
        q|=q>>(d+1-k)
        mask=(1<<(n-2*d))-1
        assert q&mask==mask
    print("overlap test",n)
    small()
    clock(256)
    k,g=demo()
    n=8192
    stream=bytes(thue(n+1+max(g.values())))
    cols={v:stream[t:t+n] for v,t in g.items()}
    marked={v for v,t in g.items() if t==0}
    decoded=decode(k,cols,marked)
    assert decoded==g
    pad,D,graph,targets=connect(k,decoded,unit=3,depth=40)
    side=k+2*pad
    base=[''.join('#' if (x-pad,y-pad) in graph else '.' for y in range(side)) for x in range(side)]
    for d in range(3):
        cells,shift=square(base,d)
        hist=profile(cells)
        assert hist[D+shift]>=len(targets)*4**d
        print("copy",d,"side",len(cells),"round",D+shift+1,"synchronized",hist[D+shift])

if __name__=="__main__":
    if not __debug__:raise SystemExit("Keep assertions enabled")
    test()
