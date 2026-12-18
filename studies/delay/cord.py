"""Count adjacent pairs by traversing only matching slices in two string DAGs."""
from append import direct, combine
from family import *
from joins import fork

# A signed identifier, negative for a reversal. A piece is (id, start, length).
sizes=[0]; content=[None]
def make(n,obj):
    assert n>0
    sizes.append(n)
    content.append(obj)
    return len(sizes)-1
def size(a):return sizes[abs(a)]
@lru_cache(None)
def literal(s):
    return make(len(s),s)
@lru_cache(None)
def fill(c,n):
    return make(n,c)
def part(a,start=0,stop=None):
    n=size(a)
    if stop is None:stop=n
    assert 0<=start<=stop<=n
    return a,start,stop-start
def concat(*parts):
    ls=tuple(p for p in parts if p[2]>0)
    return make(sum(z for a,i,z in ls),ls)
def span(a,x,n):
    pieces=content[abs(a)]
    if not isinstance(pieces,tuple):
        yield a,x,n
        return
    pos=0
    for b,y,k in (pieces if a>0 else reversed(pieces)):
        if a<0:b,y=-b,size(b)-y-k
        start=max(0,x-pos)
        stop=min(k,x+n-pos)
        if start<stop:yield b,y+start,stop-start
        pos+=k
        if pos>=x+n:break
def char(a,x):
    assert 0<=x<size(a)
    while isinstance(content[abs(a)],tuple):
        a,x,n=next(span(a,x,1))
    v=content[abs(a)]
    return v if isinstance(v,int) else v[x if a>0 else -1-x]

def norm(a,x):
    c=content[abs(a)]
    return (fill(c,2**200),0) if isinstance(c,int) else (a,x)

def pairs(a,x,b,y,n):
    # A blocked corner absorbs all other states (2 and 3 are equivalent).
    if content[abs(a)]==2 or content[abs(b)]==2:return 2,2,0
    a,x=norm(a,x)
    b,y=norm(b,y)
    return match(a,x,b,y,n)

@lru_cache(maxsize=105000)
def match(a,x,b,y,n):
    assert n>0 and x>=0 and y>=0 and x+n<=size(a) and y+n<=size(b)
    A=content[abs(a)];B=content[abs(b)]
    if not isinstance(A,tuple) and not isinstance(B,tuple):
        if isinstance(A,int)and isinstance(B,int):
            return A|B,A|B,(n-1 if (A|B)==1 else 0)
        def sl(s,i,t):
            if isinstance(s,int):return bytes([s])*n
            return (s if t>0 else s[::-1])[i:i+n]
        w=int.from_bytes(sl(A,x,a),'little')|int.from_bytes(sl(B,y,b),'little')
        return w&255,w>>(8*(n-1)),(w|(w>>8)).to_bytes(n,'little')[:-1].count(1)
    aa=iter(span(a,x,n));bb=iter(span(b,y,n))
    al=bl=0
    first=prev=None
    total=0
    while n:
        if al==0:u,i,al=next(aa)
        if bl==0:v,j,bl=next(bb)
        k=min(al,bl)
        f,r,inside=pairs(u,i,v,j,k)
        if first is None:first=f
        else:total+=((prev|f)==1)
        total+=inside
        prev=r
        n-=k;i+=k;j+=k;al-=k;bl-=k
    return first,prev,total

def symbol(c):return part(literal(bytes([c])))
def shift(a):return concat(symbol(0),part(a))
def merge(k,la,ra):
    (l,s,_),(r,t,_)=ch[k];L,R=tpl[l],tpl[r]
    w,b,c=tpl[k][:3]
    dl,dr=map(int,trees[k][2:4])
    A,B,ml,sl=la
    D,E,mr,sr=ra
    start=(t-12)//2
    tail=fork(12+s-t,12,dl,dr,L.bits&3,R.bits&3)
    def entry(src,u,sign):
        end=(u+2)//2
        assert all(i+2*start<2*end for i,j in tail if j==sign)
        assert all(char(src,x)==(2 if x==u//2-1 else 0) for x in range(start,end))
        return concat(part(fill(2 if sign<0 else 0,start)),
            part(literal(bytes(2 if (2*x+1,sign)in tail else 0 for x in range(end-start)))),
            part(src,end))
    assert start>0
    left=entry(shift(A[0]),s,-1)
    right=entry(D[0],t,1)
    inc=pairs(left,1,right,1,w//2-1)[2]+pairs(left,1,shift(A[1]),1,s//2+1)[2]+pairs(right,1,D[1],1,t//2+1)[2]
    outer=[]
    for u in (0,1,2,3):
        j=(0,1,w//2-2,w//2-1)[u]
        neg=-B[(0,0,2,3)[u]] if u else fill(0,b//2)
        outer.append(concat(part(neg,0,b//2-1),symbol(char(left,j)),symbol(char(right,j)),part(E[u],1)))
    edge=(shift(A[-1]),shift(A[-2]),D[-2],D[-1])
    assert all(size(q)==w//2 for q in edge)and all(size(q)==(b+c)//2 for q in outer)
    return tuple(outer),edge,ml+mr+inc,sl+sr+inc

def numbers():
    raw={};Z={};checks=0
    for h in range(97):
        for k,l in enumerate(levels):
            if h!=l:continue
            if h<=7:
                v=direct(k)
                if h>=2:assert combine(k,*(raw[x]for x,u,z in ch[k]))==v
                raw[k]=v
                if h==7:
                    Z[k]=tuple(map(literal,v[0])),tuple(map(literal,v[1])),v[2],v[3]
                    sites.cache_clear()
                checks+=1
            else:
                Z[k]=merge(k,*(Z[x]for x,u,s in ch[k]))
                if h<=13:
                    v=combine(k,*(raw[x]for x,u,z in ch[k]))
                    raw[k]=v
                    assert Z[k][2:]==v[2:]
                    for a,b in zip(Z[k][0]+Z[k][1],v[0]+v[1]):
                        assert size(a)==len(b) and all(char(a,i)==x for i,x in enumerate(b))
        if h%10==0:print('height',h,len(sizes),match.cache_info(),flush=True)
    print('Direct boards',checks)
    w,b,_=map(int,Path('pivot96.txt').read_text().splitlines()[0].split())
    for k in roots:
        f=tpl[k].F;W,B,C=tpl[k][:3]
        m,s=Z[k][2:];gap=w*b//2-((W//2-1)*((B+C)//2-1)-(B//2+1))
        print('Fixed',k,m,s,gap,m/f,s/f)
    return Z
if __name__=='__main__':numbers()
