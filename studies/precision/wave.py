"""Prescribe the source (zero based) and the target BFS distance.
python3 wave.py 800 400 400 800 2 < corner8.txt > board.txt
python3 wave.py --test
"""
from collections import deque
from pathlib import Path
from array import array
import sys
import amplify


def bfs(board, sx, sy):
    n = len(board)
    stride = n+2
    g = b'.'*stride + b''.join(b'.'+r+b'.' for r in board) + b'.'*stride
    d = array('i', [-1])*len(g)
    start = (sy+1)*stride + sx+1
    assert g[start] == 35
    d[start] = 0
    q = deque([start])
    while q:
        i = q.popleft()
        for j in (i-1, i+1, i-stride, i+stride):
            if g[j] == 35 and d[j] < 0:
                d[j] = d[i]+1
                q.append(j)
    return [d[r*stride+1:r*stride+1+n] for r in range(1,n+1)]


def make(a, n, sx, sy, D, steps):
    assert n>0 and 0<=sx<n and 0<=sy<n and D>=0
    tile,s,peak = amplify.construct(a,steps)
    w = len(tile)
    local = bfs([r.encode() for r in tile],0,0)
    assert sum(r.count(s) for r in local) >= peak
    B = 3
    g = 4*max(1,(D+2*w-3)//(2*(w-1)))
    p,q = w+g+2,w+4
    board = [bytearray(b'.'*n) for _ in range(n)]
    board[sy][sx] = 35
    copies = []
    R,T = n-1-sx,n-1-sy
    def rotate(t,x,y):
        return ((sx+x,sy+y),(sx-y,sy+x),(sx-x,sy-y),(sx+y,sy-x))[t]
    for t,(mx,my) in enumerate(((R,T),(T,sx),(sx,sy),(sy,R))):
        def put(x,y):
            assert 0<=x<=mx and 0<=y<=my
            i,j = rotate(t,x,y)
            board[j][i]=35
        last = 0
        for Y in range(B,my-w,q):
            end = 0
            for X in range(B+2+((D-s)%2),mx-g-w+2,p):
                diff = D-X-Y-2-g-s
                if diff < 0:
                    break
                assert diff%2==0
                end,last = X,Y
                put(X,Y+1)
                need = diff//2
                for u in range(X,X+g,4):
                    z = min(w-1,need)
                    need -= z
                    for j in range(Y+2,Y+3+z):
                        put(u,j)
                        put(u+2,j)
                    put(u+1,Y+2+z)
                    put(u+3,Y+2)
                assert need==0
                copies.append((t,X+g,Y+2))
                for y,r in enumerate(tile):
                    for x,c in enumerate(r):
                        if c=='#':
                            put(X+g+x,Y+2+y)
            if not end:
                break
            for x in range(B,end+1):
                put(x,Y)
        if last:
            for x in range(1,B+1):
                put(x,0)
            for y in range(1,last+1):
                put(B,y)
    # Independent BFS. Check every cell in every copy, including holes.
    dist = bfs(board,sx,sy)
    for t,x0,y0 in copies:
        for y,row in enumerate(local):
            for x,k in enumerate(row):
                i,j = rotate(t,x0+x,y0+y)
                assert dist[j][i] == (-1 if k<0 else D-s+k)
    count = sum(row.count(D) for row in dist)
    assert count >= peak*len(copies)
    board[sy][sx] = ord('S')
    return board,(n,sx,sy,D,w,len(copies),peak*len(copies),count)


def test():
    a = [r.replace('S','#') for r in Path(__file__).with_name('corner8.txt').read_text().splitlines()[1:]]
    print('n sx sy D w copies guaranteed actual')
    for args in [(256,0,0,255,0),(256,0,0,510,0),(256,128,128,256,0),
                 (511,2,91,440,1),(511,442,209,539,1),(800,400,400,800,2),
                 (1000,0,999,1998,2),(512,290,510,5301,2),(360,174,185,0,0)]:
        _,stats = make(a,*args)
        print(*stats)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Keep assertions enabled.')
    if sys.argv[1:] == ['--test']:
        test()
    else:
        b,stats = make(amplify.read(),*map(int,sys.argv[1:]))
        print(*stats,file=sys.stderr)
        print(len(b),len(b))
        print(*(s.decode() for s in b),sep='\n')
