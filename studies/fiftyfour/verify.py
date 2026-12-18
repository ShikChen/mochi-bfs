"""Check stored boards by ordinary BFS. Optional modes recompute the upper bounds."""
from pathlib import Path
from collections import deque
from subprocess import run, PIPE, DEVNULL
import sys,tempfile

def bfs(B,code,show=False,wide=False):
    C=26-B
    points=[(i,j) for i in range(1,18) for j in range(2-B-i%2,C,2)]
    s=f'{int(code,16):0{len(points)}b}'
    assert len(s)==len(points) and len(code)==(len(s)+3)//4
    mask={p for p,e in zip(points,s) if e=='1'}
    if wide:
        assert {p for p in mask if p[0]==1 and p[1]<=2} == {(1,-1)}
        assert (2,-2) not in mask and (2,0) in mask
    else:
        assert {p for p in mask if p[0]<=2 and p[1]<=2} == {(1,-1),(2,0)}
    real={((i+j)//2,(i-j)//2) for i,j in mask}
    dist={(0,0):0}
    q=deque(dist)
    while q:
        x,y=q.popleft()
        for v in [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]:
            if v in real and v not in dist:
                dist[v]=dist[x,y]+1
                q.append(v)
    assert len(dist)==1+len(real)
    D=max(dist.values())
    if show:
        for i in range(1,18):
            print(''.join('.' if (i,j) not in mask else
                          'O' if dist[(i+j)//2,(i-j)//2]==D else '#'
                          for j in range(2-B-i%2,C,2)))
    return D,sum(x==D for x in dist.values())

def pack(B,lines):
    tkn=[[int(x,16) for x in s] for s in lines]
    root=B//2-1
    assert len(tkn)==8 and all(len(r)==12 for r in tkn)
    mask={(1,-1)}
    for r in range(8):
        for c in range(12):
            if tkn[r][c]:
                mask.add((2*r+2,2*c+2-B))
    for i in range(9):
        for j in range(13):
            if i==0 and j<=root+1:
                continue
            vals={tkn[r][c] for r in (i-1,i) for c in (j-1,j)
                  if 0<=r<8 and 0<=c<12} - {0}
            if vals and (max(vals)==1 or max(vals)==min(vals)+1):
                mask.add((2*i+1,2*j+1-B))
    bits=''.join(str(int((i,j) in mask)) for i in range(1,18)
                 for j in range(2-B-i%2,26-B,2))
    return f'{int(bits,2):0{(len(bits)+3)//4}x}'

def compute(exe,B,D,reverse=None,wide=False):
    if reverse is None:
        reverse=int(B>=14)
    args=[exe,str(B//2-1),str((D-1)//2),str(reverse),'8','12','1',str(int(wide))]
    a=run(args,check=True,stdout=PIPE,stderr=DEVNULL,text=True).stdout.split()
    code=pack(B,a[1:])
    assert bfs(B,code,wide=wide)==(D,int(a[0]))
    return int(a[0])

def stored():
    rows={}
    for line in Path('boards.txt').read_text().splitlines():
        d,b,f,code=line.split()
        d,b,f=map(int,(d,b,f))
        assert bfs(b,code)==(d,f)
        assert (d,b) not in rows
        rows[d,b]=f,code
    assert len(rows)==60
    print(' D / B    8 10 12 14 16 18')
    for d in range(3,22,2):
        print(f'{d:>6}  ',*(f'{rows[d,b][0]:2d}' for b in range(8,19,2)))
    print('60 BFS checks passed.')
    return rows

def main():
    rows=stored()
    mode=sys.argv[1:]
    if not mode:
        return
    if mode[0]=='show':
        d,b=map(int,mode[1:])
        print(bfs(b,rows[d,b][1],True))
    elif mode[0] in ('one','short','full','wide'):
        with tempfile.TemporaryDirectory() as temp:
            exe=Path(temp).resolve()/'solve'
            run(['g++','-O3','-std=c++17','solve.cpp','-o',exe],check=True)
            todo=[x for x in sorted(rows) if x[0]<=11] if mode[0]=='short' else sorted(rows) if mode[0]=='full' else [(19,10),(19,12)] if mode[0]=='wide' else [(19,10)]
            for d,b in todo:
                f=compute(exe,b,d,wide=(mode[0]=='wide'))
                assert f==rows[d,b][0]
                print('D B F',d,b,f,'OK',flush=True)
    else:
        raise SystemExit('use show D B, one, short, full, or wide')

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    main()
