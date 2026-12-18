from batch import *
from collections import defaultdict
def pad(k):
 v=tpl[k];w,b,c=v[:3]
 def dist(i,j):return min(i,w-i,b+j,c-j)
 a=set();z=set();owners={};lookup={};ends=defaultdict(dict)
 lab=labels(v,sites(k))
 high={p for p,t in lab.items()if t>=10 and p!=(0,0) and dist(*p)<=4}
 sites.cache_clear()
 for idx,(n,path)in enumerate(getboxes(k)):
    a.update(coord(path,p)for p in grow(n)[0])
    z.update(coord(path,p)for p in grow(n)[2])
    W,B,C=seeds[n][0][:3]
    for i,j in rimlist(n):
        p=coord(path,(i,j))
        if dist(*p)!=0:continue
        code=(W*(B+C)//4+((j+B)//2)*(W//2+1)+i//2)
        ends[p][idx]=code
        for r,s in neighbours((i,j)):
            if 0<r<W and -B<s<C:
                q=coord(path,(r,s))
                assert dist(*q)==1
                owners[q]=idx
 assert min(dist(*p)for p in a)>=-1
 assert min(dist(*p)for p in z)>=1
 return {p for p in a if dist(*p)<=1},{p for p in z if dist(*p)==1},high,owners,ends
def upperhigh(k,pk):
 if levels[k]==7:return pk[k][2]
 l,r,x,y=map(int,trees[k][:4])
 return unfold(tpl[l],tpl[r],x,y,upperhigh(l,pk),upperhigh(r,pk))
def deeper(k,pk,tables,audit=None):
 v=tpl[k];w,b,c=v[:3]
 def dist(i,j):return min(i,w-i,b+j,c-j)
 start=set();early=set();owners={};pts=defaultdict(dict)
 high=upperhigh(k,pk)-{(1,-1),(2,0)}
 def okay(p):return p not in high and not any(q in high for q in neighbours(p))
 rows=[]; todo=[]
 for m,path in patches(k):
    a,z,h,ow,en=pk[m]
    j=len(rows)
    start.update(coord(path,p)for p in a);early.update(coord(path,p)for p in z)
    for p,r in ow.items():
        q=coord(path,p); assert q not in owners
        owners[q]=j+r
    for p,t in en.items():
        q=coord(path,p)
        if dist(*q)>=4 and okay(q):pts[q].update({j+r:u for r,u in t.items()})
    todo.append((m,path,j))
    rows.extend(tables[m][0])
 for m,path,base in todo:
    for q,n,edges in borderinfo(m)[1]:
        ok=False
        for i,j,(u,y) in edges:
            x,z=coord(path,(u,y))
            if dist(x,z)==0:ok=True;break
            if any(coord(path,(u+dx,y+(1 if y>0 else -1)))in early for dx in (-1,1)):
                ok=True;break
        if not ok:rows[base+q]=tables[m][1][q]
 index=Counter()
 changed={}
 for p,ids in pts.items():
    U={owners.get(q,-1)for q in neighbours(p)if q in start and okay(q)}
    Z={owners.get(q,-1)for q in neighbours(p)if q in early and okay(q)}
    index[len(U),-1 in U,len(Z)]+=1
    if -1 in U or len(U)>2 or not U:continue
    assert Z<=U
    if len(U)==2 and Z:continue
    if audit is not None:assert audit(k,p)
    for r in U:
        q=ids[r];n,d=rows[r]
        assert d[q]<=1
        changed.setdefault(r,{})[q]=4 if len(U)==1 else 8
 out=Counter()
 for r,(n,d)in enumerate(rows):
    if r in changed:
        e=bytearray(d)
        for q,x in changed[r].items():e[q]=x
        out[n,d,bytes(e)]+=1
    else: out[n,d,d]+=1
 assert sum(out.values())==8192
 return out
def batch2(audit=None):
    pk={};K={};budget={};tables={}
    for k,h in enumerate(levels):
        if h==7:
            data,off,budget[k]=raw(k);tables[k]=data,off
            sites.cache_clear()
            pk[k]=pad(k)
        if h>7:
            (x,u,_),(y,v,_)=ch[k]
            dl,dr=map(int,trees[k][2:4])
            budget[k]=budget[x]+budget[y]+max(u+dl,v+dr)//2-1
        if h==13:K[k]=deeper(k,pk,tables,audit)
        if h>13:K[k]=K[ch[k][0][0]]+K[ch[k][1][0]]
    w,b,_=map(int,Path('pivot96.txt').read_text().splitlines()[0].split())
    return [(K[k],w*b//2-budget[k],tpl[k].F)for k in roots]
