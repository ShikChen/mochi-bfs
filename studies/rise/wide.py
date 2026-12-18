"""Python 3 標準函式庫。python3 wide.py 驗證下界。
python3 wide.py --build 2 0 > example.txt 生成拼接兩次的 000 號盤面。
"""
from array import array
from collections import Counter, deque
from fractions import Fraction
import lzma
from pathlib import Path
import sys

H, W, D = 1791, 2303, 2938
BAND = 68
MARGIN = 2
SIZE = {'U': W // 2, 'L': H, 'B': W, 'R': H}


def left(s):
    return 1 + 2*(s >> 2) + 4*(s & 1)


def right(s):
    return 2*(s >> 2) + 2*(s & 2)


def descend(key):
    # 由父圖上的兩條對向邊，找出實際相接的子圖邊。
    a, b, e = key
    if e == 'U':
        return [(right(a), right(b), 'L')]
    if e == 'L':
        return [(left(a), left(b), 'B')]
    if e == 'R':
        return [(right(a), right(b), 'B')]
    return [(left(a), left(b), 'R'), (right(a), right(b), 'R')]


initial = Counter((left(s), right(s), 'U') for s in range(8))
keys = set(initial)
while True:
    expanded = keys | {v for u in keys for v in descend(u)}
    if expanded == keys:
        break
    keys = expanded
keys = sorted(keys)
assert len(keys) == 24


def load():
    data = lzma.decompress(Path(__file__).with_name('wide.xz').read_bytes())
    pos = H*W
    patches = {}
    for key in keys:
        size = (2*BAND+1)*SIZE[key[2]]
        patches[key] = data[pos:pos+size]
        pos += size
    assert pos == len(data)
    return data[:H*W], patches


def tile(raw, s):
    table = bytes(ord('#') if v & (1 << s) else ord('.') for v in range(256))
    data = raw.translate(table)
    return [data[i:i+W] for i in range(0, len(data), W)]


def inspect(rows, s, ages=False):
    assert rows[0][W//2] == 35 and rows[0][:W//2] == b'.'*(W//2)
    if s & 1:
        assert all(r[0] == 46 for r in rows)
    if s & 2:
        assert all(r[-1] == 46 for r in rows)
    if s & 4:
        assert rows[-1] == b'.'*W
    stride = W+2
    g = bytearray(b'.'*stride + b''.join(b'.'+r+b'.' for r in rows) + b'.'*stride)
    t = array('h', [-1])*len(g)
    start = stride+1+W//2
    q = deque([start])
    g[start] = 46
    t[start] = D
    peak = last = 0
    while q:
        last = len(q)
        peak = max(peak, last)
        for _ in range(last):
            p = q.popleft()
            age = t[p]-1
            for j in (p-1,p+1,p-stride,p+stride):
                if g[j] == 35:
                    assert age >= 0
                    g[j] = 46
                    t[j] = age
                    q.append(j)
    assert 35 not in g and t.count(0) == last == peak
    if ages:
        return t
    # 每條邊保留原標號與補丁外的兩層，用來檢查跨界相鄰關係。
    base = stride+1
    borders = {}
    for e, first, step, inward in [
        ('U', base+W//2+1, 1, stride),
        ('B', base+(H-1)*stride, 1, -stride),
        ('L', base, stride, 1),
        ('R', base+W-1, stride, -1)
    ]:
        borders[e] = [t[first+i*step+j*inward]
                      for i in range(SIZE[e]) for j in range(BAND+2)]
    return last, borders


def check_patch(key, patch, borders):
    a, b, e = key
    r = BAND+2
    width = 2*r+1
    base = []
    for i in range(SIZE[e]):
        off = i*r
        base.extend(borders[a][e][off:off+r][::-1])
        base.append(-1)
        base.extend(borders[b][e][off:off+r])
    grid = base.copy()
    affected = set()
    for i, v in enumerate(patch):
        if not v:
            continue
        y, x = divmod(i, 2*BAND+1)
        assert abs(x-BAND)+MARGIN <= min(y,SIZE[e]-1-y)
        p = y*width+x+2
        assert base[p] < 32 and v-2 < 32
        grid[p] = v-2
        affected.update((p,p-1,p+1,p-width,p+width))
    for p in affected:
        k = grid[p]
        if k < 0:
            continue
        adj = (grid[p-1], grid[p+1], grid[p-width], grid[p+width])
        assert k+1 in adj
        assert all(j == -1 or abs(j-k) == 1 for j in adj)
    return grid.count(0)-base.count(0)


def certify(raw, patches):
    total = 0
    borders = {}
    for s in range(8):
        count, borders[s] = inspect(tile(raw,s),s)
        total += count
        print(f'{s:03b}   D={D}   T={count}', flush=True)
    four_w = {k: 1 if k[2] == 'L' else 2 for k in keys}
    sums = Counter()
    for k in keys:
        incoming = sum(four_w[u]*descend(u).count(k) for u in keys)
        assert 2*four_w[k] == 4*initial[k]+incoming
        assert sum(len(descend(v)) for v in descend(k)) <= 2
        gain = check_patch(k, patches[k], borders)
        print(''.join(map(str,k)), gain)
        sums[k[2]] += gain
    extra = Fraction(sum(sums[e]*(1 if e=='L' else 2) for e in SIZE),4)
    lower = (total+extra)/(8*(H+1)*(W+1))
    print('base',total,'gains',dict(sums),'weighted',extra)
    print(f'lower = {lower} = {float(lower):.10%}')
    assert lower == Fraction(23878129,132120576) > Fraction(5968189,33030144)


def pieces(key, depth):
    """回傳沿接縫的區段。None 是上一層留下的中央格。"""
    if depth == 0:
        return [(key, False)]
    sub = descend(key)
    if len(sub) == 1:
        return pieces(sub[0], depth-1)
    left_part = pieces(sub[0], depth-1)
    reverse = [(k, not flip) for k, flip in reversed(left_part)]
    return reverse + [(None, False)] + pieces(sub[1], depth-1)


def build(raw, patches, level, side):
    if level == 0:
        return tile(raw,side)
    a, b = left(side), right(side)
    l = build(raw,patches,level-1,a)
    r = build(raw,patches,level-1,b)
    h, w = len(l),len(l[0])
    out = [bytearray(bytes(x[::-1])+(b'#' if i<=w//2 else b'.')+bytes(y))
           for i,(x,y) in enumerate(zip(zip(*l),zip(*r)))]
    offset = w//2+1
    for key, reverse in pieces((a,b,'U'), level-1):
        if key is None:
            offset += 1
            continue
        length = SIZE[key[2]]
        for i,v in enumerate(patches[key]):
            if v:
                y,x = divmod(i,2*BAND+1)
                if reverse:
                    y = length-1-y
                out[offset+y][h-BAND+x] = 46 if v==1 else 35
        offset += length
    assert offset == w
    return list(map(bytes,out))


if __name__ == '__main__':
    if not __debug__:
        sys.exit('請不要關閉 Python 的 assert 檢查。')
    raw, patches = load()
    if len(sys.argv) == 1:
        certify(raw,patches)
    else:
        assert len(sys.argv)==4 and sys.argv[1]=='--build'
        level,side = map(int,sys.argv[2:])
        assert 0 <= level <= 4 and 0 <= side < 8
        rows = build(raw,patches,level,side)
        m = len(rows[0])//2
        assert rows[0][m] == 35
        rows[0] = rows[0][:m]+b'S'+rows[0][m+1:]
        sys.stdout.buffer.write(f'{len(rows)} {len(rows[0])}\n'.encode())
        sys.stdout.buffer.write(b'\n'.join(rows)+b'\n')
