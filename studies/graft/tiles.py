"""依序驗證八種邊界的盤面。可用 python3 tiles.py --save 輸出八個文字檔。"""
from fractions import Fraction
from pathlib import Path
import lzma
import sys
from check import check

def main():
    counts = []
    h, w = 1791, 2303
    # 每格一個位元組，第 s 個位元表示第 s 張圖是否有糯米粉。
    raw = lzma.decompress(Path(__file__).with_name('tiles.bin.xz').read_bytes())
    assert len(raw) == h*w
    for side in range(8):
        table = bytes(ord('#') if v & (1 << side) else ord('.') for v in range(256))
        board = raw.translate(table).decode('ascii')
        assert board[w//2] == '#'
        rows = [board[y*w:(y+1)*w] for y in range(h)]
        rows[0] = rows[0][:w//2] + 'S' + rows[0][w//2+1:]
        d, a, peak = check(rows, side)
        assert d == 2938 and a == peak
        print(f"{side:03b}   D={d}   A={a}   T={peak}", flush=True)
        counts.append(a)
        if '--save' in sys.argv:
            with open(f'tile{side}.txt','x') as f:
                print(h, w, file=f)
                print(*rows, sep='\n', file=f)
    # 三個位元由高至低為底邊、右邊、左邊。小圖 s 的左右兩個子圖如下。
    children = [(1+2*(s>>2)+4*(s&1),2*(s>>2)+2*(s&2)) for s in range(8)]
    paired = [counts[l]+counts[r] for l,r in children]
    assert sum(paired) == 2*sum(counts)
    r = Fraction(sum(counts), 8*(h+1)*(w+1))
    print(f"total={sum(counts)}   lower={r} ({float(r):.10%})")
    assert r == Fraction(1474007,8257536) > Fraction(357,2000)

if __name__ == '__main__':
    main()
