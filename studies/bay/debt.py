from common import *
import ring, bundle
def job(q,c):
    from unittest.mock import patch
    with patch.object(ring,"limits",lambda t,r:8):
        data=bundle.job(q,c)
    side=q//2
    r=16-2*side;s=2*side-1
    owed=set.union(*(near(*p)for p in inc(side,1,3))) & cm
    assert len(owed)==3 and all(i==r+3 for i,j in owed)
    count=low[side]-owed
    cross={(i,j) for i,j in cm if s*j==1 and i>=r+1}
    up={(i,j) for i,j in cm if i==r-1 and s*j>=7}
    # Upper and seam only scored as lost when a high label already blocks them.
    def idx(s):return sorted(((i+1)//2,(j+21)//2) for i,j in s)
    rows=idx(count)+idx(up)+idx(cross)
    assert len(rows)==(32 if side==0 else 36) and len(set(rows))==len(rows)
    assert set(idx(count))<=set(tuple(map(int,t.split()))for t in data.splitlines()[267+int(data.split()[2])+int(data.split()[3]):])
    return data+f'{len(count)} {len(up)} {len(cross)}\n'+''.join(f'{x} {y}\n'for x,y in rows)
if __name__=='__main__':
 for q,c in product([1,3],range(3)):Path(f'jobs/{q}b{c}').write_text(job(q,c))
