"""Print the 53-target example or test a custom slanted grid read from a file."""
from pathlib import Path
import sys
from lower import bfs, leaf
if not __debug__:
    raise RuntimeError('Keep assertions enabled')

w,b,c=18,10,16
if len(sys.argv)==1:
    m,A=leaf(Path('sample53.txt').read_text())
    assert m[:5]==(w,b,c,19,53)
    for i in range(1,w):
        print(''.join('#' if (i,j) in A else '.' for j in range(2-b-i%2,c,2)))
else:
    lines=Path(sys.argv[1]).read_text().splitlines()
    assert len(lines)==17
    A=set()
    for i,line in enumerate(lines,1):
        js=range(2-b-i%2,c,2)
        assert len(line)==len(js) and set(line)<=set('.#')
        A.update((i,j)for j,ch in zip(js,line) if ch=='#')
    shape=bfs(w,b,c,A)
    print(shape)
    if shape.D==19 and shape.F>=54:
        print('Reached the target!')
    else:
        print('Goal: D=19 and F>=54')
    bits=''.join(str(int((i,j)in A))for i in range(1,w) for j in range(2-b-i%2,c,2))
    print(w,b,c,format(int(bits,2),'0'+str((len(bits)+3)//4)+'x'))
