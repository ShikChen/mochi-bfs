"""Recompute the two reports in a clean directory. Python 3.9+ and GNU C++17."""
from fractions import Fraction
from pathlib import Path
from hashlib import sha256
import subprocess
import tempfile

if not __debug__:
    raise RuntimeError("Enable assertions")

src = Path(__file__).resolve().parent
root = src / "strip.bin"
with tempfile.TemporaryDirectory() as td:
    tmp = Path(td)
    (tmp / "strip.bin").write_bytes(root.read_bytes())
    (tmp / "paths.txt").write_bytes((src / "paths.txt").read_bytes())
    (tmp / "marks.bin").write_bytes((src / "marks.bin").read_bytes())
    (tmp / "bends.txt").write_bytes((src / "bends.txt").read_bytes())
    (tmp / "mix.txt").write_bytes((src / "mix.txt").read_bytes())
    print("strip.bin SHA-256", sha256(root.read_bytes()).hexdigest(), flush=True)
    for file, report in [("sample", "geometry-report.txt"), ("verify", "upper-report.txt")]:
        subprocess.run(["g++", "-std=c++17", "-O3", str(src / (file + ".cpp")),
                        "-o", str(tmp / file)], check=True, cwd=tmp)
        got = subprocess.check_output([str(tmp / file)], cwd=tmp)
        print(got.decode(), end="", flush=True)
        assert got == (src / report).read_bytes()
ratio = Fraction(got.decode().split("upper ")[-1].strip())
assert ratio == Fraction(460992285, 2*10**9) < Fraction(461741845,2000000000)
assert 100 * ratio == Fraction("23.04961425")
print("Verified upper bound", ratio, "=", "23.04961425%")
