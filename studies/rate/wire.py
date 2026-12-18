"""Reconnect separate boundary ports to one corner, using only grid paths.
Python 3.8+. In the compact mode actual required detours set the slot widths.
In the theorem mode outlets move in both directions and padding is linear in load.
Coordinates are (row,column), and the four sides run clockwise from the top.
"""
import sys
from math import isqrt
from collections import deque


def edge(n, s, x, y):
    a, b = -y, x
    for _ in range(s):
        a, b = b, n-1-a
    return a, b



def near(a):
    i,j=a
    return ((i-1,j),(i+1,j),(i,j+1),(i,j-1))


def trim(n, labels, margin=1):
    """Keep one increasing path per deep zero. Stop at its first boundary cell."""
    assert n >= 3 and margin >= 1
    inside = {}
    zeros = set()
    entries = set()
    for v, t in labels.items():
        if t or min(*v,n-1-v[0],n-1-v[1]) < margin:
            continue
        zeros.add(v)
        while v not in inside:
            inside[v]=labels[v]
            if min(*v,n-1-v[0],n-1-v[1])==0:
                entries.add(v)
                break
            v=next(u for u in near(v) if labels.get(u)==labels[v]+1)
    assert zeros
    ports = [[] for _ in range(4)]
    for s in range(4):
        for x in range(1,n-1):
            p=edge(n,s,x,0)
            if p in entries and all(labels[u]<labels[p] for u in near(p) if u in entries):
                ports[s].append((x,labels[p]))
    return inside, zeros, ports


