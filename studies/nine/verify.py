"""Check the 96-level construction and the optimality of its last nine steps plus a bound for all ten-step changes."""
from collections import Counter, deque
from fractions import Fraction
from itertools import product
from pathlib import Path
import os
from functools import lru_cache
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

trees=[s.split() for s in Path('pivot96.txt').read_text().splitlines()[2:]]
tpl=[];levels=[];ch={}
for k,row in enumerate(trees):
 if len(row)==4:
    tpl.append(leaf(' '.join(row))[0]);levels.append(0)
 else:
    l,r,a,b=map(int,row[:4]);tpl.append(join(tpl[l],tpl[r],a,b));levels.append(levels[l]+1)
    ch[k]=[(l,tpl[l].B+2,-1),(r,tpl[r].B,1)]
def coord(path,p):
    i,j=p
    for u,s in path:i,j=u+j,s*i
    return i,j
@lru_cache(maxsize=256)
def sites(k):
 if not k in ch:return leaf(' '.join(trees[k]))[1]
 l,r,a,b=map(int,trees[k][:4])
 return unfold(tpl[l],tpl[r],a,b,sites(l),sites(r))
def getboxes(k):
 if not k in ch:return [(leaves.index(' '.join(trees[k]))+1,())]
 return [(n,p+((u,s),)) for l,u,s in ch[k] for n,p in getboxes(l)]
def see(k):
 v=tpl[k];lab=labels(v,sites(k));boxes=getboxes(k)
 high={p for p,t in lab.items() if t>=10 and p not in {(0,0),(1,-1),(2,0)}}
 owner={coord(p,(x,y)):(idx,x,y) for idx,(n,p) in enumerate(boxes) for w,b,c in [seeds[n][0][:3]]for x in range(1,w,2) for y in range(1-b,c,2)}
 cross={};miss=[]
 for idx,(n,p) in enumerate(boxes):
    w,b,c=seeds[n][0][:3]
    old=[p for p,t in timing[n].items() if t==9]
    for x,y in rings(n)[0]:
            if n!=2 and x==w+1 and all(max(abs(x-i),abs(y-j))>9 for i,j in old):continue
            if 0<x<w and -b<y<c:continue
            f=coord(p,(x,y))
            if any(q in high for q in neighbours(f)):continue
            if f not in owner:miss.append((n,x,y,f));continue
            r,a,e=owner[f]
            cross.setdefault((idx,r),set()).add((x,y,a,e))
 return cross,miss,boxes
def components(edges):
 D={}
 for a,b in edges:
    g=D.get(a,{a})|D.get(b,{b})
    for u in g:D[u]=g
 return {tuple(sorted(g)) for g in D.values()}
def check(k):
 v=tpl[k];lab=labels(v,sites(k));boxes=getboxes(k)
 high={p for p,t in lab.items() if t>=10 and p not in {(0,0),(1,-1),(2,0)}}
 origin=set()
 for idx,(n,p) in enumerate(boxes):
    w,b,c=seeds[n][0][:3]
    for xy,t in timing[n].items():
        if t>=10 and xy not in ((1,-1),(0,0)):
            f=coord(p,xy)
            assert f in high and lab[f]==t
            if t==10:origin.add(f)
    assert all(coord(p,(0,j)) in high for j in range(4-b,0,2)),(k,idx,n)
    if n in (1,3,9):assert coord(p,(0,0)) in high
    for j in range(3-b,0,2):assert any(x in high for x in neighbours(coord(p,(1,j))))
 assert origin=={p for p,t in lab.items()if t==10}
def variable(n):
    w,b,c=seeds[n][0][:3]
    t=timing[n]
    old={p for p in t if t[p]==9}
    def edge(x,y):return min(x,w-x,y+b,c-y)
    assert all(edge(*p)>=7 for p in t if t[p]==10)
    assert all(edge(*p)>=8 for p in old)
    can={u for p in t if t[p]==10 for u in neighbours(p)
           if t.get(u,-1)<10 and not any(t.get(r,-1)>10 for r in neighbours(u))}
    assert old<=can and min(edge(*u) for u in can)>=6
    return can

