"""Corner-square amplification and rectangular packing, standard library only.
python3 amplify.py 2 2 1 3 2 < corner8.txt > board.txt
arguments: number of square doublings, vertical group and binary depth,
horizontal group and binary depth. With only the first argument, make a square.
"""
from collections import deque
import sys


def read():
    h,w=map(int,input().split())
    assert h==w
    a=[input().strip() for _ in range(h)]
    assert all(len(s)==w and set(s)<=set('.#S') for s in a)
    assert ''.join(a).count('S')==1 and a[0][0]=='S'
    return [s.replace('S','#') for s in a]


def header(a, start, end):
    w=len(a[0])
    l,r=sorted([start,end])
    return ['.'*l+'#'*(r-l+1)+'.'*(w-r-1),'.'*start+'#'+'.'*(w-start-1)]+a


def turn(a):
    return [''.join(s) for s in zip(*a)]


def square(a,steps):
    n=len(a)
    s=n+2+(n%2==0)
    a=[r.ljust(s,'.') for r in a]+['.'*s]*(s-2-n)
    a=header(a,0,s//2)
    extra=2+s//2
    for _ in range(steps):
        # Top row of each old tile contains its port at column s//2.
        lower=[r+'...'+r for r in a]
        upper=[r+'.#.'+r for r in reversed(a)]
        arm='.'*(s//2)+'#'+'.'*(s//2)
        d=arm+'...'+arm
        u=arm+'.#.'+arm
        mid='.'*(s//2)+'#'*(s+4)+'.'*(s//2)
        a=upper+[u,mid,d]+lower
        extra+=s+1+(s+3)//2+2
        s=2*s+3
        assert len(a)==s and all(len(r)==s for r in a)
    # Three spare rows and columns keep this a square with a corner port.
    extra+=2+s//2
    a=header(a,s//2,0)
    a=[r+'...' for r in a]+['.'*(s+3)]
    return a,extra


def pack(a,r,j):
    h=len(a)
    w=len(a[0])
    if w%2==1:
        w+=1
        a=[s+'.' for s in a]
    elif any(s[-1]=='#' for s in a):
        w+=2
        a=[s+'..' for s in a]
    assert r>=1 and j>=0 and h+1>2*r
    den=2*(h+1-2*r)
    gap=4*max(1,((r-1)*w+den-1)//den)
    pitch=w+gap
    d=(r-1)*pitch+2+gap
    rows=[bytearray(b'.'*(pitch*r)) for _ in range(h+2)]
    rows[0][:(r-1)*pitch+1]=b'#'*((r-1)*pitch+1)
    for i in range(r):
        x=i*pitch
        rows[1][x]=35
        for y,s in enumerate(a):
            rows[2+y][x+gap:x+pitch]=s.encode()
        left=(r-1-i)*pitch//2
        for u in range(x,x+gap,4):
            t=min(left,h-1)
            left-=t
            for y in range(2,2+t):
                rows[y][u]=rows[y][u+2]=35
            rows[2+t][u:u+3]=b'###'
            rows[2][u+3]=35
        assert left==0
    b=[s.decode() for s in rows]
    root=0
    for _ in range(j):
        width=len(b[0])
        assert width%2==0
        line='.'*root+'#'+'.'*(width-root-1)
        b=['.'*root+'#'*(width+1)+'.'*(width-root-1),line*2]+[s*2 for s in b]
        root+=width//2
        d+=width//2+2
    return header(b,root,0),d+2+root


def profile(a):
    h,w=len(a),len(a[0])
    stride=w+2
    g=bytearray(b'.'*stride+b''.join(b'.'+s.encode()+b'.' for s in a)+b'.'*stride)
    q=deque([stride+1])
    assert g[q[0]]==35
    g[q[0]]=46
    ans=[]
    while q:
        ans.append(len(q))
        for _ in range(len(q)):
            u=q.popleft()
            for v in [u-1,u+1,u-stride,u+stride]:
                if g[v]==35:
                    g[v]=46
                    q.append(v)
    return ans


def construct(a,steps,*groups):
    assert steps>=0 and len(groups) in [0,4]
    p=profile(a)
    peak=max(p)
    d=p.index(peak)
    a,extra=square(a,steps)
    d+=extra
    peak*=4**steps
    if groups:
        for r,j in [groups[:2],groups[2:]]:
            a,z=pack(turn(a),r,j)
            d+=z
            peak*=r*(1<<j)
    hist=profile(a)
    assert hist[d]>=peak
    return a,d,peak


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Keep assertions enabled.')
    a,d,k=construct(read(),*map(int,sys.argv[1:]))
    print('round',d+1,'at least',k,file=sys.stderr)
    print(len(a),len(a[0]))
    print('S'+a[0][1:])
    print(*a[1:],sep='\n')
