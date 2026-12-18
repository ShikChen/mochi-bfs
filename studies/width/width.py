"""Four-neighbour grids for the width theorem. Uses Python 3.8+, standard library only.
python3 width.py                       # self tests
python3 width.py 11 3                  # one splitter, 3 child grids of height 11
python3 width.py 15 3 2                # first join triples, then a pair
python3 width.py --fit 512 8000        # construction in the proof, padded
python3 width.py --plan 512 8000       # dimensions and outcome without allocating
"""
from collections import deque
import sys


def ceildiv(a, b):
    return (a+b-1)//b


def square(h):
    """The largest square fitting under a two-row header. Return side, leaves, depth."""
    assert h >= 3
    s, leaves, d = 1, 1, 0
    while 2*s+3 <= h-2:
        d += s+1+(s+3)//2+2
        s, leaves = 2*s+3, 4*leaves
    return s, leaves, d


def steps(h, branches):
    # Fields: height, width, distance to last layer, last layer, fanout, gap
    s, count, d = square(h)
    w, d = s+1, d+s//2+2
    yield h, w, d, count, 1, 0
    for b in branches:
        assert b >= 2 and h+1 > 2*b and w % 2 == 0
        gap = 4*ceildiv((b-1)*w, 2*(h+1-2*b))
        assert (gap//4)*(h-1) >= (b-1)*(gap+w)//2
        w, h = b*(w+gap), h+2
        count *= b
        d += (b-1)*(w//b)+2+gap
        yield h, w, d, count, b, gap


def fit(H, W):
    """Uses an integer ceiling of W**(2/H) before the cap. No floating point."""
    assert 1 <= H <= W
    if H < 128:
        # A single point is sufficient for the asymptotic argument at bounded H.
        return None, []
    lo, hi = 1, H//128
    while lo < hi:
        mid = (lo+hi)//2
        if pow(mid, H) >= W*W:
            hi = mid
        else:
            lo = mid+1
    A = lo
    h0 = ceildiv(H, A)
    fan = []
    state = steps(h0, fan)
    h, w = next(state)[:2]
    while h+2 <= H:
        b = ceildiv(16*A*h, H)
        fan.append(b)
        h, w = next(state)[:2]
        if w > W:
            fan.pop()
            break
    return h0, fan


def layout(h0, branches, target=None, straight=False):
    """Set straight=True only to compare to a control grid with no delays."""
    levels = list(steps(h0, branches)) if h0 is not None else [(1, 1, 0, 1, 1, 0)]
    H, W = target or levels[-1][:2]
    assert H >= levels[-1][0] and W >= levels[-1][1]
    rows = [bytearray(b'.'*W) for i in range(H)]

    def horizontal(y, x, z):
        rows[y][x:z+1] = b'#'*(z+1-x)

    def quad(y, x, s, up=False):
        m = s//2
        if not m:
            rows[y][x] = 35
            return
        a = (s-3)//2
        for i in range(m+1):
            rows[y+(2*m-i if up else i)][x+m] = 35
        horizontal(y+m, x+a//2, x+s-1-a//2)
        for u in [x, x+s-a]:
            for v in (y+m-1, y+m+1):
                rows[v][u+a//2] = 35
            quad(y, u, a, True)
            quad(y+s-a, u, a)

    def place(y, x, level):
        h, w, _, _, b, gap = levels[level]
        if not level:
            s = w-1
            horizontal(y, x, x+s//2)
            rows[y+1][x+s//2] = 35
            quad(y+2, x, s)
            return
        p = w//b
        horizontal(y, x, x+(b-1)*p)
        for j in range(b):
            a = x+j*p
            rows[y+1][a] = 35
            extra = 0 if straight else (b-1-j)*p//2
            for u in range(a, a+gap, 4):
                d = min(extra, h-3)
                extra -= d
                for v in range(y+2, y+2+d):
                    rows[v][u] = rows[v][u+2] = 35
                horizontal(y+2+d, u, u+2)
                rows[y+2][u+3] = 35
            assert extra == 0
            place(y+2, a+gap, level-1)
    if h0 is not None:
        place(0, 0, len(levels)-1)
    rows[0][0] = 83
    return [bytes(row) for row in rows]


def verify(rows):
    """Independent BFS. Also check that the induced grid graph really is a tree."""
    w = len(rows[0])+2
    g = b'.'*w + b''.join(b'.'+r+b'.' for r in rows) + b'.'*w
    q = deque([g.index(b'S')])
    seen = bytearray(len(g))
    seen[q[0]] = 1
    visits, degree = 0, 0
    hist = []
    while q:
        hist.append(len(q))
        for _ in range(len(q)):
            u = q.popleft()
            visits += 1
            for v in (u-1, u+1, u-w, u+w):
                if g[v] != 46:
                    degree += 1
                    if not seen[v]:
                        seen[v] = 1
                        q.append(v)
    assert visits == g.count(b'#')+1 and g.count(b'S') == 1
    assert degree == 2*(visits-1)
    return hist


def test():
    n, cells = 0, 0
    def run(h, fan, box=None):
        nonlocal n, cells
        a = layout(h,fan,box)
        d, size = list(steps(h,fan))[-1][2:4] if h is not None else (0,1)
        hist = verify(a)
        assert d == len(hist)-1 and hist[-1] == max(hist) == size
        n += 1
        cells += len(a)*len(a[0])
    for h in range(3, 45):
        run(h, [])
        for b in range(2, min(10,h//2)+1):
            run(h, [b])
            if h < 22 and b <= 4:
                for c in range(2, min(5,h//2+1)+1):
                    run(h,[b,c])
    for box in [(1, 2), (3, 10), (128,128), (256,400), (256,4096), (512,8000)]:
        run(*fit(*box),box)
    print('OK', n, 'boards,', cells, 'cells')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled.')
    args = sys.argv[1:]
    if not args:
        test()
        raise SystemExit()
    plan = args[0] == '--plan'
    target = None
    if plan or args[0] == '--fit':
        target = tuple(map(int,args[1:]))
        h0, fan = fit(*target)
    else:
        h0, *fan = map(int,args)
    if plan:
        print('height width distance last-layer fanout gap')
        for row in steps(h0, fan) if h0 is not None else [(1,1,0,1,1,0)]:
            print(*row)
    else:
        g = layout(h0,fan,target)
        sys.stdout.buffer.write(f'{len(g)} {len(g[0])}\n'.encode())
        for row in g:
            sys.stdout.buffer.write(row+b'\n')
