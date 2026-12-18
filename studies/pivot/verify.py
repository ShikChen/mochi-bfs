"""All tests use the supplied masks, Python's standard library and GNU C++17."""
from pathlib import Path
import tempfile
import sys
import subprocess

root=Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError('Keep assertions enabled')


def compare(args,report,data=None):
    out=subprocess.check_output(args,cwd=root,input=data)
    if out!=(root/report).read_bytes():
        sys.stdout.buffer.write(out)
        raise RuntimeError("Different result for "+report)
    print(report, 'OK', out.decode().strip().splitlines()[-1],flush=True)


compare([sys.executable,'lower.py'],'lower-report.txt')
compare([sys.executable,'challenge.py'],'sample53-grid.txt')
assert subprocess.check_output([sys.executable,'challenge.py','sample53-grid.txt'],cwd=root).splitlines()[-1]==(root/'sample53.txt').read_bytes().strip()
compare([sys.executable,'same.py'],'same-report.txt')
for k in (5,96):
    lines=(root/f'pivot{k}.txt').read_text().splitlines()[2:]
    assert [z for z in lines if len(z.split())==4]==(root/f'leaves{k}.txt').read_text().splitlines()
with tempfile.TemporaryDirectory(prefix="mochi-pivot-") as d:
    exe=str(Path(d)/'cap')
    subprocess.run(['g++','-std=c++17','-O3','free.cpp','-o',exe],cwd=root,check=True)
    data=subprocess.check_output([sys.executable,"tables.py"],cwd=root)
    compare([exe],'free-report.txt',data)
print('All integer and BFS checks passed.')
