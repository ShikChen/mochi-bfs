"""Check the 96-level construction and the optimality of its last eight steps."""
from collections import Counter, deque
from fractions import Fraction
from itertools import product
from pathlib import Path
import os
import subprocess
import tempfile
from joins import leaf, join, unfold, witness, neighbours

if not __debug__:
    raise RuntimeError('Assertions must be enabled')
os.chdir(Path(__file__).resolve().parent)

def labels(v,sites):
    d={(0,0):v.D}
    q=deque(d)
    while q:
        p=q.popleft()
        for z in neighbours(p):
            if z in sites and z not in d:
                d[z]=d[p]-1
                q.append(z)
    assert len(d)==len(sites)+1 and min(d.values())==0
    assert list(d.values()).count(0)==v.F
    return d

leaves=Path('leaves96.txt').read_text().splitlines()
seeds={i:leaf(row) for i,row in enumerate(leaves,1)}
timing={i:labels(*v) for i,v in seeds.items()}
def distance(p,q):
    return max(abs(a-b) for a,b in zip(p,q))

def routing():
    # Group the height-96 trees at height four. Every output of a group is
    # used as a complete unit. The map of a tile is stored as a path of forks.
    ratio,rows=witness('pivot96.txt',96,5)
    assert ratio==Fraction(9379238933544849303500589219895,46251170313103538705905221260376)
    assert len(leaves)==16 and set(leaves)==rows
    shapes=[];depth=[];boards={};places={}
    groups=Counter()
    for idx,row in enumerate(Path('pivot96.txt').read_text().splitlines()[2:]):
        tok=row.split()
        if len(tok)==4:
            n=leaves.index(row)+1
            v,sites=seeds[n]
            level=0
            places[idx]=[(n,())]
        else:
            a,b,dl,dr=map(int,tok[:-1])
            assert depth[a]==depth[b]
            level=depth[a]+1
            l,r=shapes[a],shapes[b]
            v=join(l,r,dl,dr)
            # Only the first fork could change an original black site.
            if level==1:assert min(dl,dr)>=-2
            # Farther forks add only positions with t>8.
            assert v.D-max(l.B+2+dl,r.B+dr)>8
            if level<=4:
                sites=unfold(l,r,dl,dr,boards[a],boards[b])
                places[idx]=[(n,path+((u,s),)) for kid,u,s in ((a,l.B+2,-1),(b,r.B,1))
                             for n,path in places[kid]]
        shapes.append(v);depth.append(level)
        if level<=4:boards[idx]=sites
        if level==4:
            groups.update(check_group(v,sites,places[idx]))
    assert depth.count(4)==14
    print('Height-four groups',depth.count(4),'leaf occurrences',16*depth.count(4))
    print('Crossings by type in the 14 groups',sorted(groups.items()))

def check_group(v,sites,places):
    # Inspect actual unmodified sites. Only the two entry sites of this group
    # may move in a later fork. Do not count either one as a fixed blocker.
    def at(idx,p):
        i,j=p
        for u,s in places[idx][1]:
            i,j=u+j,s*i
        return i,j
    lab=labels(v,sites)
    high={p for p,t in lab.items() if t>=9 and p not in {(0,0),(1,-1),(2,0)}}
    def blocked(f):
        return any(p in high for p in neighbours(f))
    owner={};sources=set()
    for idx,(n,_) in enumerate(places):
        w,b,c=seeds[n][0][:3]
        t=timing[n]
        for p,h in t.items():
            if p in {(1,-1),(0,0)}:continue
            q=at(idx,p)
            assert lab[q]==h and q not in {(1,-1),(2,0)}
            if h==8:sources.add(q)
        for i,j in product(range(1,w,2),range(1-b,c,2)):
            q=at(idx,(i,j))
            assert q not in owner
            owner[q]=(idx,i,j)
            if i==1 and (1-b<j<0 or (n==9 and j==1)):assert blocked(q)
        if n==9:
            assert all(at(idx,(0,j)) in high for j in range(2-b,1,2))
    assert sources=={p for p,h in lab.items() if h==8}
    pairs=set()
    for idx,(n,_) in enumerate(places):
        w,b,c=seeds[n][0][:3]
        for (x,y),h in timing[n].items():
            if h!=8:continue
            assert min(x,w-x,y+b,c-y)>=7
            for i,j in product(range(x-8,x+9,2),range(y-8,y+9,2)):
                q=at(idx,(i,j))
                if 0<i<w and -b<j<c:continue
                if blocked(q):continue
                assert q in owner
                dest,a,d=owner[q]
                m=places[dest][0]
                if (n,m)==(9,6):assert i==-1 and a==1 and 3<=j==d<=11
                elif (n,m)==(13,4):assert j==-15 and d==-11 and a==i-2 and a>1
                elif (n,m)==(14,3):assert j==15 and d==15 and a==i
                elif (n,m)==(15,16):assert j==-13 and d==-15 and a==i+2
                else:raise AssertionError((n,m,i,j,a,d))
                pairs.add((idx,dest))
    assert len({v for p in pairs for v in p})==2*len(pairs)
    return Counter((places[a][0],places[b][0]) for a,b in pairs)

