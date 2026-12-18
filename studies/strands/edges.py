from boards import *
def crossings(k,z):
  v=tpl[k]
  P={};N={}
  E=boxes2(k,z);K=[keys.index(t)for t in E]
  for i,(n,path) in enumerate(getboxes(k)):
    a=K[i]
    w,b,c=seeds[n][0][:3]
    for name,t,x,y in [('L',j,0,j)for j in range(2-b,c,2)]+[('R',j,w,j)for j in range(2-b,c,2)]+[('D',j,j,-b)for j in range(2,w,2)]+[('U',j,j,c)for j in range(2,w,2)]:
        u,s=coord(path,(x,y))
        if s==0:
            (N if i<len(E)//2 else P).setdefault(u,[]).append((a,name,t,i))
  out={}
  for u in N.keys()&P.keys():
    if len(N[u])!=1 or len(P[u])!=1:continue
    (a,x,t,i),=N[u];(b,y,r,j),=P[u]
    out.setdefault((i,j,a,x,b,y),[]).append((u,t,r))
  return {k:sorted(v)for k,v in out.items()}
