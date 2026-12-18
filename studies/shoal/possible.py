"""Classify the intersections with U for every possible L20."""
from collection import *
import subprocess
def encode(t):
    return ''.join(f'{i} {j}\n'for i,j in sorted(t))
def verify_all():
    choices=verify()
    extra=set.union(*(inc(s,j,3)for s,j in product([0,1],repeat=2)))
    skip=excluded(extra)
    assert len(skip)==12 and skip<=cm and not skip&set.union(*patches[:4])
    assert len(trunk)==11 and len(prior)==2 and len(extra)==8
    assert len(set.union(*patches[:4]))==66
    for s,j in product([0,1],repeat=2):
        for h in range(4):assert len(excluded(inc(s,j,h)))==cost[h]
    known={t-skip for p,t in family().values()}
    assert len(known)==96
    good=data(U)
    candidates=[U-skip-set.union(*r)for r in product(*choices)if good(skip|set.union(*r))]
    assert known<=set(candidates) and len(candidates)==400
    unknown=[r for r in candidates if r not in known]
    s=encode(trunk)+''.join(f'10 {len(r)}\n'+encode(prior)+encode(extra)+encode(r) for r in unknown)
    records=[list(map(int,row.split()))for row in subprocess.check_output(['./fill'],input=s,text=True).splitlines()]
    assert len(records)==len(unknown)==304 and not any(k for k,c in records)
    print('400 candidates, 304 ruled out, 96 remain. Nodes',sum(c for _,c in records),flush=True)
    from bfsall import check
    check()
    print('All 144 classifications verified')
if __name__=='__main__':verify_all()
