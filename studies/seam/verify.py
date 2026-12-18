"""Regenerate and compare the BFS and integer DP verification reports."""
from pathlib import Path
import subprocess
import sys
import tempfile

if not __debug__:
    raise RuntimeError("Please enable assertions")

root = Path(__file__).resolve().parent


def checked(args, report):
    content = subprocess.check_output(args, cwd=root)
    if content != (root / report).read_bytes():
        sys.stdout.buffer.write(content)
        raise RuntimeError("Report mismatch: " + report)
    print(report, "OK", content.decode("ascii").splitlines()[-1], flush=True)


checked([sys.executable, "check.py"], "lower-report.txt")
with tempfile.TemporaryDirectory(prefix="mochi-") as build:
    exe = str(Path(build) / "bound")
    subprocess.run(["g++", "-O3", "-std=c++17", "bound.cpp", "-o", exe],
                   cwd=root, check=True)
    checked([exe], "bound-report.txt")
print("Both lower bounds, all subpool tests and all frequency bounds passed.")
