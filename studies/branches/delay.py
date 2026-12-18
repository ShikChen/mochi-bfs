"""Build an induced prefix of density 2/3. Continue with a rectangular
version of the one-quadrant prescribed-time construction in wave.py.
Run with no arguments to test, or e.g. python3 delay.py 800 160000 2.
"""
from collections import deque
from array import array
from pathlib import Path
import sys
import amplify

def bfs(a,x0=0,y0=0):
    n,m=len(a),len(a[0])
    d=[array('i',[-1])*m for _ in range(n)]
    d[y0][x0]=0
    assert a[y0][x0]==35
    q=deque([(x0,y0)])
    while q:
        x,y=q.popleft()
        for b,c in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if 0<=b<m and 0<=c<n and a[c][b]==35 and d[c][b]<0:
                d[c][b]=d[y][x]+1
                q.append((b,c))
    return d

def length(w,h):
    assert w>0 and h>0 and w%6==0 and h%6==3
    return 2*w*h//3+2*(w+h)+5

def snake(w,h):
    a=[bytearray(b'.'*(w+4))for _ in range(h+6)]
    def mark(x,y):
        assert 0<=x<w+4 and 0<=y<h+6 and a[y][x]==46
        a[y][x]=35
    for y in range(h):
        for x in range(w):
            if (x+y)%3!=2: mark(x+2,y+2)
    # Join successive diagonal bands along the outer two rows or columns.
    for t in range((w+h)//3-1):
        s=3*t
        if t%2==0:
            if s<w:
                x=s+3
                for i in range(4):mark(x+i,0)
                mark(x,1);mark(x+3,1)
            else:
                y=s-w+3
                for i in range(4):mark(w+3,y+i)
                mark(w+2,y);mark(w+2,y+3)
        else:
            if s<h:
                y=s+3
                for i in range(4):mark(0,y+i)
                mark(1,y);mark(1,y+3)
            else:
                x=s-h+3
                for i in range(4):mark(x+i,h+3)
                mark(x,h+2);mark(x+3,h+2)
    for y in range(4):mark(0,y)
    mark(1,3)
    mark(w+2,h)
    for y in range(h,h+6):mark(w+3,y)
    d=bfs(a)
    L=length(w,h)
    assert sum(row.count(35) for row in a)==L+1 and d[-1][-1]==L
    return a

def grid(n,D,level):
    src=[s.replace('S','#') for s in Path(__file__).with_name('corner8.txt').read_text().splitlines()[1:]]
    tile,s,peak=amplify.construct(src,level)
    return pack(n,D,tile,s,peak)

def pack(n,D,tile,s,peak):
    a,stat=rectangle(n,n,D,tile,s,peak)
    return a,(n,)+stat[2:]

def rectangle(width,height,D,tile,s,peak):
    n=max(width,height)
    # Prescribe the distance of the selected layer, even in a nested tile.
    assert len(tile)%2==0 and tile[0][0]=="#"
    w=(width-4)//6*6
    h=(D-s-5*n-2*w-5)//(2*w//3+2)
    h=(h-3)//6*6+3
    assert w>0 and 3<=h<=height-6
    a=snake(w,h)
    L=length(w,h)
    for row in a:row.extend(b'.'*(width-w-4))
    a.extend(bytearray(b'.'*width) for _ in range(height-len(a)))
    M,H=w+4,height-h-5
    T=D-L
    assert 5*n<=T-s<5*n+4*w+12
    k=len(tile)
    local=bfs([row.encode() for row in tile])
    g=4*max(1,(T-s+2*k-3)//(2*(k-1)))
    p,q=k+g+2,k+4
    def put(x,y):
        assert 0<=x<M and 0<=y<H
        a[h+5+y][M-1-x]=35
    copies=[]
    bottom=0
    for Y in range(3,H-k-1,q):
        end=0
        for X in range(5+(T-s)%2,M-g-k+1,p):
            diff=T-X-Y-2-g-s
            assert diff>=0 and diff%2==0
            end,bottom=X,Y
            put(X,Y+1)
            need=diff//2
            for u in range(X,X+g,4):
                z=min(k-1,need)
                need-=z
                for j in range(Y+2,Y+3+z):
                    put(u,j);put(u+2,j)
                put(u+1,Y+2+z);put(u+3,Y+2)
            assert need==0
            copies.append((X+g,Y+2))
            for j,row in enumerate(tile):
                for i,c in enumerate(row):
                    if c=='#':put(X+g+i,Y+2+j)
        if end:
            for x in range(3,end+1):put(x,Y)
    assert copies, (width,height,k,g,M,H)
    for x in range(1,4):put(x,0)
    for y in range(1,bottom+1):put(3,y)
    dist=bfs(a)
    for x0,y0 in copies:
        for j,row in enumerate(local):
            for i,t in enumerate(row):
                assert dist[h+5+y0+j][M-1-x0-i]==(-1 if t<0 else D-s+t)
    found=sum(row.count(D)for row in dist)
    assert found>=peak*len(copies)
    a[0][0]=ord('S')
    return a,(width,height,D,w,h,L,T,len(copies),peak*len(copies),found)

if __name__=='__main__':
    if not __debug__:raise SystemExit('Keep assertions enabled.')
    if len(sys.argv)>1:
        a,stats=grid(*map(int,sys.argv[1:]))
        print(*stats,file=sys.stderr)
        print(len(a),len(a))
        print(*(s.decode() for s in a),sep='\n')
    else:
        for i in range(1,13):
            for j in range(12):snake(6*i,6*j+3)
        print('144 induced paths passed')
        print('n D w h delay remainder copies guaranteed measured')
        for args in [(512,35001,2),(800,160000,2),(829,245001,2),
                     (1000,500000,3),(1200,840000,2),(1367,1100001,3)]:
            print(*grid(*args)[1])
