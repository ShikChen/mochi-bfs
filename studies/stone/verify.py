"""Recompute the two reports in a clean directory. Python 3.9+ and GNU C++17."""
from fractions import Fraction
from pathlib import Path
from hashlib import sha256
import subprocess
import tempfile
import lzma

if not __debug__:
    raise RuntimeError("Enable assertions")

src = Path(__file__).resolve().parent
def unpack(name, digest):
    data = lzma.decompress((src / (name + ".xz")).read_bytes())
    assert sha256(data).hexdigest() == digest
    return data

coefficients = unpack("strip.bin", "a32ebdd21dca446fa7cf7a32ea3d48da745694597da598b445c7aa54bc7302a2")
marks = unpack("marks.bin", "9b104e1ed64b2d10d6841bc5eb3cdc07e7e88906518f5384b566cf99278fdf24")
with tempfile.TemporaryDirectory() as td:
    tmp = Path(td)
    (tmp / "strip.bin").write_bytes(coefficients)
    (tmp / "paths.txt").write_bytes((src / "paths.txt").read_bytes())
    (tmp / "marks.bin").write_bytes(marks)
    (tmp / "bends.txt").write_bytes((src / "bends.txt").read_bytes())
    (tmp / "mix.txt").write_bytes((src / "mix.txt").read_bytes())
    print("strip.bin SHA-256", sha256(coefficients).hexdigest(), flush=True)
    for file, report in [("sample", "geometry-report.txt"), ("verify", "upper-report.txt")]:
        subprocess.run(["g++", "-std=c++17", "-O3", str(src / (file + ".cpp")),
                        "-o", str(tmp / file)], check=True, cwd=tmp)
        got = subprocess.check_output([str(tmp / file)], cwd=tmp)
        print(got.decode(), end="", flush=True)
        assert got == (src / report).read_bytes()
ratio = Fraction(got.decode().split("upper ")[-1].strip())
assert ratio == Fraction(459979077, 2*10**9) < Fraction(460647272,2000000000)
def bound(field):
    return int(got.decode().split(field + ' bound ')[-1].split()[0])
total = max(bound('missing'),bound('skipped'),bound('listed'))
assert total == 1839916306
assert (total + 3) // 4 == 459979077
ratio = Fraction(total,8*10**9)
assert 100 * ratio == Fraction("22.998953825")
assert ('upper ' + str(ratio) + '\n').encode() == (src / 'exact-report.txt').read_bytes()
print("Verified upper bound", ratio, "=", "22.998953825%")
