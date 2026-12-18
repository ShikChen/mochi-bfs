"""Exact compatibility of two sets of words on the common edge."""
from replay import *

# Empty, mutually complementary, or both able to supply the site.
compatible=((0,0),(1,3),(3,1),(2,4),(4,2),(3,3),(4,4))
threshold={1:46,3:49,6:62,7:61,21:57,23:65}
best={(1,21):107,(3,7):113,(6,7):124,(6,23):129,(7,7):124,(7,21):120,(7,23):128}

def compile_words(tmp):
    exe=Path(tmp).resolve()/'words'
    subprocess.run(['g++','-O3','-std=c++17','-march=native','words.cpp','-o',exe],check=True)
    return exe

class Words:
    def __init__(self,exe,raw):
        p=subprocess.run([exe],input=' '.join(map(str,raw))+'\n',text=True,capture_output=True)
        assert p.returncode==0,p.stderr
        self.stats=p.stderr.strip()
        it=(tuple(map(int,row.split()))for row in p.stdout.splitlines())
        m,n,self.w=next(it)
        self.roots=dict(next(it)for _ in range(m))
        self.arcs=[None,None]+list(it)
        assert len(self.arcs)==n+1 and len(self.roots)==m
        count=[0,1]
        for arc in self.arcs[2:]:
            assert len(arc)==5 and 0<=min(arc)<=max(arc)<len(count)
            count.append(sum(count[t] for t in arc))
        self.count={k:count[t]for k,t in sorted(self.roots.items())}

    def project(self,k,w):
        # At score >= k, collect all possible opposite digits per position.
        # Ignore dependencies between positions ONLY during this filtering.
        state={t for v,t in self.roots.items() if v>=k}
        masks=[]
        for _ in range(self.w):
            masks.append(sum(1<<i for i in {i for x in state for i,j in compatible if self.arcs[x][j]}))
            state={j for x in state for j in self.arcs[x]if j}
        assert state=={1} and abs(w-self.w)<=1
        return (masks+[1])[:w]

def instance(ix,score,masks):
    g,pos=data(*keys[ix])
    h,w=g[:2]
    assert len(masks)==w
    x=4+h*w
    # Scan in increasing local y. The output word is read in decreasing y.
    order=sorted(range(w),key=lambda j:pos(h,j)[1])
    raw=[h+1,w,score,4]
    for j in order:
        assert g[4+(j+1)*h-1] in (7,15)
        raw.extend(g[4+j*h:4+(j+1)*h]+[7])
    for j in range(w+1):
        u=j if order[0]==0 else w-j
        raw.extend(g[x+u*(h+1):x+(u+1)*(h+1)]+[-1])
    return raw+masks[::-1]

@lru_cache(None)
def coordinates(ix):
    g,pos=data(*keys[ix])
    h,w=g[:2]
    return sorted([pos(h,j)[1]for j in range(w)],reverse=True)

def solutions(A,B,k,l):
    # All matched pairs at exact scores k,l. An unmatched last site must be zero.
    assert abs(A.w-B.w)<=1
    def walk(x,y,s,t):
        if not x or not y:return
        if x==1 or y==1:
            if x!=1 and A.arcs[x][0]!=1:return
            if y!=1 and B.arcs[y][0]!=1:return
            yield s.ljust(A.w,'0'),t.ljust(B.w,'0')
            return
        for i,j in compatible:
            yield from walk(A.arcs[x][i],B.arcs[y][j],s+str(i),t+str(j))
    yield from walk(A.roots.get(k,0),B.roots.get(l,0),'','')

def check_edges(exe):
    assert set(rows())==set(best)
    tables={}
    def run(ix,l,masks):
        key=ix,l,tuple(masks)
        if key not in tables:
            R=Words(exe,instance(ix,l,masks))
            tables[key]=R
            print('Side',ix,l,masks,R.count,'resources',R.stats,flush=True)
        return tables[key]
    T={i:run(i,l,[31]*len(coordinates(i)))for i,l in threshold.items()}
    assert T[7].count=={65:7968,64:34671,63:131958,62:385389,61:958965}
    for (a,b),cap in sorted(best.items()):
        U,V=coordinates(a),coordinates(b)
        assert set(zip(U,V))==rows()[a,b]
        for k,z in groups(3):
            ((x,y,u,v),g),=analyze(k,z).items()
            if (x,y)==(a,b):assert {(j,r) for j,r,q in g}==set(zip(U,V))
        # Check every split at or above the first forbidden total.
        # For pair (7,7) retain all ties at 124 as well.
        target=cap+int(a!=b)
        hits={}
        for k in range(target-max(T[b].roots),max(T[a].roots)+1):
            for l in range(target-k,max(T[b].roots)+1):
                if a==b and k<l:continue
                A,B=T[a],T[b]
                if k<threshold[a]:
                    assert l>=threshold[b]
                    if not l in B.roots:continue
                    A=run(a,k,B.project(l,len(U)))
                elif l<threshold[b]:
                    if not k in A.roots:continue
                    B=run(b,l,A.project(k,len(V)))
                it=solutions(A,B,k,l)
                if k+l>cap:assert next(it,None) is None,(a,b,k,l)
                else:
                    words=list(it)
                    if words:hits[k,l]=words
                print('Split',a,b,k,l,len(hits.get((k,l),[])))
        if a==b:
            assert {k:len(v)for k,v in hits.items()}=={(65,59):4,(62,62):8}
            for key,records in hits.items():
                masks={frozenset(y for y,s in zip(U,u)if s!='0')for u,v in records}
                assert all(set(u+v)<=set('013') for u,v in records)
                assert masks=={frozenset([-6,-2,2,6]+extra)for extra in [[],[-4],[4],[-4,4]]}
                print('All ties',key,sorted(records))
        print('Certified',a,b,caps[a]+caps[b],cap,flush=True)
    print('Number of tables',len(tables))

if __name__=='__main__':
    validate()
    geometry()
    with tempfile.TemporaryDirectory()as tmp:
        from verify import compile_solver,solve
        exe=compile_solver(tmp)
        for ix,key in enumerate(keys):
            g,_=data(*key)
            g[2]=caps[ix]
            score=solve(exe,g,1)[0]
            assert score==caps[ix]
            print('Closed',ix,score)
        check_edges(compile_words(tmp))
    from boards import test
    test()
    print('All assertions passed.')
