"""Choose a cyclic subsequence of ports, paying for absences and time jumps.
No external dependencies. All costs are integers.
"""
from random import Random


def choose(times, weights, jump, price):
    n=len(times)
    assert n==len(weights) and min([price,jump]+list(weights))>=0
    # The empty choice is allowed.
    prefix=[0]
    for w in weights:
        prefix.append(prefix[-1]+w)
    best=prefix[-1]
    saved=[]
    rank={t:i for i,t in enumerate(sorted(set(times)),1)}
    size=len(rank)
    for start in range(n):
        low=[None]*(size+1)
        high=[None]*(size+1)
        pred=[-1]*n

        def insert(tree,i,pair):
            while i<=size:
                if tree[i] is None or pair<tree[i]:
                    tree[i]=pair
                i+=i&-i

        def minimum(tree,i):
            ans=None
            while i:
                if tree[i] is not None and (ans is None or tree[i]<ans):
                    ans=tree[i]
                i-=i&-i
            return ans

        last=-1
        for i in range(start,n):
            r=rank[times[i]]
            rev=size+1-r
            value=jump*times[i]
            if i==start:
                d=prefix[i]+price
            else:
                a=minimum(low,r)
                b=minimum(high,rev)
                options=[]
                if a is not None:options.append((a[0]+value,a[1]))
                if b is not None:options.append((b[0]-value,b[1]))
                cost,pred[i]=min(options)
                d=cost+prefix[i]+price
            insert(low,r,(d-prefix[i+1]-value,i))
            insert(high,rev,(d-prefix[i+1]+value,i))
            total=d+prefix[-1]-prefix[i+1]+jump*abs(times[i]-times[start])
            if total<best:
                best=total
                last=i
        if last!=-1:
            saved=[]
            while last!=-1:
                saved.append(last)
                last=pred[last]
            saved.reverse()
    return best,saved


def objective(times, weights, jump, price, kept):
    selected=[times[i] for i in kept]
    return (sum(w for i,w in enumerate(weights) if i not in kept)
            +price*len(kept)
            +jump*sum(abs(x-y) for x,y in zip(selected,selected[1:]+selected[:1])))


if __name__=='__main__':
    if not __debug__:raise SystemExit('Please enable assertions.')
    rng=Random(2027)
    for test in range(500):
        n=rng.randrange(11)
        t=[rng.randrange(11) for i in range(n)]
        w=[rng.randrange(51) for i in range(n)]
        j,p=rng.randrange(9),rng.randrange(15)
        best,kept=choose(t,w,j,p)
        assert best==objective(t,w,j,p,kept)
        assert best==min(objective(t,w,j,p,[i for i in range(n) if z>>i&1])
                         for z in range(1<<n))
    print('500 exact comparisons passed')
