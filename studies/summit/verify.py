"""Independent verifier. Only uses Python's standard library."""
from collections import Counter
from pathlib import Path
from decimal import Decimal, getcontext
from fractions import Fraction

if not __debug__:
    raise RuntimeError("Do not disable assertions")
getcontext().prec=55
old=Fraction(9379238933544849303500589219895,46251170313103538705905221260376)
new=Fraction(1875540489953098994293643422263,9248718647319666452716314411088)
upper=Fraction(919958153,4000000000)

def pct(r):
    return Decimal(100*r.numerator)/r.denominator

def cart(i,j):
    assert not (i+j)%2
    return (i+j)//2,(i-j)//2

def adjacent(p):
    x,y=p
    yield x,y+1
    yield x+1,y
    yield x,y-1
    yield x-1,y

def audit(W,B,C,P):
    assert min(W,B,C)>=8 and W%2==B%2==C%2==0
    assert all(0<i<W and -B<j<C and (i+j)%2==0 for i,j in P)
    assert {(i,j) for i,j in P if i<=2 and j<=2}=={(1,-1),(2,0)}
    unvisited={cart(*z)for z in P}
    now={(0,0)}
    profile=[]
    while now:
        profile.append(len(now))
        now={u for v in now for u in adjacent(v) if u in unvisited}
        unvisited-=now
    assert not unvisited and len(profile)%2==0
    flags=((1,3) not in P,(3,-1) in P and P.isdisjoint([(3,-3),(3,1),(4,2)]),
           (3,1-B) not in P,(W-1,1-B) not in P,(W-1,C-1) not in P)
    return (W,B,C,len(profile)-1,profile[-1],flags),profile

def decode(s):
    w,b,c,h=s.split()
    w,b,c=map(int,(w,b,c))
    p=set()
    n=int(h,16)
    m=0
    for i in range(w-1,0,-1):
        for j in range(c-1,-b,-1):
            if (i+j)%2:continue
            if n&1:p.add((i,j))
            n>>=1
            m+=1
    assert n==0 and 4*len(h)-m in range(4)
    return audit(w,b,c,p)[0],p

def stem(s,t,l,r):
    # Build in Cartesian coordinates, checking every occupied edge.
    last=max(s+l,t+r)
    marks={cart(i,0):i for i in range(0,last+1,2)}
    for u,e,sign in [(s,l,-1),(t,r,1)]:
        marks[cart(u+e+1,sign)]=u+e+1
        marks[cart(u-2 if e==-4 else u,2*sign)]=u+e+2
    for i in range(1,last,2):
        if cart(i,-1) in marks or cart(i,1) in marks:continue
        a,b=cart(i,-1),cart(i,1)
        choose=a if all(marks.get(v,i+1) in (i-1,i+1)for v in adjacent(a))else b
        marks[choose]=i
    for z,d in marks.items():
        near={marks[v]for v in adjacent(z)if v in marks}
        assert near<={d-1,d+1} and (d==0 or d-1 in near)
    return {(x+y,x-y)for x,y in marks if x or y}

def combine(A,B,l,r,points=None):
    w,b,c,d,f,alpha=A
    x,t,y,z,g,beta=B
    s=b+2
    assert s-t in (0,2) and t>=12 and s+c==t+y
    assert s+l+d==t+r+z
    end=max(s+l,t+r)
    for u,k,flags in [(s,l,alpha),(t,r,beta)]:
        assert k in (0,-2,-4) and (k!=-4 or flags[1])
        assert end<=u or end==u+2 and flags[0]
    h=beta[2],alpha[2],alpha[3],alpha[4],beta[4]
    answer=(s+c,w,x,s+l+d,f+g,h)
    if points is None:
        stem(s-t+12,12,l,r)
        return answer,None
    board=stem(s,t,l,r)
    for u,sign,child in [(s,-1,points[0]),(t,1,points[1])]:
        for i,j in child-{(1,-1),(2,0)}:
            q=(u+j,sign*i)
            assert q not in board
            board.add(q)
    assert audit(s+c,w,x,board)[0]==answer
    return answer,board

def check(name,height,seeds,extra=None,hole=None,limit=6):
    top,roots,*rows=Path(name).read_text().splitlines()
    W,B,K=map(int,top.split())
    roots=list(map(int,roots.split()))
    assert len(rows)==K and len(roots)==8 and min(roots)>=0 and max(roots)<K
    arcs=[]
    state=[]
    level=[]
    cases=Counter()
    def materialize(j):
        if not arcs[j]:return decode(rows[j])[1]
        a,b,l,r=arcs[j]
        return combine(state[a],state[b],l,r,(materialize(a),materialize(b)))[1]
    checked=0
    for j,row in enumerate(rows):
        if row=='?':
            assert hole is not None
            v=hole
            k=0
            arcs.append(())
        elif row.endswith(' +'):
            a,b,l,r=map(int,row.split()[:-1])
            assert 0<=a<j and 0<=b<j and level[a]==level[b]
            k=level[a]+1
            v,_=combine(state[a],state[b],l,r)
            arcs.append((a,b,l,r))
            cases[state[a][1]+2-state[b][1],l,r]+=1
        else:
            assert row in seeds
            v,_=decode(row)
            k=0
            arcs.append(())
        state.append(v)
        level.append(k)
        if k==0 and row!='?':checked+=1
        if k>0 and k<=limit and hole is None:
            materialize(j)
            checked+=1
    mul=Counter(roots)
    for j in reversed(range(K)):
        assert mul[j]>0
        for a in arcs[j][:2]:mul[a]+=mul[j]
    assert sum(mul[j]for j in range(K)if level[j]==0)==8*2**height
    D=state[roots[0]][3]
    for m,j in enumerate(roots):
        assert level[j]==height
        assert state[j][:4]==(W-2*(m%2),B-2*(m//2%2),B-2*(m//4),D)
    scores=[state[j][4]for j in roots]
    r=Fraction(sum(scores),8*W*B)
    count=sum(mul[j]for j in range(K)if rows[j]==extra)
    print(Path(name).name,'roots',W,B,D,'nodes',K,'BFS nodes',checked,'distinct seeds',level.count(0),'special copies',count)
    print('counts',*scores,'total',sum(scores))
    print('ratio',r,'percent',pct(r))
    return r,count

if __name__=='__main__':
    seeds=Path('leaves96.txt').read_text().splitlines()
    assert len(seeds)==16
    for i in range(2):
        src=Path('only%d.txt'%i).read_text().splitlines()
        assert src[:-1]==seeds
        for row in [src[15 if i==0 else 2],src[-1],Path('small%d.txt'%i).read_text()]:
            v,P=decode(row)
            a,profile=audit(*v[:3],P)
            print('BFS',a,'peak',max(profile),'first peak round',profile.index(max(profile))+1)
            assert max(profile)==v[4]
        for h in [21,96]:
            r,count=check('one%d-%d.txt'%(i,h),h,set(src),src[-1])
            assert r==(new if h==96 else Fraction(62051585,305990544))
            assert r>old and count>0
    print('gain in percentage points',pct(new-old))
    print('gap in percentage points',pct(upper-new))
    print('remaining to 20.28%',pct(Fraction(507,2500)-new))
    print('All independent checks passed.')