def plan(n,ports,theorem=False,unit=None,depth=None):
    """Return padding, total age, and local drawing commands for all sides."""
    m=sum(map(len,ports))
    total=sum(t for a in ports for _,t in a)
    assert m and len(ports)==4
    for a in ports:
        assert all(1<=x<=n-2 and t>=0 for x,t in a)
        assert all(x+2<=z for (x,t),(z,d) in zip(a,a[1:]))
    assert len({(sum(edge(n,s,x,0))+a)%2 for s,arr in enumerate(ports) for x,a in arr})==1
    h=isqrt(total+(m+1)*n-1)+1
    if theorem:
        E=total+(m+1)*n
        assert 256*E<=n*n
        h=(64*E+n-1)//n
        unit=n
    else:
        h=depth or max(8,h//2)
        unit=unit or n
    assert unit>0 and h>0
    mx=max(t//unit for a in ports for _,t in a)
    widths={}
    def slot(s,i,name,b):
        k=(s,i,name)
        if k not in widths:
            if theorem:
                v=(7 if name=='start' else 2)*(b+1)*n
                widths[k]=4*((v+h-1)//h)
            else:
                widths[k]=4
        return widths[k]
    for attempt in range(80):
        layout={}
        R=4*m+h+6
        for s,a in enumerate(ports):
            if not a:
                continue
            pre=slot(s,-1,'start',mx)
            delta=0
            z=[]
            for i,(x,t) in enumerate(a):
                b=t//unit
                l,c,r=[slot(s,i,u,b) for u in ('left','own','right')]
                prev=z[-1][2]-(0 if theorem else a[i-1][0]) if i else pre+4
                delta=prev+l+c+8
                X=delta if theorem else x+delta
                z.append((X-l-c-4,X,X+4+r,b))
                R=max(R,z[-1][2]-n+3)
            layout[s]=z
        if theorem:
            assert all(row[-1][2] <= n-3 for row in layout.values())
            assert R == 4*m+h+6 and R<=70*(total+(m+1)*n)//n and 3*R<=n
        cmds=[]
        redo=False
        roots=[]
        for s,z in layout.items():
            a=ports[s]
            if theorem:
                moved=[i for i in range(len(a)) if z[i][1] <= a[i][0]]
                moved.extend(i for i in reversed(range(len(a))) if z[i][1]>a[i][0])
                offset={i:2*(k+1) for k,i in enumerate(moved)}
            def line(x,y,X,Y):
                assert x==X or y==Y
                cmds.append((s,'line',x,y,X,Y))
            def delay(x,y,X,k,diff):
                nonlocal redo
                assert diff>=0 and diff%2==0, (k,diff)
                assert abs(x-X)==widths[k]
                if diff>abs(x-X)//2*h:
                    assert not theorem
                    widths[k]=4*((diff+2*h-1)//(2*h))
                    redo=True
                cmds.append((s,'coil',x,y,X,diff//2))
            def group(lo,hi,y,fromleft):
                # Closed interval [lo, hi]. Entry is one end of its horizontal bus.
                first,last=z[lo][0],z[hi][2]
                entry=first if fromleft else last
                level=max(z[i][3] for i in range(lo,hi+1))
                piv=[i for i in range(lo,hi+1) if z[i][3]==level]
                taps=[]
                def append(i,name,start,end,more):
                    line(start,y,start,y-2)
                    taps.append((abs(entry-start)+2+abs(start-end)+more,start,end,(s,i,name)))
                for j,i in enumerate(piv):
                    L,X,U,b=z[i]
                    x,t=a[i]
                    y0=offset[i] if theorem else 2*(len(a)-i)
                    assert y-2-h>=y0+2
                    line(x,0,x,y0)
                    line(x,y0,X,y0)
                    line(X,y0,X,y-2)
                    append(i,'own',X-widths[s,i,'own'],X,t+y-2+abs(X-x))
                    if j==0 and lo<i:
                        other,age=group(lo,i-1,y-2,False)
                        line(L,y-2,other,y-2)
                        append(i,'left',L+widths[s,i,'left'],L,age+L-other)
                    stop=piv[j+1]-1 if j+1<len(piv) else hi
                    if i<stop:
                        other,age=group(i+1,stop,y-2,True)
                        line(U,y-2,other,y-2)
                        append(i,'right',U-widths[s,i,'right'],U,age+other-U)
                ends=[entry]+[v[1] for v in taps]
                line(min(ends),y,max(ends),y)
                age=max(v[0] for v in taps)
                if theorem:
                    base=4*(level+1)*n
                    age=base+(age-base)%2
                for d,x,X,k in taps:
                    delay(x,y-2,X,k,age-d)
                return entry,age
            entry,t=group(0,len(a)-1,R-2,True)
            d=s*(n-1+2*R)+R+2
            X=2+widths[s,-1,'start']
            assert X<entry
            line(2,R,2,R-2)
            line(X,R-2,entry,R-2)
            roots.append((t+d+entry,s,X))
        D=max(d for d,s,X in roots)
        if theorem:
            base=(4*(mx+1)+8)*n
            D=base+(D-base)%2
        for d,s,X in roots:
            delay_key=(s,-1,'start')
            diff=D-d
            assert diff>=0 and not diff%2
            if diff>(X-2)//2*h:
                assert not theorem
                widths[delay_key]=4*((diff+2*h-1)//(2*h))
                redo=True
            cmds.append((s,'coil',2,R-2,X,diff//2))
        if not redo:
            for s in range(max(layout)+1):
                end=n-1+R if s<max(layout) else 2
                cmds.append((s,'line',-R,R,end,R))
            return R,D,h,cmds
    raise RuntimeError('Increase depth for this compact layout.')


def trace(n,ports,theorem=False,unit=None,depth=None):
    R,D,h,cmds=plan(n,ports,theorem,unit,depth)
    start=(-R,-R)
    graph=set()
    for s,kind,x,y,X,Y in cmds:
        def draw(x,y,X,Y):
            assert x==X or y==Y
            for i in range(min(x,X),max(x,X)+1):
                for j in range(min(y,Y),max(y,Y)+1):
                    graph.add(edge(n,s,i,j))
        if kind=='line':
            draw(x,y,X,Y)
            continue
        step=1 if x<X else -1
        for u in range(x,X,4*step):
            t=min(h,Y)
            Y-=t
            v=u+2*step
            draw(u,y,u,y-t)
            draw(u,y-t,v,y-t)
            draw(v,y-t,v,y)
            draw(v,y,u+4*step,y)
        assert Y==0
    return R,D,graph


def bfs(graph,start):
    dist={start:0}
    q=deque(dist)
    while q:
        p=q.popleft()
        for u in near(p):
            if u in graph and u not in dist:
                q.append(u)
                dist[u]=dist[p]+1
    assert len(dist)==len(graph)
    return dist


def verify(n,ports,R,D,graph):
    start=(-R,-R)
    dist=bfs(graph,start)
    expect={edge(n,s,x,0):a for s,ps in enumerate(ports) for x,a in ps}
    for p,t in expect.items():
        assert dist[p]==D-t, (p,t,D,dist[p])
    assert sum(u in graph for v in graph for u in near(v))==2*(len(graph)-1)
    for p in graph:
        assert all(-R<=i<n+R for i in p)
        if p in expect:
            continue
        assert not all(0<=i<n for i in p)
        for q in near(p):
            if all(0<=i<n for i in q):
                assert q in expect
    return dist


def connect(n,labels,margin=1,**opts):
    inside,zeros,ports=trim(n,labels,margin)
    R,D,g=trace(n,ports,**opts)
    verify(n,ports,R,D,g)
    g.update(inside)
    dist=bfs(g,(-R,-R))
    assert all(dist[p]+a==D for p,a in inside.items())
    assert all(dist[p]==D for p in zeros)
    return R,D,g,zeros


def demo():
    # A 29 x 29 example with ports of different ages, on all four sides.
    n=29
    labels={}
    for s,arr in enumerate([[(2,2),(6,6),(12,2),(16,4),(18,2),(24,4)],[(10,6)],[(12,4)],[(13,5)]]):
        for x,t in arr:
            for d in range(t+1):
                labels[edge(n,s,x,-d)]=t-d
    return n,labels


def output(n,R,g):
    print(n+2*R,n+2*R)
    for y in range(-R,n+R):
        print(''.join('S' if (y,x)==(-R,-R) else '#' if (y,x) in g else '.' for x in range(-R,n+R)))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Keep assertions enabled.')
    n,labels=demo()
    R,D,g,zeros=connect(n,labels,unit=3,depth=40)
    print('round',D+1,'guaranteed',len(zeros),'area',(n+2*R)**2,file=sys.stderr)
    output(n,R,g)
