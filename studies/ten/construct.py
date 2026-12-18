"""Two literal replacements and their positions on the input side of a merged shape."""
from collections import deque
from pathlib import Path

def distance_map(cells):
    # Convert back to x,y, compute ordinary four-neighbour distances.
    assert (0,0) in cells and all((i-j)%2==0 for i,j in cells)
    unseen={((i+j)//2,(i-j)//2) for i,j in cells}
    unseen.remove((0,0))
    q=deque([(0,0)])
    dist={(0,0):0}
    while q:
        x,y=q.popleft()
        for a,b in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if (a,b) in unseen:
                unseen.remove((a,b))
                dist[a,b]=dist[x,y]+1
                q.append((a,b))
    assert not unseen
    return {(x+y,x-y):d for (x,y),d in dist.items()}

def read(name):
    return {tuple(map(int,s.split())) for s in Path(name+'.txt').read_text().splitlines()}

def differences(before,after,D):
    assert max(before.values())==max(after.values())==D
    assert {p:t for p,t in before.items() if t<=D-10}=={p:t for p,t in after.items() if t<=D-10}
    orig={p for p,d in before.items() if d==D}
    last={p for p,d in after.items() if d==D}
    return len(orig),len(last),len(orig-last),len(last-orig)

def audit(m):
    base=set(m.timing[8])
    before=distance_map(base)
    D=m.seeds[8][0].D
    assert D==21 and m.seeds[8][0][:3]==(20,12,14)
    patches=[]
    for name,cost,extra in [('short',3,1),('long',6,3)]:
        cells=read(name)
        after=distance_map(cells)
        f,g,l,n=differences(before,after,D)
        assert (f,g,l,n)==(59,59+extra,cost,cost+extra)
        changes={p for p in base|cells if before.get(p)!=after.get(p)}
        for i,j in changes:
            assert 12<=i<=21
            if i<=19:assert -9<=j<=11
            if i==20:assert after[i,j]==D-1 and -10<=j<=12
            if i==21:assert after[i,j]==D and -11<=j<=13
        print(name,'old, after, removed, added',f,g,l,n,'occupation edits',len(base^cells))
        patches.append((cells-base,base-cells))
    # Counts for the far, positive and negative sides. Unused short ends
    # of sides do not matter. Only complete type-8 sides are counted.
    counts=[]
    for k,v in enumerate(m.tpl):
        if k not in m.ch:
            counts.append((int(m.getboxes(k)[0][0]==8),0,0))
        else:
            (a,u,s),(b,w,t)=m.ch[k]
            assert s==-1 and t==1
            assert u+m.tpl[a].C==w+m.tpl[b].C==v.W
            assert v.B==m.tpl[a].W and v.C==m.tpl[b].W and u==m.tpl[a].B+2
            counts.append((counts[a][1]+counts[b][1],counts[b][0],counts[a][0]))
    def slots(k):return counts[m.ch[k][0][0]][2]
    roots=list(map(int,Path('pivot96.txt').read_text().splitlines()[1].split()))
    M=[slots(k) for k in roots]
    assert min(M)==46947738302740
    print('Root ids',roots)
    print('Input-side slots',M)
    print('Maximum simultaneous gain in these slots',[3*b for b in M])
    # Literal reconstructions for the smaller subtrees.
    num=0;many=0
    sample=None
    for k,h in enumerate(m.levels):
        if h not in (4,6,8):continue
        boxes=m.getboxes(k)
        paths=[p for n,p in boxes if n==8 and m.coord(p,(21,0))[0]==1
               and m.coord(p,(20,0))[0]==2 and m.coord(p,(21,0))[1]<0]
        assert len(paths)==slots(k)
        if not paths:continue
        v=m.tpl[k]
        cells=set(m.sites(k))|{(0,0)}
        m.sites.cache_clear()
        dist=distance_map(cells)
        assert len([u for u in dist.values() if u==v.D])==v.F
        for r in range(3):
            modified=cells.copy()
            x=y=0
            for idx,p in enumerate(paths):
                which=r if r<2 else idx%2
                plus,minus=patches[which]
                on={m.coord(p,q) for q in plus}
                off={m.coord(p,q) for q in minus}
                assert not (on&modified) and off<=modified
                modified=(modified-off)|on
                x+=3*(1+which)
                y+=1+2*which
            assert all(u==(0,0) or (0<u[0]<v.W and -v.B<u[1]<v.C) for u in modified)
            result=distance_map(modified)
            stats=differences(dist,result,v.D)
            assert stats==(v.F,v.F+y,x,x+y)
            num+=1
            many+=len(paths)
            if h==8 and (not sample or len(paths)>sample[0]) and r==1:
                sample=(len(paths),k,v[:4],stats)
        del cells,dist,modified,result
    print('Modified physical BFS boards',num,'replacements',many,'largest example',sample)
