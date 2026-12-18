"""Rebuild both integer verifiers in a fresh temporary directory."""
from fractions import Fraction
from pathlib import Path
import subprocess
import sys
import tempfile

if not __debug__:
    raise RuntimeError('Run with assertions enabled')

root = Path(__file__).resolve().parent


def checked(args, report, stdin=None):
    content = subprocess.check_output(args, cwd=root, stdin=stdin)
    if content != (root / report).read_bytes():
        sys.stdout.buffer.write(content)
        raise RuntimeError('Report mismatch: ' + report)
    print(report, 'OK', content.decode('ascii').splitlines()[-1], flush=True)


def verify():
    checked([sys.executable, 'check.py'], 'lower-report.txt')
    with tempfile.TemporaryDirectory(prefix='mochi-') as build:
        for src, name in [('cap.cpp', 'cap'), ('proof.cpp', 'upper')]:
            exe = str(Path(build) / name)
            subprocess.run(['g++', '-O3', '-std=c++17', src, '-o', exe],
                           cwd=root, check=True)
            with (root / 'proof.txt').open('rb') as data:
                checked([exe], name + '-report.txt', data if name == 'upper' else None)
    target, core, size = map(int, (root / 'delta.txt').read_text().splitlines()[0].split())
    assert len((root / 'delta.txt').read_text().splitlines()) == size + 1
    L, K = 1306854226426, 653657655458
    U = Fraction(4 * (L-K) - core, 2 * (4 * L + target - core))
    assert U == Fraction(217271266931, 872704809248)
    assert U < Fraction(249, 1000)
    print('All three certificates passed.')


if __name__ == '__main__':
    verify()
