"""With maximal retention inside U, rule out all forbidden extra centres."""
from panels import *
from possible import encode
import subprocess
from itertools import combinations
extras=set.union(*(inc(s,j,3)for s,j in product([0,1],repeat=2)))
D=excluded(extras)
test={v for row in coords()for v in row if v[0]%2 and (v[0]>1 or v[1]>2)and not near(*v)&(trunk|prior)}-U
rest=sorted(test-set(W[0]+W[1]))
def invalid(j,h):
    ok=options(j,h)
    assert all(m & n in ok for m in ok for n in range(8))
    return [m for m in range(1,8)if m not in ok and all((m^(1<<a)) in ok for a in range(3)if m>>a&1)]
def check():
    assert len(test)==119 and len(rest)==113
    stats=Counter()
    for code,(p,t)in sorted(picks.items()):
        goal=encode(t-D)
        assert len(t-D)==119
        masks=[([x],-1,0)for x in rest]
        for s,h in product(range(2),range(4)):
            for m in invalid(code[s],h):masks.append((sorted(new_sites(s,m)),s,h))
        inp=encode(trunk)+str(len(D))+'\n'+encode(D)+''.join(f'10 {119+len(x)} {side} {h}\n'+encode(prior)+encode(extras)+encode(x)+goal for x,side,h in masks)
        records=[list(map(int,row.split()))for row in subprocess.check_output(['./restrict'],input=inp,text=True).splitlines()]
        assert len(records)==len(masks)
        for task,(k,n,*w)in zip(masks,records):
            assert not k,(code,task,k,n,w)
            stats['nodes']+=n
            stats['other'if task[1]<0 else 'six']+=1
    print('All forbidden sets excluded',stats,flush=True)
if __name__=='__main__':check()
