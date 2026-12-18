"""Verify the reusable local moves, then count them on the entire height-96 DAG."""
from double import *
from itertools import combinations
R={(int(i),int(f),r):s for i,f,r,s in (t.split()for t in Path('roll.txt').read_text().splitlines())}
moves={}
for line in Path('acts.txt').read_text().splitlines():
    a,b,d,f,x,g,y=line.split()
    a,b,d,f,g=map(int,(a,b,d,f,g))
    assert (a,b,d)not in moves
    moves[a,b,d]=((f,x,R[a,f,x],'R'),(g,y,R[b,g,y],'R'))
def local(a,b,d):
    # Join unfolded R sides in a common frame. Negative x is the first tile.
    V={};extra=set();F=set();support=[]
    for i,(f,r,s,m),sgn,offset in zip((a,b),moves[a,b,d],(-1,1),(0,d)):
        n,B=keys[i]
        w=seeds[n][0].W
        def turn(p):
            i,j=p
            return (i-w)*(-sgn),j-offset
        assert not set(B)&set(decode(i,f,r,s,m))
        base={p:t for p,t in timing[n].items()if t>=10 and p not in ((0,0),(1,-1))}
        T=decode(i,f,r,s,m)
        assert not base.keys()&T.keys()
        G={turn(q)for q in T if q[0]==w}
        assert 1<=len(G)<=2
        support.append('1' not in r)
        if extra:assert extra==G
        extra=G
        for p,t in (base|T).items():
            q=turn(p)
            assert q not in V or q in G and V[q]==t==-1
            V[q]=t
            if t==10:F.add(q)
        for q in T:
            assert all(p not in base or base[p]==10 and T[q]==9 for p in neighbours(q))
    assert any(support)
    for p in extra:
        assert all(V.get(q,-100)in [-100,0,-2]for q in neighbours(p))
    D={p:10 for p in F}
    Q=deque(F)
    while Q:
        p=Q.popleft()
        for q in neighbours(p):
            if q in D or V.get(q,11)>=10:continue
            D[q]=D[p]-1
            Q.append(q)
    assert D=={p:t for p,t in V.items()if t<=10}
    n=list(D.values()).count(-2)
    assert n==caps[a]+caps[b]+1 and min(D.values())==-2
    return len(extra)
@lru_cache(None)
def fifth(k,z):
    # Both U sides of tiles 5 share this seam. The zero coordinate is excluded.
    G=crossings(k,z)
    (t,)=((a,b,L)for (i,j,a,u,b,v),L in G.items()if (i,j)==(4,12)and u==v=='U')
    a,b,L=t
    d=L[0][2]-L[0][1]
    assert all(v-u==d for p,u,v in L)
    A={i for i in range(2,seeds[keys[a][0]][0].W,2)}
    B={i-d for i in range(2,seeds[keys[b][0]][0].W,2)}
    assert A&B=={u for p,u,v in L}
    return a,b,d
def ubonus(a,b,d):
    ans=uppair(a,b,d)
    return (sum(ans)-caps[a]-caps[b]) if ans else 0
@lru_cache(None)
def subtotal(k,z):
    if levels[k]==3:
        a,b,u,v=next(iter(analyze(k,z)))
        return (base(k,z)-caps[a]-caps[b]+best[a,b],0,0,0)
    A,B=[subtotal(*t)for t in sub(k,z)]
    base0,U,R1,R2=[x+y for x,y in zip(A,B)]
    h=levels[k]
    if h==4:U+=ubonus(*fifth(k,z))
    if h%2:
        for t,c in stage(k,z).items():
            if t not in moves:continue
            if moves[t][0][1].count('0')==len(moves[t][0][1])-1:R1+=c
            else:R2+=c
    return base0,U,R1,R2
def distribution():
    levels0={96:Counter((k,0)for k in roots)}
    for h in range(96,3,-1):
        C=Counter()
        for s,n in levels0[h].items():
            for v in sub(*s):C[v]+=n
        levels0[h-1]=C
        assert sum(C.values())==2**(100-h)
    return levels0
