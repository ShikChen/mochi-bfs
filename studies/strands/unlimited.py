"""Arbitrary numbers of last-step U gates between fifth tiles."""
from totals import *
from prove import turn
from certify import Words

def decode_all(A):
    pos=list(range(2*A.w-2,-1,-2))
    D={}
    def walk(x,i,used,own):
        if x==1:
            assert len(pos)==i and not used&1
            D[used,own]=score
            return
        for digit,to in enumerate(A.arcs[x]):
            if not to:continue
            assert digit in [0,1,3]
            bit=1<<(pos[i]//2)
            walk(to,i+1,used|(bit if digit else 0),own|(bit if digit==3 else 0))
    for score,t in sorted(A.roots.items()):walk(t,0,0,0)
    return D

def match(a,b,d,A,B):
    assert d%2==0
    d//=2
    def shift(x):return x<<d if d>=0 else x>>-d
    wins={}
    ans=[(0,)]*15
    for (s,u),x in A.items():
        if not s or d<0 and s%2**(-d):continue
        v=u
        while True:
            t=s^v
            y=B.get((shift(s),shift(t)))
            if y is not None:
                if x+y>caps[a]+caps[b] and (a,b,d)==(3,25,0):
                    wins[s]=max(wins.get(s,(0,)),(x,y,word(a,s,u),word(b,shift(s),shift(t))))
                m=s.bit_count()
                ans[m]=max(ans[m],(x+y-caps[a]-caps[b],x,y,s,u,shift(s),shift(t)))
            if not v:break
            v=(v-1)&u
    if wins:
        minimal={s:v for s,v in wins.items()if not any(q!=s and q&s==q for q in wins)}
        assert set(minimal)=={22,26}
        for s,v in sorted(minimal.items()):
            print('Minimal',s,[2*k for k in range(1,10)if s>>k&1],*v)
        print('Open masks',sum(any(s&m==s for s in minimal) for m in range(0,512,2)))
    return ans

def word(i,s,t):
    w=seeds[keys[i][0]][0].W
    return ''.join('3' if t>>k&1 else '1' if s>>k&1 else '0' for k in reversed(range(w//2)))

def compute():
    U,_=tally()
    V={0:5,1:1,3:3,10:3,11:2,22:3,25:4}
    low={i:caps[i] for i in V}
    for a,b,d in U:
        low[a]=min(low[a],caps[a]+1-V[b])
        low[b]=min(low[b],caps[b]+1-V[a])
    D={}
    with tempfile.TemporaryDirectory()as tmp:
        exe=Path(tmp).resolve()/'turn'
        subprocess.run(['g++','-std=c++17','-O3','-march=native','turn.cpp','-o',exe],check=True)
        for i,v in V.items():
            A=Words(exe,turn(i,low[i]))
            assert max(A.roots)==caps[i]+v
            D[i]=decode_all(A)
            print('Side',i,low[i],max(A.roots),len(D[i]),flush=True)
    for (a,b,d),number in U.items():
        ans=match(a,b,d,D[a],D[b])
        assert max(v[0]for v in ans)==ubonus(a,b,d)+int((a,b,d)==(3,25,0))
        assert max(v[0]for v in ans[:3])==ubonus(a,b,d)
        print('Profile',a,b,d,number,[v[0] for v in ans[:10]])
        for m,v in enumerate(ans):
            if v[0]>max([0]+[t[0]for t in ans[:m]]):
                bonus,x,y,s,u,S,T=v
                print('New high',m,bonus,a,x,word(a,s,u),b,y,word(b,S,T))

def addition():
    import borders
    import large
    side={}
    for line in Path('more.txt').read_text().splitlines():
        a,f,r,s=line.split()
        side[int(a)]=(int(f),r,s,'U')
    assert set(side)=={3,25}

    assert side[3][1]=='000030330' and side[25][1]=='0000010110'
    for k,z in groups(4):
        if fifth(k,z)!=(3,25,0):continue
        sh,V=combine(k,z)
        for f,g,Y in [('000030330','0000010110',[54,58,60]),('000033030','0000011010',[54,56,60])]:
            assert all((i,0)not in V for i in range(46,62,2))
            a,b=side[3],side[25]
            x,T=alter(k,z,sh,V,{4:(a[0],f,a[2],a[3]),12:(b[0],g,b[2],b[3])})
            assert x.F==sh.F+1
            assert [i for i in range(46,62,2) if (i,0)in T]==Y
            print('Three-site witness',k,z,Y,x.F)
    @lru_cache(None)
    def expanded(k,z):
        if fifth(k,z)!=(3,25,0):return stage4(k,z)
        shape,board=combine(k,z)
        sh,S=alter(k,z,shape,board,{4:side[3],12:side[25]})
        assert sh.F==shape.F+1 and k==106
        gates=[(q,i,j)for (l,r,a,u,b,v),L in crossings(k,z).items() if (l,r)==(4,12)
                for q,i,j in L if (q,0)in S]
        print('Extra U',k,z,shape.F,sh.F,'gates',gates)
        assert len(gates)==3 and all(i==j for q,i,j in gates)
        assert all(sum(v!='0'for v in side[t][1])==3 for t in side)
        return sh,S

    # Recheck each affected 16-tile board against upper-level connection requirements.
    borders.stage4=expanded
    borders.test()
    for k,z in groups(5):
        n=sum(fifth(*t)==(3,25,0) for t in sub(k,z))
        if not n:continue
        sh,V=large.full(k,z)
        (l,x),(r,y)=sub(k,z)
        data=[]
        for p,q in [(l,x),(r,y)]:
            shape,A=stage4(p,q);new_shape,B=expanded(p,q)
            assert shape[:4]==new_shape[:4]
            data.append(A^B)
        for j,(s,sign)in enumerate([(tpl[l].B+2,-1),(tpl[r].B,1)]):
            V^={(s+v,sign*u)for u,v in data[j]}
        check_board(k,z,V,sh.F+n)
        print('Combined',k,z,sh.F,sh.F+n)
    U,M=tally()
    w=U[3,25,0]
    x,y,z=prices(U,M)
    c=sum(subtotal(k,0)[0]for k in roots)
    N=c+x+2*y+z+w
    F=sum(tpl[k].F for k in roots)
    A,B,_=map(int,Path('pivot96.txt').read_text().splitlines()[0].split())
    getcontext().prec=45
    assert N==36555228030229145583616577292500
    a=x+2*y
    for u in [0,w]:
        for k in [0,1,a-1,a,a+1,a+2*z-1,a+2*z,a+2*z+1,a+2*z+2,a+2*z+3,a+2*z+3*u]:
            got=budget_gain(k,x,y,z)+min(u,max(0,k-a-2*z)//3)
            assert got==min(k,(k+a)//2,(k+2*a+z)//3,a+z+u)
    print('Extra',w,'new total',N,'ratio',Decimal(N)*100/F,'density',Decimal(N)*100/(8*A*B))
    print('Share requiring two or more',Decimal(N-c-x)*100/(N-c))

if __name__=='__main__':
    compute()
    addition()
