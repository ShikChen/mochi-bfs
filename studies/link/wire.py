"""Exterior tree with cost controlled by cyclic variation. Coordinates (row,column)."""
from collections import deque


def edge(n, s, x, y):
    a, b = -y, x
    for _ in range(s):
        a, b = b, n-1-a
    return a, b



def near(a):
    i,j=a
    return ((i-1,j),(i+1,j),(i,j+1),(i,j-1))


def variation(times):
    return sum(abs(a-b) for a,b in zip(times,times[1:]+times[:1]))

def budget(n,ports):
    times=[t for a in ports for _,t in a]
    # Only the residues where a quotient changes are needed.
    b=4*n
    def cost(s):
        return variation([(t+s)//b for t in times])
    shift=min(sorted({0}|{(-t)%b for t in times}),key=cost)
    V=cost(shift)
    assert V*b<=variation(times)
    return (2*len(times)+1+V)*n,shift

def plan(n,ports):
    """Return padding, total age, depth and local drawing commands."""
    m=sum(map(len,ports))
    assert m and len(ports)==4
    for a in ports:
        assert all(1<=x<=n-2 and t>=0 for x,t in a)
        assert all(x+2<=z for (x,t),(z,d) in zip(a,a[1:]))
    assert len({(sum(edge(n,s,x,0))+a)%2 for s,arr in enumerate(ports) for x,a in arr})==1
    E,shift=budget(n,ports)
    assert 256*E<=n*n
    h=64*(E//n)
    height=[[(t+shift)//(4*n) for x,t in a] for a in ports]
    mx=max(b for row in height for b in row)
    span=mx-min(b for row in height for b in row)
    widths={}
    def slot(s,i,name):
        if name=='start':
            need=7*(span+1)*n
        else:
            row=height[s]
            gap=row[i]-min(row[max(0,i-1):i+2])
            need=2*(gap+2)*n
        size=4*((need+h-1)//h)
        widths[s,i,name]=size
        return size
    layout={}
    R=4*m+h+6
    for s,a in enumerate(ports):
        if not a:
            continue
        pre=slot(s,-1,'start')
        delta=0
        z=[]
        for i,(x,t) in enumerate(a):
            b=height[s][i]
            l,c,r=[slot(s,i,u) for u in ('left','own','right')]
            prev=z[-1][2] if i else pre+4
            delta=prev+l+c+8
            X=delta
            z.append((X-l-c-4,X,X+4+r,b))
            R=max(R,z[-1][2]-n+3)
        layout[s]=z
    assert all(row[-1][2] <= n-3 for row in layout.values())
    assert R == 4*m+h+6 and R<=70*E//n and 3*R<=n
    cmds=[]
    roots=[]
    for s,z in layout.items():
        a=ports[s]
        moved=[i for i in range(len(a)) if z[i][1] <= a[i][0]]
        moved.extend(i for i in reversed(range(len(a))) if z[i][1]>a[i][0])
        offset={i:2*(k+1) for k,i in enumerate(moved)}
        def line(x,y,X,Y):
            assert x==X or y==Y
            cmds.append((s,'line',x,y,X,Y))
        def delay(x,y,X,k,diff):
            assert diff>=0 and diff%2==0, (k,diff)
            assert abs(x-X)==widths[k]
            assert diff<=abs(x-X)//2*h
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
                y0=offset[i]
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
            base=4*(level+2)*n-shift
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
    base=4*(mx+4)*n-shift
    D=base+(D-base)%2
    for d,s,X in roots:
        diff=D-d
        assert diff>=0 and not diff%2
        assert diff<=(X-2)//2*h
        cmds.append((s,'coil',2,R-2,X,diff//2))
    for s in range(max(layout)+1):
        end=n-1+R if s<max(layout) else 2
        cmds.append((s,'line',-R,R,end,R))
    return R,D,h,cmds
def trace(n,ports):
    R,D,h,cmds=plan(n,ports)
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


