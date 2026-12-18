"""BFS, minimal pruning and prefix checks. Python 3, standard library only.
With --board, write the nested example in the original input-free format.
"""
import sys
from array import array
from pathlib import Path
import amplify
import delay

def profile(rows,D,cuts):
    m=len(rows[0])+2
    blank=b'.'*m
    a=bytearray(blank+b''.join(b'.'+row+b'.' for row in rows)+blank)
    u=a.index(83)
    assert a.count(83)==1
    d=array('i',[-1])*len(a)
    d[u]=0
    q=array('i',[u])
    pivots=[0]
    delta=(-m,-1,1,m)
    counts=bytearray(len(a))
    for r in range(D):
        start=pivots[-1]
        pivots.append(len(q))
        for j in range(start,len(q)):
            u=q[j]
            for dx in delta:
                v=u+dx
                if a[v]==35 and d[v]==-1:
                    d[v]=r+1
                    q.append(v)
                if d[v]==r+1:counts[v]+=1
        assert len(q)>pivots[-1]
    pivots.append(len(q))
    T=pivots[-1]-pivots[-2]
    # Bottom-up deletion. Keep exactly those parents that own
    # at least one remaining child with no other parent.
    for r in range(D-1,-1,-1):
        for j in range(pivots[r],pivots[r+1]):
            u=q[j]
            children=[u+x for x in delta if d[u+x]==r+1]
            if not any(counts[v]==1 for v in children):
                d[u]=-1
                for v in children:counts[v]-=1
    assert d[q[0]]==0
    M=E=0
    vals={}
    last=0
    for r in range(D):
        k=0
        for j in range(pivots[r],pivots[r+1]):
            u=q[j]
            if d[u]<0:continue
            k+=1
            p=sum(d[u+x]==r-1 for x in delta) if r else 0
            assert p==counts[u] and int(r>0)<=p<=2
            assert any(d[u+x]==r+1 and counts[u+x]==1 for x in delta)
            E+=p
        M+=k
        assert last<=k<=T and 0<=E-M+1<=k-1
        last=k
        if D-r in cuts:
            vals[D-r]=(M,k,E-M+1)
    assert len(vals)==len(cuts)
    print('side',len(rows),'D',D,'T',T,'cut: (vertices, frontier, cycles)',vals)
    return vals,T

def make():
    z=Path(__file__).with_name('corner8.txt').read_text().splitlines()[1:]
    a,s,t=amplify.construct([r.replace('S','#') for r in z],1)
    # Small terminal tiles, then two additional layers of forced delays.
    for n,D in [(220,11500),(1600,250000)]:
        board,stats=delay.pack(n,D,a,s,t)
        print('pack',stats,file=sys.stderr)
        s,t=D,stats[-1]
        a=[r.decode().replace('S','#') for r in board]
    return board,s,t

def run():
    board,D,t=make()
    if len(sys.argv)>1:
        assert sys.argv[1:] == ['--board']
        print(len(board),len(board[0]))
        print(*(r.decode() for r in board),sep='\n')
        return
    values,total=profile(board,D,{1,2000,6000,12000,30000,150000})
    assert total==t
    # Build sixteen forced copies of the same long path.
    a,data=delay.grid(320,25600,1)
    b,extra=amplify.square([r.decode().replace('S','#') for r in a],2)
    rows=[bytearray(r.encode())for r in b]
    rows[0][0]=83
    values,T=profile(rows,25600+extra,{1,4000,8000,18000,25600})
    assert T==16*data[-1] and values[4000][1]==16
    assert values[4000][0]>=16*(25600-4000)

if __name__=='__main__':
    if not __debug__:raise SystemExit('Keep assertions enabled.')
    run()