def rings(n):
    d=10
    x=timing[n]
    front={p for p in x if x[p]==d}
    fixed={p for p in x if x[p]>=d and p not in [(0,0),(1,-1)]}
    forbid={u for p in fixed for u in neighbours(p)}|fixed
    allowed={d:front}
    for step in range(d-1,-1,-1):
        fs={u for p in allowed[step+1] for u in neighbours(p)}
        allowed[step]=variable(n) if step==9 else fs-forbid
    return allowed

def grids(n,marks,mirror,deep):
    w,b,c=seeds[n][0][:3]
    t=timing[n]
    active=rings(n)
    assert min(min(i,w-i,b+j,c-j) for i,j in active[9])>=6
    def domain(i,j):
        if i and t.get((i,j),-1)>=10:return 64
        if i==0 and (2-b<j<=-2 or (n in (1,3,9) and j==0)):return 1<<6
        return 1+sum(1<<((s+1)//2) for s in range(1,10,2) if (i,j) in active[s])
    def pay(i,j):
        return int(0<i<w and -b<j<c and not (i==1 and 1-b<j<0))
    # At t=1, only sites touching a credited goal are needed.
    active[1]={p for p in active[1] if any(pay(*u) or u in marks for u in neighbours(p))}
    x=sorted(set(range(2,w,2))|{i for i,j in active[1]|active[3]})
    y=sorted(set(range(2-b,c,2))|{j for i,j in active[1]|active[3]})
    assert len(x)*2==x[-1]-x[0]+2 and len(y)*2==y[-1]-y[0]+2
    H,W=len(x),len(y)
    if n in (4,6,10,11,13,14,15,16):y.reverse()
    if mirror:x.reverse()
    def axis(a,i,d):return a[0]+(1 if a[1]>a[0] else -1)*(2*i-d)
    def at(i,j,d=0):return axis(x,i,d),axis(y,j,d)
    z=[domain(*at(i,j)) for j in range(W) for i in range(H)]
    found=set()
    for j in range(W+1):
        for i in range(H+1):
            p=at(i,j,1)
            base=pay(*p)
            f=[0,0]
            if p in marks:
                s,bit=marks[p]
                found.add(p)
                assert s==1-base
                f[s]=bit
            free=(n in (3,4) and p==(1,15) and not deep)
            if deep and n==4 and p[0]==3 and 3<=p[1]<=11:free=True
            if free:assert p not in marks and base
            z+=[int(f[0]!=0 or free),base+int(f[1]!=0)]+f
    assert found==set(marks)
    assert all(i in x and j in y for a in (1,3,5,7,9) for i,j in active[a])
    cut=(H-1)//2
    required=x.index(-2) if deep and n==5 else -1
    if required>=0:
        assert all(p[0]==-2 and any(u in marks for u in neighbours(p)) for p in rings(5)[1]
                   if any(u[0]==-3 and 3<=u[1]<=15 for u in neighbours(p)))
    return [H,W,seeds[n][0].F,cut if not mirror else H-1-cut,required],z

def dist(u,p):
    return max(abs(u[0]-p[0]),abs(u[1]-p[1]))

def erosion(n,goals):
    # Enumerate all i-increasing paths from each fixed origin, ignoring neighbours
    # outside this leaf. Record old goals that can no longer have distance D.
    r=rings(n)
    t=timing[n]
    w=seeds[n][0].W
    losses={p:set() for p in goals}
    counts=Counter()
    def visit(p,h,lost):
        if not h:
            if p in losses:
                counts[p]+=1
                losses[p].add(lost)
            return
        for u in neighbours(p):
            if u[0]!=p[0]+1 or u not in r[h-1]:continue
            gone=frozenset(q for q in neighbours(u) if t.get(q)==0) if h in (10,8,6,4) else frozenset()
            visit(u,h-1,lost|gone)
    if goals:
        for u in r[10]:
            if u[0]==w-9:visit(u,10,frozenset())
    assert set(counts)==set(goals)
    assert len(goals)<=15
    minimum={p:min(map(len,v))for p,v in losses.items()}
    assert all(l>=2 for l in minimum.values())
    # If 8+ old goals are lost, 15 is already below twice that loss.
    # Otherwise, retain only path losses minimal under set inclusion.
    states={frozenset()}
    for p,opts in losses.items():
        losses[p]={a for a in opts if not any(b<a for b in opts)}
        for a in losses[p]:
            states |= {z|a for z in states if len(z|a)<=7}
    for z in states:
        assert sum(any(a<=z for a in alts) for alts in losses.values())<=2*len(z)
    return minimum,counts

def examine():
    import csv
    from io import StringIO
    surviving=Counter()
    obstruction=Counter()
    near={}
    costs={}
    for n,t in timing.items():
        w=seeds[n][0].W
        old=[p for p in t if t[p]==9]
        near[n]=sorted(p for p in rings(n)[0] if p[0]==w+1 and min(dist(p,q) for q in old)>9)
        costs[n]=erosion(n,near[n])
    for k,h in enumerate(levels):
        if h!=7:continue
        lab=labels(tpl[k],sites(k))
        high={p for p,t in lab.items() if t>=10 and p not in {(0,0),(1,-1),(2,0)}}
        forbid=high|{q for p in high for q in neighbours(p)}
        for n,pa in getboxes(k):
            for p in near[n]:
                f=coord(pa,p)
                if not any(q in high for q in neighbours(f)):
                    surviving[n,p]+=1
            if n==2:
                assert costs[n][1][19,11]==1 and costs[n][0][19,11]==4
                assert timing[n][9,1]==10
                route=[coord(pa,(9+v,1+v)) for v in range(11)]
                assert route[1] not in high
                assert not any(q in high and lab[q]>10 for q in neighbours(route[1]))
                first=next((v for v in range(2,11) if route[v] in forbid),0)
                obstruction[first]+=1
                if not first:
                    assert lab[route[-1]]==0
                    gone={u for v in (1,3,5,7) for u in neighbours(route[v]) if lab.get(u)==0}
                    assert len(gone)==4
    assert obstruction=={9:40,10:149,0:3}
    print("Type 2 corner route, blocked at steps 9 and 10, unblocked:",obstruction[9],obstruction[10],obstruction[0])
    stream=StringIO(newline='')
    wr=csv.writer(stream,lineterminator='\n')
    wr.writerow(['type','W','goal_i','goal_j','old_min_distance','possible_first_j_at_i_W_minus_8',
                 'possible_start_j_at_i_W_minus_9','paths_in_local_test','min_old_goals_lost',
                 'copies_with_no_fixed_neighbour_at_goal','status'])
    kept=0
    launch=set()
    for n,t in timing.items():
        w=seeds[n][0].W
        for p in near[n]:
            first=sorted(u for u in variable(n) if dist(u,p)<=9)
            start=sorted(q for q in t if t[q]==10 and any(dist(u,q)==1 for u in first))
            assert start and first
            state='covered' if n==2 else ('candidate' if surviving[n,p] else 'blocked')
            if state=='candidate':
                kept+=1
                launch.update((n,u) for u in first)
            wr.writerow([n,w,*p,11,' '.join(str(u[1])for u in first),' '.join(str(u[1])for u in start),
                         costs[n][1][p],costs[n][0][p],surviving[n,p],state])
    print('Not excluded:',kept,'target types and',len(launch),'launch types')
    assert (len(surviving),kept,len(launch))==(96,94,19)
    assert all(not surviving[n,p] for n in (5,14)for p in near[n])
    assert not surviving[12,(21,-13)]
    print("Loss bound verified: E <= 2 times number of old goals lost; E > 0 implies at least two lost.")
    return stream.getvalue()

def patterns():
    print("Options",[len(variable(i))for i in seeds])
    assert sum(len(variable(i)) for i in seeds)==79
    assert sum(list(t.values()).count(9) for t in timing.values())==35
    ports=out=0
    for n,t in timing.items():
        w,b,c=seeds[n][0][:3]
        old=[p for p in t if t[p]==9]
        start=[p for p in t if t[p]==10]
        dist=lambda x,y:max(abs(x[0]-y[0]),abs(x[1]-y[1]))
        far=[p for p in rings(n)[0] if p[0]==w+1 and min(dist(p,u) for u in old)>9]
        for p in far:
            assert min(dist(p,u) for u in old)==11
            assert all(u[0]==w-9 for u in start if dist(p,u)<=10)
        launch=sorted(u[1] for u in variable(n) if any(dist(p,u)<=9 for p in far))
        assert all(u[0]==w-8 for u in variable(n) if any(dist(p,u)<=9 for p in far))
        out+=len(far);ports+=len(launch)
        if far:print("Far side",n,"W",w,"goals",len(far),"launch j",launch)
    assert (out,ports)==(119,25)
    print("Total far-side sites",out,"launches",ports)
    inventory=Counter()
    paired=0
    for k,l in enumerate(levels):
        if l==1:assert min(map(int,trees[k][2:4]))>=-2
        if l>0:
            left,right,dl,dr=map(int,trees[k][:4])
            assert tpl[k].D-max(tpl[left].B+2+dl,tpl[right].B+dr)>10
        if l!=7:continue
        check(k)
        E,miss,boxes=see(k)
        assert not miss
        assert len(boxes)==128
        pairs=components(E)
        paired+=sum(map(len,pairs))
        for g in sorted(pairs):
            types=tuple(boxes[i][0] for i in g)
            con=tuple((g.index(i),g.index(j),tuple(sorted(e)))
                      for (i,j),e in sorted(E.items()) if i in g)
            inventory[types,con]+=1
    assert levels.count(7)==15 and paired==1920 and len(inventory)==14
    print('Groups',levels.count(7),'leaf occurrences',128*levels.count(7),
          'with interfaces',paired,'patterns',len(inventory))
    # The two far corners can be collected locally whenever not blocked.
    # The 4,5 edge is split according to whether a path reaches i=-3.
    jobs=[]
    for (types,con),cnt in inventory.items():
        if 5 in types:
            assert types==(4,5)
            assert con==((0,1,tuple((-1,j,1,j) for j in range(3,16,2))),
                         (1,0,tuple((i,j,-i,j) for i in (-3,-1) for j in range(3,16,2))))
        for deep in ([False,True] if 5 in types else [False]):
            edges=[]
            for i,j,es in con:
                keep=[]
                for x,y,a,b in es:
                    if not deep and types[j] in (3,4) and (a,b)==(1,15):continue
                    if types[i]==5 and x==-3 and (not deep or y<=11):continue
                    keep.append((x,y,a,b))
                if keep:edges.append((i,j,keep))
            jobs.append((types,edges,cnt,deep))
    return jobs

def certify(binary,inventory,mirror):
    stats=[0,0,0]
    results={}
    def compute(n,parent,children):
        marks={}
        desc=[len(parent),len(children)]
        for j,items in enumerate([parent]+[c for c,t in children]):
            if j:desc.extend([len(items)]+children[j-1][1])
            for p,mode in items:
                assert p not in marks
                marks[p]=mode,1<<len(marks)
        header,body=grids(n,marks,mirror,deep)
        payload=' '.join(map(str,header+desc+body))+'\n'
        if payload in results:return results[payload]
        raw=subprocess.run([binary],input=payload,text=True,stdout=subprocess.PIPE,check=True).stdout
        peak,total,subcount,*ans=map(int,raw.split())
        assert len(ans)==1<<len(parent)
        assert ans[0]==0
        for q,w in enumerate(ans):
            for b in range(len(parent)):
                if not q>>b&1:assert w<=ans[q|1<<b]<=w+1
        stats[0]=max(stats[0],peak)
        stats[1]+=total
        stats[2]=max(stats[2],subcount)
        results[payload]=ans
        return ans

    fingerprints=[]
    for types,con,cnt,deep in inventory:
        links=[{}for n in types]
        for i,j,es in con:
            for x,y,a,b in es:
                links[i].setdefault(j,[]).append(((x,y),1))
                links[j].setdefault(i,[]).append(((a,b),0))
        assert sum(map(len,links))==2*(len(types)-1)
        called=set()
        def dfs(i,prev):
            assert i not in called
            called.add(i)
            sub=[(links[i][j],dfs(j,i)) for j in sorted(links[i])if j!=prev]
            ans=compute(types[i],links[i].get(prev,[]),sub)
            fingerprints.append(ans)
            return ans
        root=max(range(len(types)),key=lambda i:(types[i] in (15,5),len(links[i]),types[i]==2))
        out=dfs(root,-1);assert out==[0] and len(called)==len(types)
        if not mirror:print('Group',types,'deep' if deep else 'standard','copies',cnt,'total',sum(seeds[n][0].F for n in types),'extra 0')
    print('Reverse' if mirror else 'Forward','tables',len(results),'max frontier',stats[0],
          'sum of frontiers',stats[1],'max cached',stats[2])
    return fingerprints

def small_tests(binary):
    # Direct enumeration independent of the frontier recurrence and cut bound.
    import random
    rng=random.Random(9703)
    trials=120
    count=0
    positive=forced=0
    for case in range(trials):
        h,w=3+rng.randrange(2),2+rng.randrange(2)
        if case%4==0:h=w=3
        cells=[(i,j)for j in range(w)for i in range(h)]
        faces=[(i,j)for j in range(w+1)for i in range(h+1)]
        domains=[rng.choice([(0,1),(0,2),(0,3),(0,4),(0,1,2),(5,),(6,),(0,1,2)]) for _ in cells]
        # A guaranteed option for receiving a sequence of steps in some tests.
        if case%3==0:domains[:5]=[(0,1),(0,2),(0,3),(0,4),(0,5)]
        anchor=rng.choice(cells)
        domains[cells.index(anchor)]=(5,)
        if case%4==0:
            domains=[(5,),(0,4),(0,3),(0,),(0,),(0,2),(0,),(0,),(0,1)]
        required=2 if case%4==0 else (-1 if case%2 else 0)
        t=rng.randrange(5)
        bits={p:(rng.randrange(2),1<<r) for r,p in enumerate(rng.sample(faces,7))}
        local={p:(1-bits[p][0] if p in bits else rng.randrange(2)) for p in faces}
        child=rng.choice([[0,1,1,1],[0,0,1,1],[0,0,0,1]])
        other=rng.choice([[0,1,1,2],[0,0,1,1],[0,0,0,1]])
        data=[h,w,t,rng.randrange(1,h-1),required,3,2,2]+child+[2]+other
        data+=[sum(1<<l for l in d) for d in domains]
        for p in faces:
            mode,flag=bits.get(p,(0,0))
            data+=[int(bool(flag) and not mode),int(local[p] or mode),
                   flag if not mode else 0,flag if mode else 0]
        result=[0]*8
        edges={p:[i for i,(r,c)in enumerate(cells) if 0<=p[0]-r<=1 and 0<=p[1]-c<=1]for p in faces}
        for vals in product(*domains):
            count+=1
            if required>=0 and 1 not in vals[required::h]:continue
            needed={i for i,a in enumerate(vals)if 1<=a<=4}
            points=0;tag=0
            for p,adj in edges.items():
                a={vals[i] for i in adj}-{0}
                hi=max(a,default=0)
                if a=={hi-1,hi}:needed.difference_update(i for i in adj if vals[i]==hi-1)
                points+=int(hi==1 and local[p])
                if p in bits and hi==bits[p][0]:tag|=bits[p][1]
            if needed:continue
            for ask in range(8):
                result[ask]=max(result[ask],points+child[(tag>>3)&3]+other[tag>>5]+bin(ask&tag).count('1')-t)
        actual=subprocess.check_output([binary],input=' '.join(map(str,data))+'\n',text=True)
        assert list(map(int,actual.split()[3:]))==result
        positive+=int(max(result)>0)
        forced+=int(max(result)>0 and required>=0)
    print('Tiny cases',trials,'assignments',count,'positive cases',positive,'positive with required row',forced)
    assert forced>0


if __name__=='__main__':
    ratio,rows=witness('pivot96.txt',96,5)
    assert ratio==Fraction(9379238933544849303500589219895,46251170313103538705905221260376)
    assert len(leaves)==16 and set(leaves)==rows
    inventory=patterns()
    assert examine()==Path("routes.csv").read_text()
    with tempfile.TemporaryDirectory() as folder:
        binary=str(Path(folder)/'sweep')
        subprocess.run(['g++','-O3','-std=c++17','sweep.cpp','-o',binary],check=True)
        small_tests(binary)
        reverse=certify(binary,inventory,True)
        assert reverse==certify(binary,inventory,False)
    print('Verified. The boundary tables agree in both directions.')
