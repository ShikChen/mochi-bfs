from domain import *
import bundle,ring
from unittest.mock import patch
bottom={(25,-3),(25,1),(27,-3),(27,-1),(27,1),(29,-3),(29,-1),(29,1)}
purple=branches(0)|branches(1)
def division(s):
    r=16-2*s
    side={t for t in U if t[1]*(2*s-1)>0}
    top={t for t in side if t[0]<r}
    border={t for t in top if t[0]==r-1 and abs(t[1])>=7}
    lower=side-purple-bottom-top
    cross={t for t in lower if abs(t[1])==1}
    core=lower-cross
    assert len(top)==33+s and len(border)==4
    return top,border,core,cross
def job(q,c):
    with patch.object(ring,'limits',lambda t,r:8):
        base=bundle.job(q,c)
    top,border,core,cross=division(q//2)
    def idx(seq):return sorted(((i+1)//2,(j+21)//2) for i,j in seq)
    rows=idx(core)+idx(border)+idx(cross)
    assert set(idx(core))<=set(tuple(map(int,t.split()))for t in base.splitlines()[267+int(base.split()[2])+int(base.split()[3]):])
    return base+f'{len(core)} {len(border)} {len(cross)}\n'+''.join(f'{x} {y}\n'for x,y in rows)
