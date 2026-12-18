"""Check the upper bound at all even distances and all six entrances at once."""
import tempfile,subprocess
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    name=Path(tmp).resolve()/'even'
    subprocess.run(['g++','-std=c++17','-O3','-march=native','even.cpp','-o',name],check=True)
    z=subprocess.run([name],capture_output=True,text=True,check=True)
    sizes=[int(s.split()[3]) for s in z.stderr.splitlines()]
    print('Even cap K=2, six entrances together')
    print('States in output frontiers',sum(sizes),'peak',max(sizes))
    print('Upper bound',z.stdout.strip())
    if (sum(sizes),max(sizes),z.stdout.strip())!=(321942912,3723436,'49'):
        raise RuntimeError('unexpected result')
