from book import *
from panels import *
sides=[mask(x)for x in F]
def oldcount(s,a):return (63,68)[s]-sum(cost[h]for h in pairs[a])
def rare(s,a,j,n):
    # New families beyond deleting a retained old terminal.
    h,b=pairs[a];r=16-2*s;sg=2*s-1
    t=part(s,j,a,0,n)[1]
    if h in (1,2):
        w=(r-3,sg*(3 if h==1 else 7))
        for m in options(j,3):
            if m not in options(j,h):yield t-{w}|new_sites(s,m),'up',w,m
        if h==2 and j==1-s and (not s or n==1):
            w=(r-9,sg*11)
            yield t-{w}|new_sites(s,2),'far',w,2
    if b==3 and (s or n==2):
        w=(r+5,sg*7)
        for m in options(j,h):
            yield t-{w}|new_sites(s,m)|{(r+7,sg*3)},'down',w,m+8
@lru_cache(None)
def listing(s,a):
    start={};extra={}
    for j,n in product(range(4),range(3-s)):
        for m in options(j,pairs[a][0]):
            p,t=part(s,j,a,m,n);start[mask(t)]=(p,j,n,'none',None,m)
        for l,z,w,k in rare(s,a,j,n):
            assert mask(l)not in extra
            extra[mask(l)]=(None,j,n,z,w,k)
    return start,extra
@lru_cache(None)
def allowed(s,a):
    start,extra=listing(s,a)
    single={m^bit[t] for m in start for t in cells(m&old)}
    assert not single&extra.keys()
    assert all((m&old).bit_count()==oldcount(s,a)for m in start)
    assert all((m&old).bit_count()==oldcount(s,a)-1 for m in extra)
    # Closure under erasing extra scoring centres, and one old
    # scoring centre when all old slots are still maximised.
    for r in [set(start),single|extra.keys()]:
        for m in r:
            for t in cells(m&~old):assert (m^bit[t])in r
    return set(start),single|extra.keys()
def upper():
    stats=Counter();tested=set()
    for i,j in product(range(12),repeat=2):
        n=0
        for label,g,A,B in paired(i,j):
            stats['matches']+=1
            n+=1
            for s,a,bag in ((0,i,A),(1,j,B)):
                if (s,a,bag) in tested:continue
                tested.add((s,a,bag))
                for x in bag:
                    stats['terminal']+=1
                    u=oldcount(s,a)-(x&old).bit_count()
                    assert u in (0,1),(s,a,u,sorted(cells(x&~old)))
                    assert x in allowed(s,a)[u],(s,a,u,sorted(cells(x&~old)),sorted(cells((old&sides[s])&~x)))
        assert n>0
    print('Verified containment',stats)
def hist(X):return Counter(m.bit_count()for m in X)
def cross(X,Y):
    a,b=hist(X),hist(Y);c=Counter()
    for i in a:
        for j in b:c[i+j]+=a[i]*b[j]
    return c
def numbers():
    p,q,x,y,d,e=[],[],[],[],[],[]
    for s in [0,1]:
        sets=[allowed(s,a) for a in range(12)]
        ex=[set(listing(s,a)[1])for a in range(12)]
        p.append(set.union(*(a for a,b in sets)))
        q.append(set.union(*(b for a,b in sets)))
        x.append(set.union(*ex))
        y.append(set.union(*(b-c for (a,b),c in zip(sets,ex))))
        d.append(sum(len(b) for a,b in sets))
        e.append(sum(map(len,ex)))
        print(s,'base, one, both, exotic, ordinary, ex overlap, sum, sum exotic',len(p[s]),len(q[s]),len(p[s]&q[s]),len(x[s]),len(y[s]),len(x[s]&y[s]),d[s],e[s])
        for a,(c,f) in enumerate(sets):
            print(s,a,len(c),len(f),len(ex[a]),max((r&~old).bit_count() for r in f))
    def combine(j,k):
        return cross(j,p[1])+cross(p[0],k)-cross(j&p[0],k&p[1])
    only=combine(*q);plain=combine(*y)
    for name,r in [('exact',only),('ordinary',plain),('exotic',only-plain),('at most',combine(p[0]|q[0],p[1]|q[1])),('overlap',combine(p[0]&q[0],p[1]&q[1]))]:print(name,sum(r.values()),sorted(r.items()))
    print('tagged',d[0]*156+d[1]*234,e[0]*156+e[1]*234)

def bonus():
    tab=Counter()
    for i,j in product(range(12),repeat=2):
        pol=[]
        for s,a in enumerate((i,j)):
            pol.append([max((v&~old).bit_count()for v in row)for row in allowed(s,a)])
        base=pol[0][0]+pol[1][0]
        best=max(pol[0][0]+pol[1][1],pol[0][1]+pol[1][0])
        assert base==sum([0,1,0,2][pairs[a][0]]for a in (i,j))
        assert best-base==max(2 if h==2 else int(h==1 or b==3) for h,b in (pairs[i],pairs[j]))
        assert best<=4
        tab[best-base]+=1
    assert tab==Counter({0:25,1:75,2:44})
    print('Maximum change in new centres',tab)
if __name__=='__main__':upper();numbers();bonus()
