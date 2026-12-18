"""Classify all 8192 allowed subsets of the type-7/type-7 edge."""
from certify import *
from boards import build

edge=coordinates(7)
must=frozenset([-6,-2,2,6])
ways={frozenset(t)for t in [[-10,-6],[-4,0],[2,6],[0,4,6]]}
def layout(k,z,A):
    ((a,b,i,j),P),=analyze(k,z).items()
    assert a==b==7
    return frozenset(y for y,r,q in P if q in A)

def records():
    out={}
    for line in Path('options.txt').read_text().splitlines():
        a,b,k,l,r,s=line.split()
        rec=int(k),int(l),r,s
        assert (a,b)==('7','7') and int(k)+int(l)==123
        keys0=set()
        for k,z in groups(3):
            if next(iter(analyze(k,z)))[:2]!=(7,7):continue
            sh,A=build(k,z,record=rec)
            assert sh.F==base(k,z)+1
            keys0.add(layout(k,z,A))
        key,=keys0
        assert key not in out
        out[key]=rec
    assert set(out)==ways
    return out

def test_subsets(exe):
    # certify.py already establishes the cap and the necessary set for 124.
    # It remains to classify the cases without -2 that can reach 123.
    A=Words(exe,instance(7,61,[31]*13))
    assert max(A.roots)==65
    masks=set()
    for k in [62,63,64,65]:
        l=123-k
        if k==62:
            B=A
        else:
            limits=A.project(k,13)
            limits[edge.index(-2)]=1
            B=Words(exe,instance(7,l,limits))
        hits=0
        for s,t in solutions(A,B,k,l):
            mark=frozenset(y for y,u in zip(edge,s)if u!='0')
            if -2 in mark:continue
            hits+=1
            masks.add(mark)
        print('Without -2',k,l,'pairs',hits,'resources',B.stats,flush=True)
    mins={m for m in masks if not any(n<m for n in masks)}
    assert mins==ways
    print('Minimal supports',sorted(sorted(m)for m in mins))
    assert set(records())==mins
    # A single gate at -2 is sufficient in every occurrence.
    for k,z in groups(3):
        if next(iter(analyze(k,z)))[:2]!=(7,7):continue
        for ch0 in options(k,z):
            sh,A0=octet(k,z,ch0)
            assert sh.F==base(k,z)+1 and layout(k,z,A0)=={-2}
        assert options(k,z)
    totals=Counter()
    for n in range(14):
        from itertools import combinations
        row=Counter()
        for t in combinations(edge,n):
            S=set(t)
            score=124 if must<=S else 123 if -2 in S or any(m<=S for m in masks)else 122
            assert score==(124 if must<=S else 123 if -2 in S or any(m<=S for m in ways)else 122)
            row[score]+=1
        print('Allowed',n,'counts',row[122],row[123],row[124])
        totals.update(row)
    assert totals=={122:1632,123:6048,124:512}
    print('All 8192 subsets verified.')

if __name__=='__main__':
    with tempfile.TemporaryDirectory()as tmp:
        test_subsets(compile_words(tmp))
