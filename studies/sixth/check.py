"""糰子大家族的單圖反例。只用 Python 3 標準函式庫。
python3 check.py                   檢查 55 × 71 的小圖
python3 check.py seed.txt 8        再拼接八次，直接驗算百萬格
python3 check.py board.txt         驗算更高密度的成品
python3 check.py seed.txt 8 --save myboard.txt
"""
from collections import deque
from fractions import Fraction
from pathlib import Path
import argparse


def read(path):
    first, *rows = Path(path).read_text().splitlines()
    h, w = map(int, first.split())
    assert len(rows) == h and all(len(r) == w for r in rows)
    return rows


def check(rows):
    h, w = len(rows), len(rows[0])
    assert h % 2 and w % 2
    assert all(len(r) == w and set(r) <= set(".#S") for r in rows)
    assert sum(r.count("S") for r in rows) == 1 and rows[0][w // 2] == "S"
    assert all(r[0] == r[-1] == "." for r in rows)
    assert rows[-1] == "." * w and rows[0][:w // 2] == "." * (w // 2)
    size = w + 2
    grid = bytearray(("." * size + "".join("." + r + "." for r in rows) + "." * size).encode())
    start = grid.index(b"S")
    grid[start] = ord(".")
    q = deque([start])
    levels = []
    while q:
        levels.append(len(q))
        for _ in range(len(q)):
            i = q.popleft()
            for j in (i-1, i+1, i-size, i+size):
                if grid[j] == ord("#"):
                    grid[j] = ord(".")
                    q.append(j)
    assert b"#" not in grid
    return len(levels) - 1, levels[-1], max(levels)


def pair(rows):
    # 父圖的每列由子圖的同一欄讀出。左側由下往上讀，右側由上往下讀。
    a = [r.replace("S", "#") for r in rows]
    mid = len(a[0]) // 2
    result = []
    for i, col in enumerate(zip(*a)):
        x = "".join(col)
        spine = "S" if i == 0 else "#" if i <= mid else "."
        result.append(x[::-1] + spine + x)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path", nargs="?", default=Path(__file__).with_name("seed.txt"))
    parser.add_argument("steps", type=int, nargs="?", default=0)
    parser.add_argument("--save")
    args = parser.parse_args()
    if args.steps < 0:
        parser.error("steps 必須非負")
    rows = read(args.path)
    for k in range(args.steps + 1):
        if k:
            d0, a0, w0 = d, a, w
            rows = pair(rows)
        h, w = len(rows), len(rows[0])
        d, a, peak = check(rows)
        if k:
            assert d == d0 + (w0 + 1) // 2 and a == 2 * a0
        r = Fraction(a, (h + 1) * (w + 1))
        assert r > Fraction(1, 6)
        print(f"{k}  {h}x{w}  D={d}  A={a}  T={peak}  T/HW={peak/(h*w):.10%}  lower={r} ({float(r):.10%})")
    if args.save:
        with open(args.save, "x") as out:
            print(h, w, file=out)
            print(*rows, sep="\n", file=out)


if __name__ == "__main__":
    main()
