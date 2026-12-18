from ten import *
def ranges(n,r,mirror=False):
 assert 1<=r<=9
 a=rings(n)
 s=10-r
 z=(r+1)//2
 pool=set().union(*(a[t]for t in range(s+1,11,2)))
 def axis(k):
    lo=min(p[k]for p in pool);hi=max(p[k]for p in pool)
    return list(range(lo,max(lo+4,hi)+1,2))
 x=axis(0);y=axis(1)
 if mirror:x.reverse()
 if n in (4,6,10,11,13,14,15,16):y.reverse()
 def pos(i,j,k=0):
    return (x[0]+(1 if x[0]<x[1]else -1)*(2*i-k),y[0]+(1 if y[0]<y[1]else -1)*(2*j-k))
 def dom(p):
    if p in a[10]:return 1<<z
    return 1+sum(1<<((t-s+1)//2)for t in range(s+1,11,2)if p in a[t])
 H=len(x);W=len(y)
 assert max(H,W)<=20 and H<=14
 g=[dom(pos(i,j))for j in range(W)for i in range(H)]
 for j in range(W+1):
    for i in range(H+1):g.extend((0,int(pos(i,j,1)in a[s]),0,0))
 assert sum(g[H*W+1::4])==len(a[s])
 cut=(H-1)//2
 return [H,W,caps[n],cut if not mirror else H-1-cut,2*(5-z)]+g
# Upper bounds per leaf for all nine earlier variable layers.
caps=[0,41,48,53,61,68,50,63,57,45,66,54,72,73,66,71,73]
def earlier(binary):
    for mirror in [False,True]:
        total=peak=0
        for n in seeds:
            assert max(Counter(t for t in timing[n].values()if t>=10).values())<=4
            for r in range(1,10):
                data=ranges(n,r,mirror)
                info,tab=run(binary,data)
                assert not tab,(n,r,mirror,tab)
                peak=max(peak,info[0])
                total+=info[1]
        print('Earlier layers',144,'reverse',mirror,'states',total,'peak',peak)
    totals=[]
    for k in range(len(tpl)):
        if k not in ch:
            n=leaves.index(' '.join(trees[k]))+1
            totals.append(caps[n])
        else:totals.append(sum(totals[x]for x,u,v in ch[k]))
    roots=list(map(int,Path('pivot96.txt').read_text().splitlines()[1].split()))
    for i in roots:
        f=tpl[i].F
        assert 9*(2**96)<totals[i]
        assert totals[i]*100000000<94244574*f
        print('Earlier bound',i,totals[i],f)
