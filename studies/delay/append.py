"""Append all legal neighbours of the old final layer. Only odd border data survive."""
from family import *
from joins import fork

def direct(k):
    v=tpl[k]
    w,b,c=v[:3]
    lab=labels(v,sites(k))
    def value(x,y):
        t=lab.get((x,y))
        return 0 if t is None else 1 if t==0 else 2
    A=tuple(bytes(value(x,y)for y in range(1-b,c,2))for x in (1,3,w-3,w-1))
    B=tuple(bytes(value(x,y)for x in range(1,w,2))for y in (1-b,3-b,c-3,c-1))
    add={q for p,f in lab.items()if f==0 for q in neighbours(p)
        if q not in lab and not any(lab.get(z,0)>0 for z in neighbours(q))
        and 0<q[0]<w and -b<q[1]<c and (q[0]>2 or q[1]>2)}
    m=set()
    for n,path in getboxes(k):
        a,d,r=seeds[n][0][:3]
        m.update(coord(path,(i,j))for i in range(2,a,2)for j in range(2-d,r,2))
    if add:
        lab2=labels(v._replace(D=v.D+1,F=len(add)),sites(k)|add)
        assert all(lab2[p]==t+1 for p,t in lab.items()) and all(lab2[p]==0 for p in add)
    return A,B,len(add),len(add-m)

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
    inc=a.count(1)+d.count(1)+e.count(1)
    # In height one, (2,2) is inside the right leaf. At greater heights
    # it maps to (2,2-t), a seam. (2,j) for j<=0 is always a seam.
    internal=(int(d[-1]==1)+int(e[-1]==1)) if levels[k]==2 else 0
    outer=[]
    for i in (0,1,2,3):
        col=bytearray((B[(0,0,2,3)[i]][::-1]if i else bytes(b//2))+E[i])
        j=(0,1,-2,-1)[i]
        col[b//2-1]=left[j]
        col[b//2]=right[j]
        outer.append(bytes(col))
    edge=(b'\0'+A[-1],b'\0'+A[-2],D[-2],D[-1])
    assert all(len(q)==w//2 for q in edge)and all(len(q)==(b+c)//2 for q in outer)
    return tuple(outer),edge,ml+mr+inc,sl+sr+inc-internal

