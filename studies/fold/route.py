"""Recreate the two compressed wire lists. Run ./certify --labels first."""
from pathlib import Path
import heapq
import array
from functools import lru_cache
z=array.array('h')
z.frombytes(open('dist','rb').read())
@lru_cache(None)
def dim(k):
 a,b,D=2304,3072,7633
 for _ in range(k):a,b,D=b,2*a,D+b-2
 return a,b,D
w=array.array('h')
w.frombytes(open('dist2','rb').read())
def descend(mask,s):
 return (2|(((mask>>(4+2*s))&3)<<2)|(48*((mask>>s)&1))|(192*((mask>>(2+s))&1)))
def pquery(k,u,v,mask=0):
 A,B,D=dim(k)
 if abs(u)>A or abs(v)>B:return -1
 if k==0:
    i=(u+A)*(B+1)+(v+B)//2
    bit=2*(u>0)+(v>0) if A-abs(u)<40 else 4+2*(v>0)+(u>0)
    return (w if mask&(1<<bit) else z)[i]
 if u<=-2 and v==-(u%2):return D-A-u
 if not v:return -1
 return pquery(k-1,abs(v)-B//2,u,descend(mask,v>0))
def plevel(k,u,v):
 if u<=0 or v<=0:return -1
 return pquery(k,u-dim(k)[0],v-dim(k)[1])
def pports(k,n,threshold=17):
 q=[]
 for x in range(n+1):
  v=n-x;t=plevel(k,x,v)
  if t>=threshold and max(plevel(k,x+1,v-1),plevel(k,x-1,v+1),plevel(k,x-1,v-1))<t:
   q.append((x,t))
 return q

# Merge two time-labelled ports. Store (position, time minus height, height).
def join(q,r,mode=0):
 x,a,h=q[:3];z,b,k=r[:3]
 assert z-x>=4
 # Ideal intersection if feasible; otherwise push site to near high side
 y=max(x+2,min(z-2,(x+z+b-a)//2))
 l=a+y-x;rr=b+z-y
 t=max(l,rr)
 m=(y-x if l<rr else z-y)//4
 c=(abs(l-rr)//2+m-1)//m if m else (0 if l==rr else 100000)
 return (y,t,2+max(h,k)+c,q,r)

# Prioritize joins of adjacent groups, keeping track of occupied heights.
def planner(q,L,gamma=0,alpha=1,delta=0,beta=0):
 profile=[0]*(L+2)
 def comp(t):
    x,v,h,a,b=t
    ax,bx=a[0],b[0]
    low=max(profile[ax-1:bx+2])+2
    for branch in (a,b):
        u,c,_=branch[:3]
        sign=1 if x>u else -1
        length=abs(x-u)
        gap=(v-c-length)//2
        if gap:
          cnt=length//4
          if cnt==0:return 10**6
          s=0
          for r in range(u+sign*3,u+sign*4*cnt,4*sign):
             s+=max(profile[r-2:r+3])+2
          low=max(low,(gap+s+cnt-1)//cnt)
    return low
 dic={i:(i-1,i+1,(x,a,0)) for i,(x,a) in enumerate(q)}
 h=[]
 def add(i):
  if i not in dic:return
  _,j,q=dic[i]
  if j not in dic:return
  r=dic[j][2]
  new=join(q,r)
  a,b,k=new[:3]
  k=comp(new)
  x,u,f=q[:3];y,v,g=r[:3]
  c=b**alpha*k**gamma*(y-x)**delta*max(1,k-max(f,g))**beta
  heapq.heappush(h,(c,b,i,j,u,v))
 for i in dic:add(i)
 while h:
  _,_,i,j,u,v=heapq.heappop(h)
  if i not in dic or j not in dic or dic[i][1]!=j:continue
  a,_,q=dic[i];_,d,r=dic[j]
  if q[1]!=u or r[1]!=v:continue
  z=join(q,r)
  k=comp(z)
  z=(z[0],z[1],k,q,r)
  profile[q[0]:r[0]+1]=[k]*(r[0]-q[0]+1)
  dic[i]=(a,d,z)
  if d in dic:dic[d]=(i,*dic[d][1:])
  del dic[j];add(a);add(i)
 return dic[0][2]

# A U-shaped detour of depth r adds exactly 2r steps.
def fit(tree,L,make=False):
 grid={} if make else None
 profile=[0]*(L+1)
 def put(x,y,t):
    assert 0<=x<=L and y>=0
    assert grid.setdefault((x,y),t)==t
 def lay(tree):
    x,t,h=tree[:3]
    if len(tree)==3:
       if make:put(x,h,t+h)
       return h
    a,b=tree[3:]
    ha,hb=lay(a),lay(b)
    ax,bx=a[0],b[0]
    low=max(profile[ax-1:bx+2])+2
    branches=[]
    for branch,k in [(a,ha),(b,hb)]:
        u,c,_=branch[:3]
        sign=1 if x>u else -1
        delta=abs(x-u)
        gap=t-c-delta
        assert gap>=0 and gap%2==0
        gap//=2
        caps=[]
        if gap:
          for i in range(delta//4):
             r=u+sign*(4*i+3)
             caps.append(max(profile[r-2:r+3])+2)
          assert caps
          low=max(low,(gap+sum(caps)+len(caps)-1)//len(caps))
        branches.append((u,c,k,sign,gap,caps))
    h=low
    profile[ax:bx+1]=[h]*(bx-ax+1)
    if make:
      put(x,h,t+h)
      for u,c,k,sign,gap,caps in branches:
        i,j,w=u,k,c+k
        def path(dx,dy):
          nonlocal i,j,w
          for z in range(abs(dx)+abs(dy)):
            i+=(dx>0)-(dx<0)
            j+=(dy>0)-(dy<0)
            w+=1
            put(i,j,w)
        path(0,h-k)
        for floor in caps:
            r=min(gap,h-floor)
            gap-=r
            path(sign*2,0)
            path(0,-r)
            path(sign*2,0)
            path(0,r)
            if not gap:break
        path(x-i,0)
        assert gap==0 and w==t+h
    return h
 h=lay(tree)
 return h,max(profile),grid

def run(L,name):
 k=0
 while 2*dim(k)[0]<L:k+=2
 q=[]
 for u in pports(k,L,17):
  if not q or q[-1][0]+4<=u[0]:q.append(u)
  elif u[1]>q[-1][1]:q[-1]=u
 if name=="small":
    params=[(4,0,0),(4,.25,0),(4,-.25,.35),(4,0,.35),(2,0,0),(6,.25,.35),(3.5,.25,.35)]
 else:
    params=[(g,d,b) for g in [3,4,5,6,8] for d,b in [(-.15,.35),(.15,.35),(.25,0),(0,0),(0,.4),(.25,.4)]]
 tree=min((planner(q,L,g,1,d,b) for g,d,b in params), key=lambda v:v[2])
 x,t,_=tree[:3]
 h,m,grid=fit(tree,L,True)
 assert h==m
 rows=[[] for i in range(h+1)]
 for (i,j),d in grid.items():
    for key in [(i+1,j),(i,j+1)]:
       if key in grid:assert abs(grid[key]-d)==1
    if j:rows[j].append(i)
 spans=[]
 for j,row in enumerate(rows):
    for i in sorted(row):
       if spans and j==spans[-1][0] and i==spans[-1][2]+1:spans[-1][2]+=1
       else:spans.append([j,i,i])
 filename=Path(name+'-rebuilt.txt')
 with filename.open("w") as f:
    print(L,x,h,len(spans),file=f)
    for row in spans:print(*row,file=f)
 print(name, 'ports',len(q),'height',h,'root',x,'labels',t+h,'spans',len(spans),flush=True)
 assert filename.read_bytes()==Path(name+".txt").read_bytes()
run(5502,"small")
run(36856,"large")
