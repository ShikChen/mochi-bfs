from ten import *
from boards import grid
import contexts
from collections import Counter

def crosscheck(tag,n,data,want):
    # Check the nine assignments directly, without the optimizing scanner.
    H,W=data[:2]
    [(a,b,digits)]=[(int(a),int(b),s) for line in Path('labelled.txt').read_text().splitlines()
                    for k,a,b,s in [line.split()] if k==tag]
    assert (a,b)==(H,W) and len(digits)==(H+1)*(W+1)
    cells={}
    for j in range(W+1):
        for i in range(H+1):
            v=int(digits[j*(H+1)+i])
            if i==H or j==W:assert not v
            else:assert data[5+j*H+i]>>v&1
            cells[i,j]=v
    need={p for p,v in cells.items() if 1<=v<=4}
    val=0
    for j in range(W+1):
        for i in range(H+1):
            near={(x,y)for x in (i-1,i)for y in (j-1,j)if (x,y) in cells}
            vals={cells[p] for p in near}-{0}
            h=max(vals,default=0)
            if vals=={h-1,h}:need.difference_update(p for p in near if cells[p]==h-1)
            if h<=1:val+=data[5+W*H+4*(j*(H+1)+i)+h]
    assert not need and val==want,(n,val,want)

def confirm(profiles,border,Q):
    U=(7,19,-11);V=(7,19,-9)
    T=[(8,19,-11),(8,19,-9)]
    R=(8,19,-7)
    J=[(7,19,15),(7,19,17)]
    N,H,K=[(7,19,i) for i in (9,11,13)]
    Z=contexts.off
    data=[
       ('a',4,12,[-9,-7,-5,-3],[U,V,*T],[],1,4),
       ('b',8,8,[-7,-5,-3,-1],[U,*T,R],[],2,9),
       ('c',8,0,[],[],T,0,9),
       ('d',7,0,[],[],[U,*J],-1,5),
       ('e',7,12,[9,11,13,15],J+J,[U,V],1,11),
       ('f',7,12,[9,11,13,15],J+J,[],1,4),
       ('g',7,10,[11,13,15,17],J+[Z,Z],[N],0,4),
       ('h',7,0,[],[],[H,K,*J],-2,5),
       ('i',7,10,list(range(5,18,2)),[N,H,K,*J,Z,Z],[],2,6)]
    for tag,n,j,trans,dst,rcv,g,h in data:
        r={tuple(t[:2]):tuple(t[2:])for t in profiles[n][j]}
        if n==7:
            assert r.get((21,1)) not in ((10,21,1),(10,21,-1))
            if tag in 'ef':assert r[21,-3]==(7,19,3)
            if tag in 'def':assert contexts.conflict7(r)==(tag in 'ef')
            if tag in 'efgi':
                assert [y for y in trans if r[21,y]==J[0]]==([9,15] if tag in 'ef' else [11])
                assert [y for y in trans if r[21,y]==Z]==([] if tag in 'ef' else [15,17])
        assert Counter(dst)==Counter(r[21,y]for y in trans)
        assert all(t in Q and t[0]==n for t in rcv)
        out={p[:2]:100000*int(p[0]==21 and p[1] in trans) for p in profiles[n][j]}
        q={(x,y):int((x,y) in old(n))+100000*int((n,x,y)in rcv)
            for a,x,y in set(Q)|set(border) if a==n}
        z,_=grid(n,out,q,100,1,False,False)
        F=len(old(n))
        want=100000*(len(trans)+len(rcv))+100*(F+g-len(trans))+(F-h)
        assert F<100 and (z[0]+1)*(z[1]+1)*101<100000
        crosscheck(tag,n,z,want)
        print('Pattern',tag,n,j,F+g,F-h)
