"""Very thin strips, width 2**n.  Examples: python3 comb.py 11 7 > board.txt"""
from functools import lru_cache
import sys
from width import verify


def params(h):
    if h < 11:
        return 1, 1
    r = (h-3).bit_length()-1
    return r+1, (1 << r)//5


@lru_cache(None)
def count(h,n):
    if h < 3:
        return 1
    a,b = params(h)
    return 1+b*sum(count(h-2,j) for j in range(1,n-a+1))


def build(height,n):
    assert height >= 1 and n >= 1
    g = [bytearray(b'.'*(1 << n)) for _ in range(height)]

    def place(y, origin, sign, h, bits):
        N = 1 << bits
        def at(d,x):
            g[y+d][origin+sign*x] = 35
        for i in range(N-1):
            at(0,i)
        if h < 3:
            return
        a,b = params(h)
        for m in range(1,bits-a+1):
            w = 1 << m
            if h < 11:
                x = N-2-w
                at(1,x)
                place(y+2,origin+sign*x,-sign,h-2,m)
                continue
            z = w << (a-1)
            for j in range(b):
                x = N-2*z+5*w*j
                at(1,x)
                extra = (N-2-x-5*w)//2
                assert 0 <= extra <= w*(h-3)
                for u in range(x,x+4*w,4):
                    d = min(extra,h-3)
                    extra -= d
                    for v in range(2,2+d):
                        at(v,u)
                        at(v,u+2)
                    at(2+d,u)
                    at(2+d,u+1)
                    at(2+d,u+2)
                    at(2,u+3)
                assert extra == 0
                place(y+2,origin+sign*(x+4*w),sign,h-2,m)
    place(0,0,1,height,n)
    g[0][0] = ord('S')
    return [bytes(row) for row in g]


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled.')
    if len(sys.argv) == 1:
        boards = cells = 0
        for h in range(1,40):
            for n in range(1,13):
                a = build(h,n)
                hist = verify(a)
                assert len(hist)==(1 << n)-1 and max(hist)==hist[-1]==count(h,n)
                boards += 1
                cells += h*(1 << n)
        print('OK',boards,'boards,',cells,'cells')
    elif sys.argv[1] == '--count':
        print(count(*map(int,sys.argv[2:])))
    else:
        h,n = map(int,sys.argv[1:])
        g = build(h,n)
        sys.stdout.buffer.write(f'{h} {1 << n}\n'.encode()+b'\n'.join(g)+b'\n')
