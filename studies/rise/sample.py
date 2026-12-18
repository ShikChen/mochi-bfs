from array import array
import json,sys
from functools import lru_cache
from pathlib import Path
def example(a,S,y,x):
 D=(1,-1,S,-S)
 def adj(p):return [p+d for d in D]
 r=7
 allp=[(y+i)*S+x+j for i in range(14) for j in range(9)]
 cold={p for p in allp if a[p]==0}
 goal=set(p for p in allp if ((p//S+p%S)&1) and a[p]<r and max(a[z] for z in adj(p))<r)
 def walk(path):
  q=path[-1];t=len(path)
  if t==8:
   yield list(reversed(path));return
  for p in adj(q):
   if p in path or any(z in path[:-1] for z in adj(p)):continue
   if t==r:
    if a[p]!=r:continue
   elif a[p]>=r or any(a[z]>=(r+(t==r-1)) for z in adj(p)):continue
   yield from walk(path+[p])
 opts={p:list(walk([p])) for p in sorted(goal)}
 opts={p:v for p,v in opts.items() if v}
 assert cold<=opts.keys()
 def flatten(p):return (p//S-y+7)*23+(p%S-x+7)
 def rem(route):return frozenset(z for p in route[:5] for z in adj(p) if z in opts)
 lib={}
 for p,v in opts.items():
  d={rem(route):route for route in v}
  lib[p]=[(b,d[b]) for b in d if not any(c<b for c in d)]
 @lru_cache(None)
 def solve(m):
  a=[(k,p) for p in m if (k:=min(len(b&m) for b,_ in lib[p]))]
  if not a:return len(m)
  k,p=max(a)
  return max(solve(m-{p}),max(solve(m-b) for b,_ in lib[p]))
 upper=solve(frozenset(lib))
 assert len(cold)<=upper
 out=dict(y=y,x=x,hi=[(flatten(i*S+j),min(8,a[i*S+j])) for i in range(y-7,y+21) for j in range(x-7,x+16) if a[i*S+j]>=7],old=sorted(map(flatten,cold)),opts={flatten(p):[[list(map(flatten,v)),sorted(map(flatten,b))] for b,v in q] for p,q in lib.items()},upper=upper)
 print(y,x,len(cold),len(lib),upper,max(len(b) for b in lib.values()),flush=True)
 return out
if __name__=='__main__':
 from wide import load,inspect,tile
 a=inspect(tile(load()[0],0),0,ages=True)
 out=example(a,2305,344,298)
 assert len(out['opts'])==36 and out['upper']==len(out['old'])==24
 data=json.dumps(out,separators=(',',':'))
 assert ('const data='+data+';') in Path(__file__).with_name('explore.html').read_text()
 print('verified',len(out['opts']),'candidates and',sum(map(len,out['opts'].values())),'representative paths')
