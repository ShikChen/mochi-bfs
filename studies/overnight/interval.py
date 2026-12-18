"""Recompute the comparison from the supplied integer reports with Python 3.9+.
The full verification of each proof is in the corresponding studies directory.
"""
from csv import DictReader
from decimal import Decimal, localcontext, ROUND_CEILING
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import re

if not __debug__:
    raise RuntimeError('Enable assertions and run again')
folder = Path(__file__).resolve().parent
def pct(x, digits, upward=False):
    with localcontext() as c:
        c.prec = 80
        if upward:
            c.rounding = ROUND_CEILING
        d = Decimal(x.numerator * 100) / x.denominator
        return f"{d:.{digits}f}"

lower = (folder / 'pivot.txt').read_text(encoding='utf-8')
lo = Fraction(re.findall(r'exact (\d+/\d+)', lower)[-1])
assert lo == Fraction(9379238933544849303500589219895, 46251170313103538705905221260376)
prev = Fraction(1)
with (folder / 'bounds.csv').open(encoding='utf-8-sig', newline='') as fp:
    rows = list(DictReader(fp))
for i, row in enumerate(rows):
    key = row['id']
    raw = (folder / (key + '.txt')).read_bytes()
    assert sha256(raw).hexdigest() == row['report_sha256']
    hi = Fraction(re.findall(rb'\bupper\s+(?:=\s+)?(\d+/\d+)', raw)[-1].decode())
    if key == 'stone':
        # Use the total before division and rounding to a single window.
        m = max(int(raw.split((kind+' bound ').encode())[-1].split()[0])
                for kind in ('listed','skipped','missing'))
        assert hi == Fraction((m+3)//4,2*10**9)
        hi = Fraction(m,8*10**9)
    assert lo <= hi < prev
    assert Fraction(int(row['upper_num']),int(row['upper_den'])) == hi
    assert row['upper_pct'] == pct(hi,8,True)
    assert row['gap_pp'] == pct(hi - lo,8)
    if i == 0:
        initial = hi
    change = pct(prev-hi,8) if i else '-'
    print(key.ljust(10),row['upper_pct']+'%', 'gain',change, 'pp', 'gap',row['gap_pp'],'pp')
    prev = hi
print('Exact lower', lo)
print('Exact upper', hi)
print('Remaining gap', pct(hi - lo,14), 'pp')
print('Gap closed', pct(initial - hi,14), 'pp')
print('Within two percentage points?', hi - lo <= Fraction(1,50))
