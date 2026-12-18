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
    print("strip.bin SHA-256", sha256(root.read_bytes()).hexdigest(), flush=True)
    for file, report in [("sample", "geometry-report.txt"), ("verify", "upper-report.txt")]:
        subprocess.run(["g++", "-std=c++17", "-O3", str(src / (file + ".cpp")),
                        "-o", str(tmp / file)], check=True, cwd=tmp)
        got = subprocess.check_output([str(tmp / file)], cwd=tmp)
        print(got.decode(), end="", flush=True)
        assert got == (src / report).read_bytes()
ratio = Fraction(got.decode().split("upper ")[-1].strip())
assert ratio == Fraction(479622144, 2*10**9) < Fraction(653196050853,2630278927744)
assert 100 * ratio == Fraction("23.9811072")
print("Verified upper bound", ratio, "=", "23.9811072%")
