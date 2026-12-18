"""Realize a finite sequence of macroscopic path lengths.
The total requested reserve is measured in board cells. Rounding, bus
distances and finite terminal patches can shift shorter paths slightly.
"""
from fractions import Fraction as F
from pathlib import Path
import sys
import delay,amplify,branches

def layout(n,lens,level=2):
    assert lens and lens[0]*3<2*n*n
    assert list(lens)==sorted(lens,reverse=True) and lens[-1]>0
    delta=F(2*n*n-3*sum(lens),2*len(lens))
    assert delta>0
    z=Path(__file__).with_name('corner8.txt').read_text().splitlines()[1:]
    tile,s,t=amplify.construct([r.replace('S','#') for r in z],level)
    board=[bytearray(b'.'*n) for _ in range(n)]
    def put(x,y,a):
        for j,row in enumerate(a):
            board[y+j][x:x+len(row)]=row.replace(b'S',b'#')
    def weight(seq):
        return 3*F(sum(seq),2)+delta*len(seq)
    heads=[lens[0]]
    def rec(x,y,width,height,seq,d):
        if len(seq)==1:
            data,stats=delay.rectangle(width,height,d,tile,s,t)
            put(x,y,data)
            return stats[-1]
        a,b=seq[:2]
        origin=0
        if a>b:
            w=6*((width-4)//6)
            h=(a-b-2*w-5)//(2*w//3+2)
            h=6*((h-3)//6)+3
            assert h>=3 and h+12<height
            put(x,y,delay.snake(w,h))
            d-=delay.length(w,h)+2
            origin=w+3
            y+=h+7
            height-=h+7
            board[y-1][x+origin]=35
        left=round((width-1)*weight([b])/(weight(seq[1:])+weight([b])))
        right=width-left-1
        end=left+1
        board[y][x:x+max(origin,end)+1]=b'#'*(max(origin,end)+1)
        board[y+1][x]=board[y+1][x+end]=35
        heads.append(d-max(0,origin-end)-1)
        z=rec(x,y+2,left,height-2,[b],d-origin-2)
        return z+rec(x+end,y+2,right,height-2,seq[1:],d-abs(origin-end)-2)
    total=rec(0,0,n,n,lens,lens[0])
    board[0][0]=83
    return board,sorted(heads,reverse=True),total

def test(n,lens,emit=False):
    board,heads,T=layout(n,lens)
    if emit:
        print(n,n)
        print(*(r.decode()for r in board),sep='\n')
        return
    print('requested',lens,'branch lengths',heads)
    cuts={x for h in heads for x in (h-1,h,h+1) if x<=heads[0]}
    # Additional paths only start after the last large fork.
    values,total=branches.profile(board,heads[0],cuts)
    assert total==T
    for q,(M,width,cycles) in values.items():
        assert M==sum(max(0,h-q+1)for h in heads)
        assert width==sum(h>=q for h in heads) and cycles==0

if __name__=='__main__':
    if not __debug__:raise SystemExit('Keep assertions enabled.')
    if len(sys.argv)>1:
        test(1600,[512000,256000,128000],True)
    else:
        test(1600,[512000,256000,128000])
        test(1200,[180000,180000,90000])
        test(1500,[450000,180000,180000,90000])
