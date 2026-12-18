from atlas import *
def subsets(m):
    v=m&~old
    while True:
        yield (m&old)|v
        if not v:break
        v=(v-1)&m&~old
def closure(s,a,points):
    groups=[set(),set(),set()]
    for m in points:
        g=deficit(s,a,m)
        assert 0<=g<=2
        groups[g].update(subsets(m))
    for i in range(2):
        for m in groups[i]:
            x=m&old
            while x:
                u=x&-x;x^=u
                groups[i+1].add(m^u)
    return groups
def profile(r):
    return Counter((m.bit_count(),(m&~old).bit_count())for m in r)
def mul(x,y):
    c=Counter()
    for (t,k),n in x.items():
        for (u,l),m in y.items():
            c[t+u,k+l]+=m*n
    return c
def total(c):return sum(c.values())
def data():
    sets={}
    for (k,seq)in json.loads(Path('joint.json').read_text()).items():
        i,j=map(int,k.split('-'))
        sets[i,j]=set(q for v in seq for q in subsets(v))
    return sets
def aggregate(s,joint):
    levels={};by=[];u=set()
    for a in range(12):
        pts=cand(s,a);readside.cache_clear()
        groups=closure(s,a,pts)
        by.append([profile(r)for r in groups])
        for i,r in enumerate(groups):
            for v in r:levels[v]=levels.get(v,0)|(1<<i)
        print(s,a,'maxima',len(pts),'counts',list(map(len,groups)),[max(k for f,k in x)for x in by[-1]],flush=True)
        for v in pts:u|=cells(v&~old)
        del groups,r
    assert len(u)==(17,21)[s]
    assert all(not (m&~old)&~mask(u) for m in (v&mask(F[s])for v in joint))
    print('union of new',s,len(u),sorted(u))
    counts=[Counter()for k in range(8)]
    for v,x in levels.items():counts[x][v.bit_count(),(v&~old).bit_count()]+=1
    print('half census',s,[total(r)for r in counts],flush=True)
    section=mask(F[s])
    annotated={m:levels.get(m&section,0)for m in joint}
    return by,counts,annotated
def feasible(x,y,g):
    return any(x&(1<<k)and y&(1<<(g-k)) for k in range(g+1))
def main():
    J=data()
    halls=set.union(*J.values())
    b,c,x=aggregate(0,halls);d,e,y=aggregate(1,halls)
    for g in range(3):
        tab=Counter()
        for i,j in product(range(1,8),repeat=2):
            if feasible(i,j,g):tab+=mul(c[i],e[j])
        print('plain',g,total(tab))
        if g==2:
            novel={q for q in halls if not feasible(x[q],y[q],2)}
            print('central',len(halls),'novel',len(novel),'tagged',sum(map(len,J.values())))
            assert len(novel)==len(halls)==sum(map(len,J.values()))==21372
            assert max((q&~old).bit_count() for q in novel)==4
            tab+=profile(novel)
        print('all',g,total(tab))
        if g<2:assert total(tab)==(36504,4462764)[g]
        else:
            new=Counter();hist=Counter()
            for (a,u),n in tab.items():hist[a]+=n;new[u]+=n
            assert total(tab)==271357114 and new[5]==3246 and max(new)==5 and hist[130]==1276
            print('five by F',sorted((f,n)for (f,k),n in tab.items() if k==5))
            assert max(hist)==130
            assert Counter(tuple(sorted(bottom-cells(v)))for v in novel)==Counter({((25,1),(27,1)):15288,((25,1),(29,-1)):6084})
            print('new',sorted(new.items()),'F',sorted(hist.items()))
    summed=Counter()
    for i in range(12):
        line=[]
        for j in range(12):
            tab=Counter()
            for g in range(3):tab+=mul(b[i][g],d[j][2-g])
            for m in J.get((i,j),[]):
                assert deficit(0,i,m&mask(F[0]))<0
            tab+=profile(J.get((i,j),[]))
            summed+=tab
            line.append(max(k for f,k in tab))
            assert (line[-1]==5)==(i in (3,7,11) and j in (3,7,11) and (i,j)!=(11,11))
            assert (max(f for f,k in tab)==130)==(i==j==0)
            if line[-1]>=5:print('maximum',i,j,sorted((f,k,n)for (f,k),n in tab.items() if k>=5))
        print('table',i,line)
    print('tagged',total(summed))
    assert total(summed)==278851378
if __name__=='__main__':main()