def instance(n,bonus=0,mirror=False):
    v=seeds[n][0]
    w,b,c=v[:3]
    t=timing[n]
    source=[p for p,h in t.items() if h==8]
    def domain(q):
        # A bit mask of possible black-site labels. 0 empty, 1..4 live,
        # 5 fixed earlier. A few outside fixed sites can be ignored safely.
        i,j=q
        if n==9 and i==0 and j<=0:return 1
        if t.get(q,-1)>8:return 1<<5
        if any(p[0]>=3 and t.get(p,-1)>8 for p in neighbours(q)):return 1
        d=min(distance(p,q) for p in source)
        assert d%2
        if d==1:return 1 | (1<<4)
        return (1<<max(1,1+(9-d)//2))-1
    def payment(i,j):
        if not (0<i<w and -b<j<c):return 0
        if i==1 and (1-b<j<0 or (n==9 and j==1)):return 0
        if i==1 and n==6 and 3<=j<=bonus:return 2
        return 1
    x0=min([2]+[x-7 for x,y in source])
    x1=max([w-2]+[x+7 for x,y in source])
    y0=min([2-b]+[y-7 for x,y in source])
    y1=max([c-2]+[y+7 for x,y in source])
    send=n in (9,13,14,15)
    assert send==((x0,x1,y0,y1)!=(2,w-2,2-b,c-2))
    h=(x1-x0)//2+1
    l=(y1-y0)//2+1
    if n==9:h,l=l,h
    def coord(i,j):
        if mirror:i=2*(h-1)-i
        if n==9:return x1-j,y0+i
        return x0+i,(y1-j if n in (4,10,13,15,16) else y0+j)
    assert (n!=9 or (x0==0 and y0==-8 and y1==10))
    assert (n not in (3,4,13,14,15,16) or (x0==2 and x1==w-2))
    assert all(domain(coord(2*i,2*l-2))&~35==0 for i in range(h))
    masks=[domain(coord(2*i,2*j)) for i in range(h) for j in range(l)]
    pay=[payment(*coord(2*i-1,2*j-1)) for i in range(h+1) for j in range(l+1)]
    return ' '.join(map(str,[n+100*bonus,h,l,int(send)]+masks+pay))+'\n',h

def run_dp(binary,mirror):
    text='';hs={}
    for n,bonus in [(i,0) for i in seeds]+[(6,9),(6,11)]:
        part,h=instance(n,bonus,mirror)
        text+=part
        hs[n+100*bonus]=h
    raw=subprocess.run([binary],input=text,text=True,capture_output=True,check=True).stdout
    table={};peak=total=0
    for row in raw.splitlines():
        a=list(map(int,row.split()))
        n,live,items=a[:3]
        peak=max(peak,live);total+=items
        def key(u):
            return int(format(u,'0%db'%(hs[n]+1))[::-1],2) if mirror else u
        table[n]={key(k):v for k,v in zip(a[3::2],a[4::2])}
    assert set(table)==set(hs)
    print('Flipped' if mirror else 'Original','peak states',peak,'total',total)
    return table

def certify(p):
    for n,(shape,_) in seeds.items():
        print('Leaf',n,'F',shape.F,'upper',max(p[n].values()),'masks',len(p[n]))
        assert max(p[n].values())==shape.F
    for x,y,s in [(13,4,-1),(14,3,0),(15,16,1)]:
        best=-1
        for u,a in p[x].items():
            # Bit i is the face at 2i+1. Outside the exposed edge, no bonus.
            moved=(u>>1)&~1 if s==-1 else u<<s
            for v,b in p[y].items():
                best=max(best,a+b+bin(moved&v).count('1'))
        assert best==seeds[x][0].F+seeds[y][0].F
        print('Joined',x,y,'bound',best)
    sums=[]
    for u,a in p[9].items():
        n=1106 if u>>10&1 else 906 if u>>6&15 else 6
        sums.append((n,a,max(p[n].values())))
    for n in (6,906,1106):
        a,b=max((a,b) for k,a,b in sums if k==n)
        print('Joined 9 6: bonus to',n//100,'bound',a,b,a+b)
    assert max(a+b for _,a,b in sums)==96

if __name__=='__main__':
    routing()
    with tempfile.TemporaryDirectory() as work:
        binary=str(Path(work)/'scan')
        subprocess.run(['g++','-O3','-std=c++17','scan.cpp','-o',binary],check=True)
        result=run_dp(binary,False)
        certify(result)
        assert run_dp(binary,True)==result
    print('All 18 tables agree under reverse row traversal. Verified.')
