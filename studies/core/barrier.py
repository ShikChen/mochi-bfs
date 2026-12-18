"""Four necessary inequalities for the same local pricing scheme."""
from ten import *
from boards import grid
def barrier(binary,profiles,border,mirror,Q):
    A={(7,19,-11),(7,19,-9)}
    C={(8,19,-11),(8,19,-9)}
    E={(10,21,y)for y in range(1,16,2)}
    checks=[]
    for n,send,recv,g,h in [
      (4,{(21,y)for y in range(-9,-2,2)},set(),1,4),
      (7,{(21,y)for y in range(1,16,2)},A,3,12),
      (8,set(),C,0,9),
      (10,set(),E,-3,3)
    ]:
        target=A|C if n==4 else E if n==7 else set()
        tag=next(i for i,r in enumerate(profiles[n]) if
            {u[2:] for u in r if u[:2] in send}==target)
        assert len(target)==len(send)
        assert all(t in Q and t[0]==n for t in recv)
        unit=100
        big=100000
        out={p:big for p in send}
        inc={(x,y):int((x,y) in old(n))+big*int((n,x,y)in recv)
                for a,x,y in set(Q)|set(border) if a==n}
        data,pts=grid(n,out,inc,unit,1,mirror,False)
        assert len(old(n))<unit
        assert (data[0]+1)*(data[1]+1)*(unit+1)<big
        F=len(old(n))
        want=big*(len(send)+len(recv))+unit*(F+g-len(send))+(F-h)
        data[2]=want-1
        if not mirror:
            union={p[:2]:out.get(p[:2],0)for r in profiles[n] for p in r}
            crosscheck(n,grid(n,union,inc,unit,1,False,False)[0],want)
            crosscheck(n,data,want)
        info,table=run(binary,data)
        actual=table[0][0]
        print('Barrier',n,'profile',tag,'want',want,'got',actual,'peak',info[0],flush=True)
        assert actual==want
        checks.append(actual)
    return checks

def crosscheck(n,data,want):
    # Check the four assignments directly, without the optimizing scanner.
    H,W=data[:2]
    [(a,b,digits)]=[(int(a),int(b),s) for line in Path('labelled.txt').read_text().splitlines()
                    for k,a,b,s in [line.split()] if int(k)==n]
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
