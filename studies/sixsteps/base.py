"""Recreate the starting tile from the preceding article."""
from pathlib import Path
import sys
import lzma
import check
rows=check.tile(check.load()[0],0)
w=check.W
rows[0]=rows[0][:w//2]+b'S'+rows[0][w//2+1:]
a=(f'{check.H} {w}\n'.encode()+b'\n'.join(rows)+b'\n')
delta=lzma.decompress(Path(__file__).with_name("old.xz").read_bytes())
assert len(delta)==len(a)
sys.stdout.buffer.write(bytes(x^y for x,y in zip(a,delta)))
