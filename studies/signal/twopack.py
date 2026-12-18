"""Test the two arrays of copies used to hit a prescribed square size."""
from amplify import square, turn, header, profile
from collections import deque

def array(board,d):
    a,b=len(board),len(board[0])
    g=4
    while (g//4)**3<d:g+=4
    p=b+2-b%2+g
    r=(d-4)//p
    assert r>0 and g*(a-1)//2>=d
    width=r*p
    rows=[bytearray(b'.'*width) for j in range(a+2)]
    x=(r-1)*p
    rows[0][:x+1]=b'#'*(x+1)
    for i in range(r):
        u=i*p
        rows[1][u]=35
        for j,line in enumerate(board):rows[j+2][u+g:u+g+b]=line.encode()
        left=(x-u)//2
        for col in range(u,u+g,4):
            t=min(left,a-1)
            left-=t
            for j in range(2,2+t):
                rows[j][col]=rows[j][col+2]=35
            rows[2+t][col:col+3]=b'###'
            rows[2][col+3]=35
        assert left==0
    return [s.decode() for s in rows],r,2+g+x

def test(board,d):
    hist=profile(board)
    steps=0
    while True:
        b,delta=square(board,steps)
        w=len(b)
        if w**4>=d**3:break
        steps+=1
    assert w**4<16*d**3
    b,r1,k1=array(b,d)
    b,r2,k2=array(turn(b),d)
    assert len(b)<=d-2 and len(b[0])<=d-4
    b=header([row.ljust(d,'.') for row in b],0,d//2)
    b.extend(['.'*d]*(d-len(b)))
    offset=delta+k1+k2+2+d//2
    copies=(4**steps)*r1*r2
    dist=[bytearray(s.encode()) for s in b]
    q=deque([(0,d//2)])
    dist[0][d//2]=46
    trace=[]
    while q:
        trace.append(len(q))
        for i in range(len(q)):
            r,c=q.popleft()
            for a,z in [(r,c-1),(r,c+1),(r-1,c),(r+1,c)]:
                if 0<=a<d and 0<=z<d and dist[a][z]==35:
                    dist[a][z]=46
                    q.append((a,z))
    assert trace[offset:]==[v*copies for v in hist]
    print(d,'base',len(board),'w',w,'array',r1,r2,'copies',copies,'round',offset+hist.index(max(hist))+1,'synchronized',max(hist)*copies)

if __name__=='__main__':
    if not __debug__:raise SystemExit('Keep assertions enabled')
    for d in (253,509,1021):
        for board in [['#'],['###','##.','#..'],['####','####','####','####']]:
            test(board,d)
