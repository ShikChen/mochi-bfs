"""All deductions are measured in eighths of one target."""
from functools import lru_cache
from collections import Counter,defaultdict

def schedule(n,i,j,h,w,x):
    # Return a group identifier (the side's role and two run prices) and b.
    if j in (0,w) or i not in (0,h) or x<12:return 0,0
    if x in (21,22):
        role=1
        if i==0 and n in (1,2,8):b,even,odd=2,4,6
        elif i==0 and n in (6,9):b,even,odd=0,0,0
        else:b,even,odd=1,4,7
    elif i==0 and x in (12,17):
        role=2 if x==12 else 3
        if n in (4,7,10):
            k=j-7-int(n!=4)
            assert 0<=k<7
            b,even,odd=[3,1,1,1,1,1,3][k],5,7
        elif n in (1,6,8):b,even,odd=2,5,6
        else:b,even,odd=2,4,6
    else:return 0,0
    return role*256+even*16+odd,b

def costs(x,two,code,b):
    # Empty, local 1 without help, early, local 1 requesting help.
    if code:return [b,-b,0,8 if x!=12 else -b]
    if x in (0,1,2):return [0,0,0,8 if two and x else 0]
    if x==3:return [0,-8,0,-8]
    if x==4:return [8,0,8,0]
    if x==8:return [2,-2,2,-2]
    if x==12:return [0,0,-2,0]
    if x==17:return [0,0,0,10]
    raise AssertionError(x)

def fee(n,i,j,h,w,x):
    code,b=schedule(n,i,j,h,w,x)
    vals=costs(x,(i in (0,h))!=(j in (0,w)),code,b)
    off=8+code%16 if code else max(vals)
    ext=0 if x==3 else x%4
    return off,[ext]+[off-v for v in vals]+[code]

def allowed(a,b):
    return (a!=3 or b==2) and (b!=3 or a==2)

def budget(a,b):
    # Maximum 1 means the site might be a target.
    return 0 if max(a,b)==1 else 8

def check_pair(a,b):
    x,c,p=a
    y,d,q=b
    assert sorted([x,y])in ([8,8],[12,17]) or x in (21,22)and y in(21,22)
    assert p==q and c%256==d%256 and bool(c)==bool(d)
    if c:return
    for i in range(4):
        for j in range(4):
            if not allowed(i,j) or i==3 and x%4==0 or j==3 and y%4==0:continue
            assert costs(x,True,0,0)[i]+costs(y,True,0,0)[j]<=budget(i,j)

def update(prev,state,even,odd):
    # Positive lengths for requests and negative lengths for early positions.
    sign=(state==3)-(state==2)
    if not sign:return 0,0
    length=abs(prev)+1 if prev*sign>0 else 1
    def f(t):return 0 if not t else odd if t%2 else even
    return sign*length,sign*(f(length)-f(length-1))

@lru_cache(None)
def paired(even,odd,prices):
    # Maximize excess over all pairs of words, including some impossible ones.
    dp={(0,0):0}
    for b in prices:
        nxt={}
        for i in range(4):
            for j in range(4):
                if not allowed(i,j):continue
                cost=[b,-b,0,8]
                for (a,c),v in dp.items():
                    l,u=update(a,i,even,odd)
                    r,w=update(c,j,even,odd)
                    t=v+cost[i]+cost[j]+u+w-budget(i,j)
                    key=l,r
                    nxt[key]=max(nxt.get(key,t),t)
        dp=nxt
        assert max(dp.values())==0
    return True

def check_lines(lines):
    counts=Counter()
    for positions,rows in lines.items():
        assert len(rows)==2 and len(set(positions))==len(positions)
        (u,x),(v,y)=rows
        assert u%256==v%256 and x==y
        assert sorted((u//256,v//256))in ([1,1],[2,3])
        e,o=u//16%16,u%16
        assert 0<=o-e<=3 and o<=7
        assert all(0<=b<=4 and (b+o<=8 or j in (0,len(x)-1)) for j,b in enumerate(x))
        assert paired(u//16%16,u%16,x)
        counts[len(x)]+=1
    return counts
