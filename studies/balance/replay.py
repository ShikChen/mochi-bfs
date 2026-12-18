"""Read the actual redrawn boards and count their common continuation."""
from family import *
from joins import fork
from decimal import Decimal,getcontext
getcontext().prec=50

def unpack(k,f,code):
    w,b,c=tpl[k][:3]
    p=[(i,j) for i in range(1,w)for j in range(2-b-(i%2),c,2)]
    row=format(int(code,16),'b').zfill(len(p))
    assert len(row)==len(p)
    return {x for x,z in zip(p,row)if z=='1'}

def direct(k,board,f):
    v=tpl[k];w,b,c=v[:3]
    assert {(x,y) for x,y in board if x<=2 and y<=2}=={(1,-1),(2,0)}
    assert all(0<i<w and -b<j<c and (i-j)%2==0 for i,j in board)
    assert (3,-1)in board and not {(3,1),(4,2)}&board
    special=[(1,3),(3,-3),(3,1-b),(w-1,1-b),(w-1,c-1)]
    bits=sum((z not in board)<<t for t,z in enumerate(special))
    assert v.bits&bits==v.bits
    oldlab=labels(v,sites(k))
    lab=labels(v._replace(D=v.D+1,F=f),board)
    assert {p:t-1 for p,t in lab.items()if t>=11}=={p:t for p,t in oldlab.items()if t>=10}
    sites.cache_clear()
    # Only odd sites are needed for the continuation.
    def value(x,y):
        t=lab.get((x,y))
        return 0 if t is None else 1 if t==1 else 2
    A=tuple(bytes(value(x,y)for y in range(1-b,c,2))for x in (1,3,w-3,w-1))
    B=tuple(bytes(value(x,y)for x in range(1,w,2))for y in (1-b,3-b,c-3,c-1))
    seam={p for p,t in lab.items()if t==0}
    for n,path in getboxes(k):
        u,r,s=seeds[n][0][:3]
        seam.difference_update(coord(path,(i,j))for i in range(2,u,2)for j in range(2-r,s,2))
    print('Board / F / N / S',k,v.F,f,len(seam))
    return A,B,f,len(seam)

def score(a,b,end):
    # e = x/2 ranges from 2 to end/2 inclusive. Bytes at indices e-1 and e.
    j=end//2
    x=int.from_bytes(a[1:j+1],'little') | int.from_bytes(b[1:j+1],'little')
    return (x|(x>>8)).to_bytes(j,'little')[:-1]

def combine(k,lft,rgt):
    (l,s,_),(r,t,_)=ch[k]
    L,R=tpl[l],tpl[r]
    w,b,c=tpl[k][:3]
    dl,dr=map(int,trees[k][2:4])
    A,B,ml,sl=lft
    D,E,mr,sr=rgt
    left=bytearray(b'\0'+A[0])
    right=bytearray(D[0])
    assert left[s//2-1]==right[t//2-1]==2
    left[s//2-1]=right[t//2-1]=0
    tail=fork(12+s-t,12,dl,dr,L.bits&3,R.bits&3)
    left[:(t-12)//2]=b'\2'*((t-12)//2)
    for i,j in tail:
        if i%2:
            row=left if j<0 else right
            assert row[(i+t-12)//2]==0
            row[(i+t-12)//2]=2
    # Exposed even positions on the common line and the two child entrances.
    a=score(left,right,w-2)
    d=score(left,b'\0'+A[1],s+2)
    e=score(right,D[1],t+2)
    inc=a.count(1)+d.count(1)+e.count(1)-int(e[0]==1)
    outer=[]
    for i in (0,1,2,3):
        col=bytearray((B[(0,0,2,3)[i]][::-1]if i else bytes(b//2))+E[i])
        j=(0,1,-2,-1)[i]
        col[b//2-1]=left[j]
        col[b//2]=right[j]
        outer.append(bytes(col))
    edge=(b'\0'+A[-1],b'\0'+A[-2],D[-2],D[-1])
    assert all(len(q)==w//2 for q in edge)and all(len(q)==(b+c)//2 for q in outer)
    return tuple(outer),edge,ml+mr+inc,sl+sr+inc

def check_join(k,old,expect):
    l,r,dl,dr=map(int,trees[k][:4])
    A=unfold(tpl[l],tpl[r],dl,dr,old(l),old(r))
    v=tpl[k];F=tpl[l].F+tpl[r].F
    assert F==v.F
    # Before adding new targets the children already have one extra layer.
    # Compute distances without relying on the predicted child counts.
    d={(0,0):0};q=deque(d)
    while q:
        p=q.popleft()
        for z in neighbours(p):
            if z in A and z not in d:
                d[z]=d[p]+1;q.append(z)
    assert len(d)==len(A)+1 and max(d.values())==v.D+1
    s=tpl[l].B+2;t=tpl[r].B
    add=set()
    for y,u in [(0,v.W-2),(-2,s+2),(2,t+2)]:
        for i in range(4,u+1,2):
            p=(i,y)
            if p==(4,2):continue
            if p not in A and min(d.get(z,v.D+2)for z in neighbours(p))==v.D:add.add(p)
    assert sum(u==v.D+1 for u in d.values())+len(add)==expect[2]
    del d
    assert direct(k,A|add,expect[2])==expect

def replay():
    enc={int(k):(int(f),c)for k,f,c in (row.split()for row in Path('boards.txt').read_text().splitlines())}
    assert len(enc)==15
    def board(k):return unpack(k,*enc[k])
    prev={};counts={}
    for h in range(7,97):
        now={}
        for k,l in enumerate(levels):
            if l!=h:continue
            if h==7:now[k]=direct(k,board(k),enc[k][0])
            elif h<=24:
                now[k]=combine(k,*(prev[x]for x,t,d in ch[k]))
                if h==8:check_join(k,board,now[k])
            if h<=24:counts[k]=now[k][2:]
            else:counts[k]=tuple(map(sum,zip(*(counts[x]for x,t,d in ch[k]))))
        if h<=24:prev=now
    for k in roots:
        f=tpl[k].F;n,s=counts[k]
        print('Root F N S',k,f,n,s,n/f,s/f)
        assert 1000*n>850*f
    for i in range(2):
        r=Fraction(sum(counts[k][i]for k in roots),sum(tpl[k].F for k in roots))
        print('N/F' if i==0 else 'S/F',r,Decimal(r.numerator)/Decimal(r.denominator))
    print('All boards verified.')
if __name__=='__main__':
    validate()
    replay()
