"""Node 29. Compute two arms, then the optimum for every subset of 77 sites in the full frame."""
from maker import *
from subsets import edge,must,ways,records,layout
from boards import build
from frame import frame
edge=edge+[-12]

def compile_all(tmp):
    out={}
    for name in ['words','turn','relay','pocket','fold']:
        out[name]=Path(tmp).resolve()/name
        subprocess.run(['g++','-std=c++17','-O3','-march=native',name+'.cpp','-o',out[name]],check=True)
    return out

def run(exe,kind,tag,x):
    A=Words(exe[kind],x)
    print(kind,tag,A.count,'states',A.stats,flush=True)
    return A

def pocket(exe,init):
    x=pocket_raw(init)
    p=subprocess.run([exe['pocket']],input=' '.join(map(str,x))+'\n',text=True,capture_output=True)
    assert p.returncode==0,p.stderr
    return {int(k):int(v) for k,v in map(str.split,p.stdout.splitlines())}

def arm(exe):
    C=[]
    for leaf,second,third in [(0,12,14),(1,17,15)]:
        A=run(exe,'words',leaf,left(leaf,4+leaf,caps[leaf]-3))
        B=run(exe,'turn',second,turn(second,leaf,A))
        T=run(exe,'relay',third,relay(third,second,B))
        C.append(T)
    def table(i):
        return {k-2-i:set(words(C[i],k))for k in C[i].roots}
    assert table(0)==table(1)
    print('Same arm table',sorted((k,len(v))for k,v in table(0).items()))
    T=pocket(exe,supplies(C[0],2))
    print('Patch records',len(T),'best',max(T.values()))
    assert len(T)==3198 and max(T.values())==18
    return pack(T)

def limit(S):
    if must<=S:return 124
    if -2 in S or any(t<=S for t in ways):return 123
    return 122

def support(s):
    return frozenset(y for y,c in zip(edge,s)if c!='0')

def upper(exe,cost):
    def solve(t,masks=None):
        if masks is None:masks=[31]*14
        print('Masks',masks,flush=True)
        return run(exe,'fold',t,fold(t,cost,masks))
    A=solve(61)
    assert max(A.roots)==66 and edge==list(range(14,-13,-2))
    # A score already includes the left partner's maximum compatible score.
    # Normalize by subtracting the three noncentral baseline contributions.
    # Consider all pairs with k >= l and k+l >= 123.
    for k in range(62,67):
        tables={61:A}
        if k>=64:
            n=57 if k==66 else 124-k
            tables[n]=solve(n,A.project(k,14))
        if k in (63,64,65):
            # At total 123, only words with a previously losing mask can matter.
            if k<65:
                masks=A.project(k,14)
                masks[edge.index(-2)]=1
            else:
                possible=[s for s in words(A,k)if limit(support(s))==122]
                assert possible
                masks=[sum(1<<i for i in set(i for i,j in compatible if str(j)in col))for col in zip(*possible)]
            tables[123-k]=solve(123-k,masks)
        for l in range(123-k,k+1):
            B=tables[max(n for n in tables if n<=l)]
            count=0
            for s,t in solutions(A,B,k,l):
                assert support(s)==support(t)
                assert k+l<=limit(support(s)),(k,l,s,t)
                if k+l==124:
                    print('Optimal edge',k,l,s,t,sorted(support(s)))
                    assert (k,l) in [(62,62),(65,59)]
                    assert must<=support(s)<=must|{-4,4}
                    assert set(s+t)<=set('013')
                count+=1
            print('Matched',k,l,count)
    print('All compatible pairs respect the proposed bounds.')

def lower():
    extra=records()
    assert len(extra)==4 and must==frozenset([-6,-2,2,6])
    for z in [0,4]:
        G,inside,fixed=frame(z)
        assert len(G)==77 and base(29,z)==460
        sols=[(frozenset(),octet(29,z)),(frozenset([-2]),octet(29,z,options(29,z)[0])),
              (must,build(29,z)),(must,build(29,z,1))]
        sols+=[(m,build(29,z,record=t))for m,t in extra.items()]
        for m,(v,A)in sols:
            assert v.F==338+limit(m) and layout(29,z,A)==m
            assert v.D==75
            assert A-fixed-inside=={(40+j,0)for j in m}<=G
            print('BFS',29,z,sorted(m),v.F)
    active=set.union(set(must),*(set(m)for m in ways))
    assert len(active)==8
    for y in edge:
        useful=any(limit(set(t)-{y})!=limit(set(t)) for t in [must,{-2},*ways])
        assert useful==(y in active)
    from itertools import combinations
    hist=Counter(limit(frozenset(t))+338 for n in range(14) for t in combinations(edge[:-1],n))
    assert hist=={460:1632,461:6048,462:512}
    print('Active coordinates',sorted(active))
    print('Subsets of 53 gates',[(k,hist[k]<<40)for k in sorted(hist)],sum(hist.values())<<40)
    counts=Counter(limit(set(t))+338 for n in range(9) for t in combinations(active,n))
    assert counts=={460:51,461:189,462:16}
    for k in counts:assert hist[k]*2**64==counts[k]*2**69
    print('Full frame, 77 sites',[(k,counts[k]*2**69)for k in sorted(counts)],2**77)
    assert sum(limit(set(t))==122 for t in combinations(active,4))==6
    assert all(limit(set(t))>122 for t in combinations(active,5))
    assert limit({-10,-4,2,4})==122
    print('Occurrences',sum(groups(3)[29,z] for z in (0,4)),2**96)

if __name__=='__main__':
    validate()
    geometry()
    with tempfile.TemporaryDirectory()as tmp:
        exe=compile_all(tmp)
        upper(exe,arm(exe))
    lower()
