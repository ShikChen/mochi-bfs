"""Check the graph identity and the upper bound. No LP solver needed."""
from fractions import Fraction
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent


def check(src, name, build):
    exe = str(Path(build) / name)
    subprocess.run(['g++', '-O3', '-std=c++17', src, '-o', exe], cwd=root, check=True)
    with (root / 'proof.txt').open('rb') as data:
        actual = subprocess.check_output([exe], cwd=root,
                                         stdin=data if name == 'upper' else subprocess.DEVNULL)
    if actual != (root / (name + '-report.txt')).read_bytes():
        sys.stdout.buffer.write(actual)
        raise RuntimeError('Report mismatch for ' + src)
    print(name, 'OK', actual.decode('ascii').splitlines()[-1], flush=True)


def verify():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    with tempfile.TemporaryDirectory(prefix='mochi-') as build:
        check('geo.cpp', 'geometry', build)
        check('proof.cpp', 'upper', build)
    old = (root / 'delta.txt').read_text().splitlines()
    flow = (root / 'flow.txt').read_text().splitlines()
    t, c, count = map(int, old[0].split())
    assert len(old) == count + 1 and count == 826
    assert len(flow) == int(flow[0]) + 1
    dt, dc, *prices = map(int, (root / 'rank.txt').read_text().split())
    assert len(prices) == 39 and min(prices) >= 0
    assert t + dt > 0 and c + dc >= 0
    assert prices[-4:] == [0] * 4
    L, K = 1306854226426, 653657655458

    def ratio(target, core):
        return Fraction(4 * (L - K) - core, 2 * (4 * L + target - core))

    upper = ratio(t + dt, c + dc)
    assert ratio(t, c) == Fraction(217271266931, 872704809248)
    assert upper == Fraction(653196050853, 2630278927744)
    assert upper < Fraction(651813800833, 2621945330534)
    print('Both checks passed. R* <=', upper)


if __name__ == '__main__':
    verify()
