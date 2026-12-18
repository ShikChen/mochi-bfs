"""Decode the optimal witnesses and check complete eight- and 32-tile boards."""
from certify import best
from replay import *

witnesses={}
for line in Path('boards.txt').read_text().splitlines():
    a,b,x,y,s,t=line.split()
    a,b,x,y=map(int,(a,b,x,y))
    assert x+y==best[a,b]
    witnesses.setdefault((a,b),[]).append((x,y,s,t))
assert set(witnesses)==set(best)

def draw(ix,s):
    n,B=keys[ix]
    g,pos=data(n,B)
    h,w=g[:2]
    assert len(s)==(h+1)*w
    col=[s[j*(h+1):(j+1)*(h+1)] for j in range(w)]
    if pos(h,0)[1]<pos(h,1)[1]:col.reverse()
    d={pos(i,j):int(q) for j,row in enumerate(col)for i,q in enumerate(row)if int(q)}
    rel={p:2*v-3 for p,v in d.items()}
    for i,f in enumerate(g[4+h*w:]):
        if not f:continue
        p=pos(i%(h+1),i//(h+1),1)
        A={d[u]for u in neighbours(p)if u in d}
        if A=={1}:rel[p]=-2
        if A and max(A)==min(A)+1:rel[p]=max(A)*2-4
    return rel
def build(k,z,variant=0,record=None):
    ((a,b,u,v),P),=analyze(k,z).items()
    x,y,s1,s2=witnesses[a,b][variant] if record is None else record
    keep={p:t for p,t in labels(tpl[k],sites(k)).items()if t>=10}
    S={u:s1,v:s2}
    shared={q for i,j,q in P}
    edge={}
    for j,((n,path),key)in enumerate(zip(getboxes(k),boxes2(k,z))):
        ix=keys.index(key)
        d=draw(ix,S[j]) if j in S else tile(ix)
        assert list(d.values()).count(-2)=={u:x,v:y}.get(j,caps[ix])
        active={coord(path,p) for p in d if p[0]==seeds[n][0].W}
        if j in S:
            edge[j]=active
            assert active<=shared
        else:assert not active
        for p,t in d.items():
            q=coord(path,p)
            if q in keep:assert q in shared and keep[q]==t
            keep[q]=t
    assert edge[u]==edge[v]
    if a==b==7 and record is None:
        assert {i for i,j,q in P if q in edge[u]}=={-6,-2,2,6}
    A=set(keep)-{(0,0)}
    sh,actual=check_board(k,z,A,base(k,z)-caps[a]-caps[b]+x+y)
    assert all(actual[p]==t+2 for p,t in keep.items())
    return sh,A

def combine(k,z):
    if levels[k]==3:return build(k,z)
    L,A=combine(*sub(k,z)[0])
    R,B=combine(*sub(k,z)[1])
    a,b=map(int,trees[k][2:4])
    s=join(L,R,a,b)
    keep=unfold(L,R,a,b,A,B)
    sh,_=check_board(k,z,keep,L.F+R.F)
    assert sh==s
    return sh,keep

def test():
    geometry()
    getcontext().prec=48
    scores={}
    for k,z in sorted(groups(3)):
        (a,b,u,v),=analyze(k,z)
        for variant in range(len(witnesses[a,b])):
            sh,A=build(k,z,variant)
            print('Eight',k,z,a,b,variant,'original/closed/one/all',tpl[k].F,base(k,z),base(k,z)+bool(options(k,z)),sh.F)
            scores[k,z]=sh.F
    for k,z in sorted(groups(5)):
        sh,A=combine(k,z)
        assert sh.F==sum(scores[t]*m for t,m in pair(k,z,3).items())
        print('Group32',k,z,sh.F)
    # Allow one known move ACROSS two eight-tile groups at node 23.
    # Recheck the changed board in full before counting the extra point.
    assert levels[23]==5 and not any(k==23 and z for (k,z) in groups(5))
    v,A=combine(23,0)
    changed,_=check_board(23,0,A^flip,v.F+1)
    assert (v.F,changed.F)==(1743,1744)
    print('Cross-group',23,v.F,changed.F)
    F=C=N=U=E=0
    for k in roots:
        row=pair(k,0,3)
        assert sum(row.values())==2**93
        f=tpl[k].F
        c=sum(base(*t)*m for t,m in row.items())
        n=sum((base(*t)+bool(options(*t)))*m for t,m in row.items())
        u=sum(scores[t]*m for t,m in row.items())
        assert c<n<u<f
        print('Root',k,f,c,n,u)
        F+=f;C+=c;N+=n;U+=u
        E+=u+pair(k,0,5)[23,0]
    w,b,_=map(int,Path('pivot96.txt').read_text().splitlines()[0].split())
    for t in [F,C,N,U,E]:
        print('Count/ratio/density',t,Decimal(t)*100/F,Decimal(t)*100/(8*w*b))
    print('New density',Fraction(U,8*w*b))
    print('Cross-group density',Fraction(E,8*w*b))
    print('Increases',U-N,E-U)
    assert U==36533457901718092194191279525504

if __name__=='__main__':
    validate()
    test()
