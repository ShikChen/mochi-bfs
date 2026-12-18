"""Check all inequalities in the nested-square argument, with exact integers.
No solver or floating point operations are needed to verify the bounds.
"""
from fractions import Fraction as F
from pathlib import Path
from collections import Counter
import sys

def schedule(rounds):
    plan=[(1,j) for j in range(1,33)]
    for e in range(1,rounds):
        plan.extend([(2**e,j) for j in range(17,33)])
    return plan


def lower(file):
    with Path(file).open() as f:
        n=int(next(f))
        plan=schedule((n-16)//16)
        assert n==len(plan)
        w=[]
        for s,k in plan:
            assert list(map(int,next(f).split()))==[s,k]
            base=[]
            for y in range((k+1)//2):
                row=list(map(int,next(f).split()))
                assert len(row)==y+1 and min(row)>=0
                base.append(row)
            def get(x,y):
                a,b=sorted((min(x,k-1-x),min(y,k-1-y)))
                return base[b][a]
            w.append([[get(x,y) for x in range(k)] for y in range(k)])
        assert not f.read().strip()
    D=sum(map(sum,w[-1]))
    tests=0
    prev=0
    for i,(s,k) in enumerate(plan):
        assert s*k-prev==s
        prev=s*k
        if i+1==len(plan): break
        h=plan[i+1][0]//s
        assert h in (1,2)
        for a in range(h+1):
            for b in range(h+1):
                drop=sum(max(0,h*w[i][y][x]-w[i+1][(y+b)//h][(x+a)//h])
                         for y in range(k) for x in range(k))
                D=max(D,(drop+h-1)//h)
                tests+=1
    assert D>0
    gain=F(w[0][0][0],2*D)
    print('last level',prev,'tables',n,'offset checks',tests,'normalizer',D)
    print('coefficient >=',gain,'~',float(gain))
    assert gain>F(96146,100000)
    tail=sum(F(1,k*k) for k in range(17,33))/(2*plan[-1][0])
    print('with the extension of (6):',float(gain+tail))
    return gain+tail


def upper(file):
    # Every row of the text file contains a nonnegative multiplier.
    # Stage geometry determines which rows refer to an edge, a translation
    # or the final mass. The row order does not depend on an LP implementation.
    with Path(file).open() as f:
        rounds,D=map(int,next(f).split())
        assert D>0
        data=list(map(int,f.read().split()))
        assert min(data)>=0
    nums=iter(data)
    plan=schedule(rounds)
    def key(i,x,y):
        k=plan[i][1]
        u,v=sorted((min(x,k-1-x),min(y,k-1-y)))
        return (i,u,v)
    cost=0
    bal=Counter()
    for i,(s,j) in enumerate(plan):
        if i+1==len(plan):
            tau=next(nums)
            cost+=64*tau
            for y in range(j):
                for x in range(j):
                    bal[key(i,x,y)]+=2*tau
            break
        h=plan[i+1][0]//s
        used={}
        limit=Counter()
        for a in range(h//2+1):
            for b in range(a+1):
                pairs=Counter()
                for x in range(j):
                    for y in range(j):
                        e=(key(i,x,y),key(i+1,(x+a)//h,(y+b)//h))
                        if e not in used: used[e]=next(nums)
                        pairs[e]+=1
                price=next(nums)
                cost+=price
                for e,t in pairs.items():
                    limit[e]+=price*t
        for (u,v),x in used.items():
            # Clip tiny numerical excess before summing exact inequalities.
            mu=min(x,limit[u,v])
            bal[u]+=2*mu
            bal[v]-=(2//h)*mu
    assert next(nums,None) is None
    bal[0,0,0]-=2*D
    deficit=sum(max(0,-v) for v in bal.values())
    # Every cell of a feasible schedule is at most 96 by the terminal estimate.
    ans=F(2*cost+96*deficit,4*D)
    print('dual rows',len(data),'cost',cost,'twice residual',deficit,'scale',D)
    print('coefficient <=',ans,'~',float(ans))
    return ans


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    root=Path(__file__).parent
    lo=lower(sys.argv[1] if len(sys.argv)>1 else root/'scores.txt')
    hi=upper(sys.argv[2] if len(sys.argv)>2 else root/'ceiling.txt')
    assert F(961883,1000000)<lo<=hi<F(961885,1000000)