def tally(verbose=False):
    levels0=distribution()
    M=Counter();H=Counter();U=Counter()
    for (k,z),n in levels0[4].items():U[fifth(k,z)]+=n
    for h in range(5,96,2):
        for (k,z),n in levels0[h].items():
            S=stage(k,z)
            assert sum(S.values())==2**((h-3)//2)
            for t,c in S.items():
                M[t]+=n*c
                if t in moves:H[h]+=n*c
    assert sum(M.values())==2**96-2**50
    assert moves.keys()<=M.keys()
    if verbose:
        print('U',len(U),sum(U.values()),sum(n*ubonus(*t)for t,n in U.items()))
        for t,n in sorted(U.items()):print('Across16',*t,n,ubonus(*t))
        print('R',len(M),sum(M.values()),len(moves),sum(H.values()))
        for h,n in sorted(H.items()):print('At height',h,n)
        for t,n in M.most_common():
            if t in moves:print('Successful',*t,n)
        gain=[]
        for k in roots:
            v=subtotal(k,0);gain.append(v);print('Root',k,*v,sum(v))
        F=sum(tpl[k].F for k in roots)
        c,u,r,s=map(sum,zip(*gain))
        assert c==36533457901718092194191279525504
        assert u==sum(n*ubonus(*t)for t,n in U.items()) and r+s==sum(H.values())
        print('Total',c,u,r,s,'original',F)
        w,b,_=map(int,Path('pivot96.txt').read_text().splitlines()[0].split())
        getcontext().prec=54
        for x in [c,c+pair_sum(23),c+r,c+r+s,c+r+s+u]:
            print('Proof',x,Decimal(x)*100/F,Decimal(x)*100/(8*w*b))
        print('Ratio',Fraction(c+r+s+u,F),'Density',Fraction(c+r+s+u,8*w*b))
        x,y,z=prices(U,M)
        assert x==r and 2*y+z==s+u
        print('Pair counts x y z',x,y,z)
        pivot=x+2*y
        print('First breakpoint and saturation',pivot,pivot+2*z)
        print('Share needing two',Decimal(100)*(s+u)/(r+s+u))
        for t in [0,1,pivot-1,pivot,pivot+1,pivot+2,pivot+2*z-1,pivot+2*z]:
            print('Budget',t,'gain',budget_gain(t,x,y,z))
    return U,M
def prices(U,M):
    H=Counter()
    for t,n in U.items():
        if ubonus(*t):H[ubonus(*t),2]+=n
    for t in moves:
        H[1,local(*t)]+=M[t]
    assert set(H)=={(1,1),(2,2),(1,2)}
    return H[1,1],H[2,2],H[1,2]

def budget_gain(k,x,y,z):
    # An explicit allocation for every integral budget, x >= 1.
    assert k>=0 and x>0 and min(y,z)>=0
    a=min(k//2,y)
    b=min(k-2*a,x)
    c=min((k-2*a-b)//2,z)
    assert 2*a+b+2*c<=k
    v=2*a+b+c
    assert v==min(k,(k+x+2*y)//2,x+2*y+z)
    return v

def pair_sum(k):
    return sum(count for (j,z),count in groups(levels[k]).items()if j==k)
def mixed(D,i,p,q):
    # p is supplied on this side, q needs the other side.
    X=D['R',i]
    S=tuple(sorted((p,q),reverse=True))
    v=X.get((S,(p,)),caps[i]+int(i in (20,24)))
    # Delete the one unprovided gate, losing at most the two incident faces.
    u=X.get(((p,),(p,)),caps[i]-4)+2
    return min(v,u,D.get(('mix',i),{}).get((p,q),1000))

def checktables(D):
    U,M=tally()
    for side,m in [('U',U),('R',M)]:
        hist=Counter()
        for (a,b,d),freq in m.items():
            A=D[side,a];B=D[side,b]
            goal=ubonus(a,b,d) if side=='U'else int((a,b,d)in moves)
            # For R, a supplying side never scores above its closed optimum.
            # The tables for 20 and 24 omit gain 1, because no possible partner
            # can supply a nonempty set without losing at least one target.
            if side=='R':
                for i,j,X in [(a,b,B),(b,a,A)]:
                    if i in (20,24):
                        assert all(not S or S!=T or v<caps[j] for (S,T),v in X.items())
            hits=[(0,0)]
            for (S,T),v in A.items():
                if not S:continue
                P=tuple(p+d for p in S)
                for size in range(len(P)+1):
                    for Q in combinations(P,size):
                        if (P,Q)not in B:continue
                        if T!=S and Q!=P:continue
                        hits.append((v+B[P,Q]-caps[a]-caps[b],-len(P)))
            # If neither side provides every gate, there are two,
            # and each side provides a different one.
            if side=='R':
                for p,q in product(coordinates(a),repeat=2):
                    if p==q or p+d not in coordinates(b)or q+d not in coordinates(b):continue
                    w=mixed(D,a,p,q)+mixed(D,b,q+d,p+d)-caps[a]-caps[b]
                    hits.append((w,-2))
            else:
                for (S,T),v in A.items():
                    if len(S)!=2 or len(T)!=1:continue
                    P=tuple(p+d for p in S)
                    Q=tuple(p+d for p in S if p not in T)
                    if (P,Q)in B:hits.append((v+B[P,Q]-caps[a]-caps[b],-2))
            gain,neg=max(hits)
            one=max(v for v,t in hits if t>=-1)
            assert one==int(gain==1 and neg==-1)
            assert (gain,-neg) in [(0,0),(1,1),(1,2),(2,2)]
            assert gain==goal,(side,a,b,d,gain,goal)
            if side=='R' and gain:assert -neg==local(a,b,d)
            if side=='U' and gain:assert -neg==2
            hist[gain,-neg]+=1
        print('Optimal',side,sorted(hist.items()))
    print('All upper bounds attained.')
def check():
    validate()
    geometry()
    for t in moves:local(*t)
    for k,z in groups(4):
        sh,A=stage4(k,z)
        assert sh.F==sum(subtotal(k,z))
    for k,z in groups(4):
        a,b,d=fifth(k,z)
        pair=uppair(a,b,d)
        if pair:
            (p,q)=pair
            left,right=upper[a,p][0],upper[b,q][0]
            assert all(t in '03' for t in left) or all(t in '03' for t in right)
            assert sum(t!='0' for t in left)==sum(t!='0' for t in right)==2
    assert sub(30,0)==((27,0),(29,0))
    assert fifth(30,0)==(0,1,0) and uppair(0,1,0)==(47,47)
    assert subtotal(27,0)[0]==433 and subtotal(29,0)[0]==462
    for l in (5,7):
        for k,z in groups(l):check_edge(k,z)
    tally(True)
if __name__=='__main__':check()
