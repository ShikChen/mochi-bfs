"""Recover explicit boards. Compare every admissible optimal gate against BFS."""
from tiles import *
from decimal import Decimal,getcontext
from verify import score_pair,bonus

ports={}
for line in Path('gates.txt').read_text().splitlines():
    ix,y,h,s=line.split()
    ports[int(ix),int(y),int(h)]=s
# Entry (left key, right key, left coordinate, right coordinate, direction).
winners={(3,7,-8,-8,0),(3,7,-2,-2,1),(3,7,6,6,0),
         (7,7,-2,-2,0),(7,7,-2,-2,1),(7,21,-8,-8,1),
         (7,23,-10,-10,0),(7,23,-4,-4,1),(7,23,-2,-2,0),
         (6,23,-10,-10,0)}
def tile(ix,portal=None):
    n,B=keys[ix]
    g,pos=data(n,B)
    h,w=g[:2]
    s=layouts[ix] if portal is None else ports[(ix,)+portal]
    assert len(s)==h*w and all(g[4+i]>>int(q)&1 for i,q in enumerate(s))
    d={pos(i%h,i//h):int(q)for i,q in enumerate(s)if int(q)}
    if portal is not None:d[seeds[n][0].W,portal[0]]=1
    rel={p:2*v-3 for p,v in d.items() if p[0]<seeds[n][0].W}
    for i,f in enumerate(g[4+h*w:]):
        if not f:continue
        p=pos(i%(h+1),i//(h+1),1)
        a={d[u] for u in neighbours(p)if u in d}
        if a=={1}:rel[p]=-2
        if a and max(a)==min(a)+1:rel[p]=max(a)*2-4
    if portal is None:assert list(rel.values()).count(-2)==caps[ix]
    return rel

def options(k,z):
    ((a,b,u,v),p),=analyze(k,z).items()
    return [(u,v,q,j,r,e)for j,r,q in p for e in (0,1) if (a,b,j,r,e)in winners]

def check_board(k,z,A,expected):
    v=tpl[k]
    before=labels(v,sites(k))
    sh=bfs(*v[:3],A)
    assert sh.D==v.D+2 and sh.F==expected and sh.bits&z==z,(k,z,sh,expected)
    after=labels(sh,A)
    assert {p:t for p,t in before.items()if t>=10}=={p:t-2 for p,t in after.items()if t>=12}
    # Keep the entrance cells required by the long fork.
    assert (3,-1)in A and (3,1)not in A and (4,2)not in A
    return sh,after

@lru_cache(None)
def base(k,z):
    return sum(caps[keys.index(key)]for key in boxes2(k,z))

def octet(k,z,choice=None):
    assert levels[k]==3
    keep={p:t for p,t in labels(tpl[k],sites(k)).items()if t>=10}
    spec={}
    if choice is not None:
        u,v,q,y,r,e=choice
        assert q not in keep
        keep[q]=-1
        spec={u:(y,e),v:(r,1-e)}
    for j,((n,path),key)in enumerate(zip(getboxes(k),boxes2(k,z))):
        assert key[0]==n
        for p,t in tile(keys.index(key),spec.get(j)).items():
            q=coord(path,p)
            assert q not in keep
            keep[q]=t
    A=set(keep)-{(0,0)}
    sh,actual=check_board(k,z,A,base(k,z)+int(choice is not None))
    assert all(actual[p]==t+2 for p,t in keep.items())
    return sh,A

flip={(57,19),(58,18),(60,16),(74,2),(74,4),(75,-3),(76,-2),(76,2),(78,0),(79,1)}
def combo(k,z,extra=True):
    if levels[k]==3:
        opts=options(k,z)
        return octet(k,z,opts[0] if opts else None)
    (l,x),(r,y)=sub(k,z)
    L,A=combo(l,x,extra)
    R,B=combo(r,y,extra)
    a,b=map(int,trees[k][2:4])
    sh=join(L,R,a,b)
    sites0=unfold(L,R,a,b,A,B)
    if extra and k==23:
        assert levels[k]==5 and z==0
        sites0^=flip
        sh=sh._replace(F=sh.F+1)
    out,lab=check_board(k,z,sites0,sh.F)
    return out,sites0
def geometry():
    for k,z in groups(2):
        v=tpl[k];lab=labels(v,sites(k))
        front=set()
        for n,path in getboxes(k):
            for u,t in timing[n].items():
                if t<10 or u in ((1,-1),(0,0)):continue
                p=coord(path,u)
                assert lab[p]==t
                if t==10:front.add(p)
        assert front=={p for p,t in lab.items()if t==10}
    for k,z in groups(3):
        boxes=getboxes(k)
        for (a,b,u,v),P in analyze(k,z).items():
            assert {u,v}=={2,6}
            for j,r,q in P:
                nb=set()
                for ix,i,y in [(a,u,j),(b,v,r)]:
                    n,path=boxes[i]
                    w=seeds[n][0].W
                    assert n==keys[ix][0] and coord(path,(w,y))==q
                    nb.update(coord(path,(w-1,y+t))for t in [-1,1])
                    g,pos=data(*keys[ix]);h,d=g[:2]
                    assert all(2<=g[4+h*m+h-1]<16 for m in range(d))
                assert nb==set(neighbours(q))
    # The three special corners of a parent map to the correct child positions.
    for k,h in enumerate(levels):
        if h<3:continue
        (l,s,_),(r,t,_)=ch[k]
        for pos,(which,i) in zip(special(tpl[k]),[(1,2),(0,2),(0,3),(0,4),(1,4)]):
            node,u,sgn=ch[k][which]
            assert pos==coord(((u,sgn),),special(tpl[node])[i])
        assert tpl[k].D-max(s+int(trees[k][2]),t+int(trees[k][3]))>12

def totals():
    getcontext().prec=46
    F=C=N=E=0
    for k in roots:
        f=tpl[k].F
        c=sum(caps[keys.index(t)]*v for t,v in hist(k,0).items())
        e=sum(bonus(t[0])*v for t,v in hist(k,0).items())
        n=c+sum(v for (j,z),v in pair(k,0,3).items()if options(j,z))
        extra=pair(k,0,5)[23,0]
        assert sum(hist(k,0).values())==2**96
        print('Root',k,f,c,n,n+extra,e)
        print('Necessary fraction',Decimal(46*(f-c)-e)/(45*f))
        assert (46*(f-c)-e)*10**9>30785586*45*f
        assert c*10**9<969790758*f
        F+=f;C+=c;N+=n;E+=n+extra
    w,b,_=map(int,Path('pivot96.txt').read_text().splitlines()[0].split())
    for x in [F,C,N,E]:
        print('Aggregate',x,'ratio',Fraction(x,F),Decimal(x)*100/F)
        print('Density',Fraction(x,8*w*b),Decimal(x)*100/(8*w*b))
    print('Bridge and extra counts',N-C,E-N)
def check(T=None):
    geometry()
    if T is not None:
        W=set()
        for (a,b),P in rows().items():
            for j,r in P:
                x,y=score_pair(T,a,b,j,r,1)
                if x>caps[a]+caps[b]:W.add((a,b,j,r,1))
                if y>caps[a]+caps[b]:W.add((a,b,j,r,0))
        assert W==winners
    tested=0
    for k,z in groups(3):
        sh,A=octet(k,z)
        for choice in options(k,z):
            octet(k,z,choice)
            tested+=1
        print('Eight tiles',k,z,tpl[k].F,sh.F,len(options(k,z)))
    print('Gate choices verified',tested)
    for k,z in groups(5):
        v,A=combo(k,z)
        print('32 tiles',k,z,tpl[k].F,v.F)
    totals()
if __name__=='__main__':
    validate()
    check()
