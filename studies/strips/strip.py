"""Python 3.8+. Generate an H-row construction of width 2**n - 1.
python3 strip.py 5 6 > board.txt
python3 strip.py 3 5 --double > board.txt   # width 2**(n+1) - 1
"""
from collections import deque
from math import comb
from argparse import ArgumentParser
import sys


def construct(h, n, double=False):
    if h < 1 or n < 1:
        raise ValueError("H and n must be positive")
    width = (1 << n) - 1
    w = 2 * width + 1 if double else width
    rows = [bytearray(b'.' * w) for _ in range(h)]

    def branch(y, x, dx, level):
        length = (1 << level) - 2
        for i in range(length + 1):
            rows[y][x + i*dx] = 35
        if y+2 < h:
            for j in range(1, level):
                col = x + (length - (1 << j))*dx
                rows[y+1][col] = 35
                branch(y+2, col, -dx, j)

    if double:
        branch(0, width-1, -1, n)
        branch(0, width+1, 1, n)
        rows[0][width] = 83
    else:
        branch(0, 0, 1, n)
        rows[0][0] = 83
    count = sum(comb(n-1, i) for i in range(min((h-1)//2, n-1)+1))
    return list(map(bytes, rows)), width-1+int(double), count*(1+int(double))


def profile(rows):
    h, w = len(rows), len(rows[0])
    i = rows[0].index(b'S')
    q = deque([(0,i)])
    seen = {(0,i)}
    layers = []
    edges = 0
    while q:
        layers.append(len(q))
        for _ in range(len(q)):
            y,x = q.popleft()
            for a,b in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)):
                if 0 <= a < h and 0 <= b < w and rows[a][b] != 46:
                    edges += 1
                    if (a,b) not in seen:
                        q.append((a,b))
                        seen.add((a,b))
    assert edges == 2*(len(seen)-1)
    assert len(seen) == sum(r.count(b'#') for r in rows)+1
    return layers


def check():
    tested = 0
    for h in range(1,17):
        for n in range(1,11):
            for double in (False, True):
                rows, d, peak = construct(h,n,double)
                a = profile(rows)
                assert len(a) == d+1 and max(a) == a[-1] == peak
                tested += 1
    print(tested, "strip tests passed")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        check()
    else:
        parser = ArgumentParser()
        parser.add_argument("height",type=int)
        parser.add_argument("n",type=int)
        parser.add_argument("--double",action="store_true")
        args = parser.parse_args()
        rows, d, peak = construct(args.height,args.n,args.double)
        print(f"D={d}, T={peak}",file=sys.stderr)
        sys.stdout.buffer.write(f"{len(rows)} {len(rows[0])}\n".encode())
        sys.stdout.buffer.write(b"\n".join(rows)+b"\n")
