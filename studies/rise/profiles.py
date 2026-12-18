from wide import *
from itertools import product
def variants(s):
    return [[None]+[(k,i) for k in keys if k[2]==e for i in range(2) if k[i]==s] for e in SIZE]
def emit(s,t,patches,full=True):
    st=W+2
    label=bytes([max(0,min(10,i)) for i in range(-1,2940)])
    a=bytearray([255])*len(t)
    for p in range(st+1,len(t)-st-1):
      if 1<=p%st<=W:a[p]=label[t[p]+1]
    sets=[]
    for e,options in zip(SIZE,variants(s)):
      start,step,inc={'U':(st+W//2+2,1,st),'L':(st+1,st,1),'B':(H*st+1,1,-st),'R':(st+W,st,-1)}[e]
      acts=[{}]
      for k,i in options[1:]:
        updates={}
        for j,v in enumerate(patches[k]):
          if not v: continue
          y,x=divmod(j,2*BAND+1)
          d=(x-BAND)*(2*i-1)-1
          if d>=0:
            p=start+y*step+d*inc
            w=max(0,v-2)
            if max(w,a[p])>=7:updates[p]=min(w,10)
        if updates not in acts:acts.append(updates)
      sets.append(acts)
    for ix in product(*[range(len(q)) for q in sets]):
      b=a.copy()
      for q,j in zip(sets,ix):
        for p,v in q[j].items():b[p]=v
      sys.stdout.buffer.write((str(s)+''.join(map(str,ix))+'\n').encode())
      sys.stdout.buffer.write(b)
      if not full:return
if __name__=='__main__':
    raw,patches=load()
    single=len(sys.argv)>1 and sys.argv[1]=='single'
    for s in range(1 if single else 8):
        ages=inspect(tile(raw,s),s,ages=True)
        emit(s,ages,patches,not single)
