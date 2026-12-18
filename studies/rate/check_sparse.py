"""Verify full theorem-sized wiring by weighted distances and an independent area sweep.
Build check_area.cpp first, then run python3 check_sparse.py.
"""
from wire import edge, plan
from collections import defaultdict
from subprocess import Popen, PIPE
from pathlib import Path


def test(n,ports):
    R,D,h,cmds=plan(n,ports,theorem=True)
    target={edge(n,s,x,0):D-a for s,arr in enumerate(ports) for x,a in arr}
    print('side',n+2*R,'ports',len(target),'D',D,flush=True)
    segments=[]
    ends=set()
    for s,kind,x,y,X,Y in cmds:
        u=edge(n,s,x,y)
        v=edge(n,s,X,Y if kind=='line' else y)
        ends.update([u,v])
        segments.append((min(u,v),max(u,v),kind,Y))
    # Split at branch points. A coil has no internal junction.
    graph=defaultdict(list)
    size=1
    for u,v,kind,t in segments:
        vertices=sorted(w for w in ends if all(i<=j<=k for i,j,k in zip(u,w,v)))
        if kind=='coil':
            assert vertices==[u,v]
        for p,q in zip(vertices,vertices[1:]):
            d=sum(q)-sum(p)+(2*t if kind=='coil' else 0)
            assert d>0
            size+=d
            graph[p].append((q,d))
            graph[q].append((p,d))
    root=(-R,-R)
    dist={root:0}
    st=[root]
    for u in st:
        for v,d in graph[u]:
            if v not in dist:
                dist[v]=dist[u]+d
                st.append(v)
    assert set(dist)==ends and sum(map(len,graph.values()))==2*(len(dist)-1)
    assert all(dist[v]==t for v,t in target.items())
    # Expand every turn into runs, but never allocate one object per cell.
    with Popen([str(Path(__file__).with_name('check_area').resolve())],stdin=PIPE,text=True) as proc:
        f=proc.stdin
        print(n,R,size,len(target),file=f)
        for i,j in target:
            print(j,i,file=f)
        for s,kind,x,y,X,Y in cmds:
            def run(x,y,X,Y):
                a,b=edge(n,s,x,y)
                c,d=edge(n,s,X,Y)
                print(b,a,d,c,file=f)
            if kind=='line':
                run(x,y,X,Y)
                continue
            step=1 if x<X else -1
            while Y:
                d=min(h,Y)
                Y-=d
                t=x+2*step
                run(x,y,x,y-d)
                run(x,y-d,t,y-d)
                run(t,y-d,t,y)
                run(t,y,x+4*step,y)
                x+=4*step
            assert (X-x)*step>=0
            if x!=X:
                run(x,y,X,y)
        f.close()
        assert proc.wait()==0


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Keep assertions enabled.')
    n=2**25
    for spec in [
        [[(1,0),(3,3),(5,1),(7,0),(9,3),(n-2,2)],[],[],[]],
        [[(1,2),(3,0)],[(n-2,1)],[(1,1),(n-2,2)],[(1,0),(n-2,1)]],
        [[],[(1,3),(4,0),(8,2),(n-2,1)],[],[(1,2),(3,0)]]
    ]:
        ports=[[] for _ in range(4)]
        for s,arr in enumerate(spec):
            for x,b in arr:
                a=b*n+n//4
                ports[s].append((x,a+(sum(edge(n,s,x,0))+a)%2))
        test(n,ports)
