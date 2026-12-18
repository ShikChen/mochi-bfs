from ten import *
from joins import bfs
def alt(n):
 v,base=seeds[n]
 row=Path('changes.txt').read_text().splitlines()[n-1].split()
 assert int(row[0])==n
 change={tuple(map(int,t.split(',')))for t in row[1:]}
 points=base^change
 sh=bfs(*v[:3],points)
 assert sh[:5]==v[:5]
 org=timing[n]; t=labels(sh,points)
 assert {p:t[p]for p in t if t[p]>=10}=={p:org[p]for p in org if org[p]>=10}
 new={p for p in t if t[p]==0}
 if n==6:
    assert (old(n)-new,new-old(n))==({(3,9)},{(1,11)})
 return sh,points,len(old(n)-new)
alts={n:alt(n) for n in seeds}
def build(k,idx):
 if k not in ch:
    n=leaves.index(' '.join(trees[k]))+1
    return alts[n][:2] if next(idx) else seeds[n]
 l,r,e,f=map(int,trees[k][:4])
 a,x=build(l,idx)
 b,y=build(r,idx)
 shape=join(a,b,e,f)
 grid=unfold(a,b,e,f,x,y)
 assert bfs(*shape[:3],grid)==shape
 return shape,grid
def check():
 print('Changes per type',[alts[i][2]for i in seeds])
 assert all(1<=alts[i][2]<=8 for i in seeds)
 verified=0
 vals=[]
 for k,h in enumerate(levels):
    if h<2:vals.append(None);continue
    if h==2:
        leaves0=[n for n,p in getboxes(k)]
        # The fourth leaf stays fixed at node 6. The third leaf must keep the original layout in these six nodes.
        mask=7 if k==6 else 11 if k in (9,15,28,41,49,65) else 15
        original=labels(tpl[k],sites(k))
        base={p:d for p,d in original.items() if d>=10}
        for action in range(16):
            if action&~mask:continue
            sh,grid=build(k,iter([(action>>i)&1 for i in range(4)]))
            assert sh[:5]==tpl[k][:5] and (sh.bits&tpl[k].bits)==tpl[k].bits
            lab=labels(sh,grid)
            assert {p:d for p,d in lab.items() if d>=10}==base
            assert len([p for p,d in lab.items() if d==0 and original.get(p)!=0])==sum(alts[n][2]for i,n in enumerate(leaves0)if action>>i&1)
            expected=set()
            for i,(n,path) in enumerate(getboxes(k)):
                if not (action>>i&1):continue
                v,pts,_=alts[n]
                altlabel=labels(v,pts)
                for q,d in altlabel.items():
                    if d==0:expected.add(coord(path,q))
            for i,(n,path) in enumerate(getboxes(k)):
                if not (action>>i&1):expected.update(coord(path,q)for q in old(n))
            assert {p for p,d in lab.items()if d==0}==expected
            verified+=1
        a=[alts[n][2]for i,n in enumerate(leaves0)if mask>>i&1]
        vals.append((len(a),sum(a),a.count(1)))
    else:
        a,b=[vals[i]for i,u,s in ch[k]]
        vals.append(tuple(x+y for x,y in zip(a,b)))
 for k in map(int,Path('pivot96.txt').read_text().splitlines()[1].split()):
    a,b,c=vals[k]
    assert 10000*a>=7888*2**96 and 10000*b>=648*tpl[k].F and c>=8
    assert a>625*10**26
    print('Independent choices',k,a,b,c)
 print('Four-leaf boards tested',verified)
if __name__=="__main__":check()
