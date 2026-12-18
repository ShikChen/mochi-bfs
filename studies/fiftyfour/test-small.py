"""Build in a temporary directory before enumerating the small boards."""
import os, tempfile, subprocess
from pathlib import Path
import small

if not __debug__:
    raise RuntimeError('Enable assertions')
base=Path.cwd()
with tempfile.TemporaryDirectory() as work:
    for name in ('solve','brute'):
        subprocess.run(['g++','-std=c++17','-O3',str(base/(name+'.cpp')),
                        '-o',name],cwd=work,check=True)
    os.chdir(work)
    try:
        small.main()
    finally:
        os.chdir(base)
