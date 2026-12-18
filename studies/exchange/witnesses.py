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

from rates import *
from collections import Counter
patches={
 4:[('single4',4,1),('patch4',6,2),('full4',11,3)],
 7:[('mid7',6,2),('patch7',9,3)],
 8:[('single8',3,1),('patch8',6,3)],
 15:[('patch15',9,3)],
 16:[('patch16',6,2),('full16',11,3)]}
def boards():
    mods={}
    for n,variants in patches.items():
        v=seeds[n][0];w,b,c,D,F=v[:5]
        cells=set(timing[n])
        before=distance_map(cells)
        assert all(before[p]+t==D for p,t in timing[n].items())
        for name,L,k in variants:
            points=read(name)
            after=distance_map(points)
            assert differences(before,after,D)==(F,F+k,L,L+k)
            for i,j in points|cells:
                z=(i,j)
                if before.get(z)==after.get(z):continue
                assert 2<=i<=w+1 and -b<j<c and (i>2 or j>2),(n,z)
                if i<w:
                    if min(i,w-i,b+j,c-j)==1:
                        assert i==w-1,(n,z)
                if i==w:assert after[z]==D-1 and -b+2<=j<=c-2
                if i==w+1:assert after[z]==D
            mods[name]=(points-cells,cells-points,L,k)
            print(name,'F',F,'loss',L,'new',L+k,'gain',k,'edits',len(cells^points))
    return mods
def numbers():
    ends=[]
    for k,v in enumerate(tpl):
        if k not in ch:
            ends.append((Counter({getboxes(k)[0][0]:1}),Counter(),Counter()))
            continue
        (l,u,s),(r,t,m)=ch[k]
        assert (s,m)==(-1,1) and (u,t)==(tpl[l].B+2,tpl[r].B)
        assert v.W==u+tpl[l].C==t+tpl[r].C and v.B==tpl[l].W and v.C==tpl[r].W
        ends.append((ends[l][1]+ends[r][1],ends[r][0],ends[l][0]))
    def count(k,free):
        (l,u,s),(r,t,m)=ch[k]
        return ends[l][2]+(ends[r][2]+ends[k][0] if free else Counter())
    return count

def report(count):
    print('root,mode,M,P,Q,J,B2,K2,B3,K3')
    rows=[]
    for k in map(int,Path('pivot96.txt').read_text().splitlines()[1].split()):
        for free in (False,True):
            a=count(k,free)
            M=a[8];P=a[4]+a[16];Q=a[7]+a[15]
            assert min(a[n]for n in patches)>1
            J=2*P+3*Q
            B2=6*M+3*J;K2=3*M+J
            row=[k,'free' if free else 'frame',M,P,Q,J,B2,K2,B2+5*P,K2+P]
            print(*row,sep=',')
            rows.append(row)
    return rows

def slots(k,free):
    v=tpl[k]
    for n,path in getboxes(k):
        if n not in patches:continue
        w,b,c=seeds[n][0][:3]
        x,y=coord(path,(w,0))
        i,j=coord(path,(w+1,0))
        if (x,i)==(2,1) and y<0:mode='input'
        elif free and (x,i)==(0,-1) and y>0:mode='near'
        elif free and (x,i)==(v.W,v.W+1):mode='far'
        else:continue
        span=[coord(path,(w,t))[1]for t in range(1-b,c,2)]
        if mode=='input':assert max(span)<=-3
        if mode=='near':assert min(span)>=3
        yield n,path

def audit_boards(mods,count):
    num=edits=0;examples=[]
    seen=set()
    for k,h in enumerate(levels):
        if h not in (6,8):continue
        v=tpl[k]
        cells=set(sites(k))|{(0,0)}
        sites.cache_clear()
        orig=distance_map(cells)
        assert max(orig.values())==v.D
        for free in (False,True):
            here=list(slots(k,free))
            assert Counter(n for n,p in here)==Counter({n:count(k,free)[n]for n in patches})
            if not here:continue
            for mode in range(4):
                board=cells.copy()
                lost=gain=0
                for idx,(n,path) in enumerate(here):
                    vs=patches[n]
                    ix=[0,-1,1 if n==4 else 0,idx%len(vs)][mode]
                    if mode==2 and n in (7,8):ix=-1
                    name=vs[ix][0];seen.add(name)
                    plus,minus,a,b=mods[name]
                    on={coord(path,z)for z in plus}
                    off={coord(path,z)for z in minus}
                    assert off<=board and not board&on
                    board.difference_update(off);board.update(on)
                    lost+=a;gain+=b
                if not free:assert all(p==(0,0)or(0<p[0]<v.W and -v.B<p[1]<v.C)for p in board)
                aft=distance_map(board)
                result=differences(orig,aft,v.D)
                assert result==(v.F,v.F+gain,lost,lost+gain),(k,free,mode,result)
                num+=1;edits+=len(here)
                examples.append((gain,k,free,mode,len(here),v.D,result))
                del aft,board
        del orig,cells
    print('Literal merged boards',num,'patch instances',edits,'patch types',len(seen))
    print('Largest gain',max(examples))
    print('Tested',sorted(seen))
