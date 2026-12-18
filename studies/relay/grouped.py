"""Test the grouped correction in Section 4.4 on all four sides."""
from random import Random
from merge import tree, segment
from wire import near, edge, bfs, variation
from ports import choose, objective


def build(k, sides, L, B, smooth=False):
    J=(2*B+6)*L+2
    H=2*(2*k-1).bit_length()+2
    K=k+2*(J+H)
    alltimes=[t for row in sides for x,t,w in row]
    wts=[w for row in sides for x,t,w in row]
    Q=sum(wts)
    cost,I=choose(alltimes,[k*k*w for w in wts],Q,0)
    assert cost==objective(alltimes,[k*k*w for w in wts],Q,0,I)
    assert I
    V=variation([alltimes[i] for i in I])
    data=[]
    offset=0
    for row in sides:
        data.append([p for i,p in enumerate(row,offset) if i in I])
        offset+=len(row)
    # In the refined bound, first cut the three largest excesses.
    gaps=[]
    for s,row in enumerate(data):
        for i in range(1,len(row)):
            x,t,_=row[i]
            a,u,_=row[i-1]
            gaps.append((max(0,abs(t-u)-(x-a)),s,i))
    cuts={(s,i) for z,s,i in sorted(gaps,reverse=True)[:3] if z>0 and smooth}
    tail=sum(z for z,s,i in gaps if (s,i) not in cuts)
    graph=set()
    tests=[]
    new=[]
    missed=0
    for s,row in enumerate(data):
        if not row:continue
        skip=min(range(L),key=lambda j:sum(p[2] for p in row[j::L]))
        missed+=sum(p[2] for p in row[skip::L])
        parts=[]
        j=0
        for i,(x,t,w) in enumerate(row):
            if i%L==skip:
                j=0
                continue
            change=abs(t-row[i-1][1]) if j else 0
            if smooth and j:
                change=max(0,change-(x-row[i-1][0]))
            if not j or (s,i) in cuts or total+change>B:
                parts.append([])
                total=0
            else:
                total+=change
            parts[-1].append((x,t,j))
            j+=1
        for group in parts:
            g=set()
            A=max(t for x,t,j in group)
            upper=[]
            for x,t,j in group:
                if smooth:
                    u=max(v-abs(x-z) for z,v,_ in group)
                    assert j<L and 0<=u-t<=B and (u-t)%2==0
                else:
                    assert j<L and 0<=A-t<=B
                    u=A+(A-t)%2
                y=2+j*(2*B+6)
                segment(g,x,0,x,y)
                for _ in range((u-t)//2):
                    segment(g,x,y,x-1,y)
                    segment(g,x-1,y,x-1,y+2)
                    segment(g,x-1,y+2,x,y+2)
                    segment(g,x,y+2,x,y+4)
                    y+=4
                segment(g,x,y,x-2,y)
                segment(g,x-2,y,x-2,J)
                upper.append((x-2,u+J+2))
            top,(X,h),T=tree(upper)
            g.update((x,y+J) for x,y in top)
            segment(g,X,J+h,X,J+H)
            tnew=T+H-h
            new.append(tnew)
            assert 1<=X+J+H<=K-2
            p={edge(k,s,x,y) for x,y in g}
            assert not graph.intersection(p)
            graph.update(p)
            tests.append((edge(k,s,X,J+H),tnew,group,s,p))
    assert L*missed<=Q
    assert len(tests)<=4+2*k/L+len(cuts)+(tail if smooth else V)/B+1.e-8
    assert variation(new)<=V+(0 if smooth else 2*len(new))+4*k
    assert sum(w in graph for v in graph for w in near(v))==2*(len(graph)-len(tests))
    for root,T,group,s,p in tests:
        dist=bfs(p,root)
        assert len(dist)==len(p)
        for x,t,j in group:
            assert t+dist[edge(k,s,x,0)]==T
    return len(graph),len(tests)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Please enable assertions.')
    rng=Random(904)
    count=b=0
    sizes=ngs=0
    for test in range(80):
        k=rng.randrange(17,45)
        sides=[]
        for s in range(4):
            x=1
            row=[]
            while x<k-1:
                t=rng.randrange(12 if test%2 else 28)
                t+=(sum(edge(k,s,x,0))+t)%2
                row.append((x,t,rng.randrange(1,20)))
                x+=rng.randrange(2,5)
            sides.append(row)
        L,B=rng.randrange(2,10),rng.randrange(1,10)
        size,ng=build(k,sides,L,B)
        nv,nt=build(k,sides,L,B,True)
        sizes+=nv
        ngs+=nt
        count+=size
        b+=ng
    print('80 four-side tests passed,',count,'vertices,',b,'groups')
    print('80 envelope tests passed,',sizes,'vertices,',ngs,'groups')
