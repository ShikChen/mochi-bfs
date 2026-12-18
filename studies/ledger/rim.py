"""Carry possible final centres and unresolved seam faces along the bounding box."""
from batch import *
from array import array
def pack(data):return array('h',(x for p in data for x in p))
def fields(data):
    it=iter(data)
    return zip(it,it)

def profile(k):
    v=tpl[k]
    def rim(p):
        i,j=p
        return min(i,v.W-i,v.B+j,v.C-j)
    start=set()
    for n,path in getboxes(k):
        start.update(coord(path,p)for p in grow(n)[0])
    assert min(map(rim,start))>=-1
    lab=labels(v,sites(k))
    high={p for p,t in lab.items()if p!=(0,0)and t>=10 and rim(p)<=4}
    assert {(1,-1),(2,0)}<=high
    sites.cache_clear()
    return pack([]),pack(p for p in start if rim(p)<=3),pack(high),0
def merge(k,first,second):
    (l,u,_),(r,v,_)=ch[k]
    w,b,c=tpl[k][:3]
    a,x,y,z=first;d,X,Y,Z=second
    dl,dr=map(int,trees[k][2:4])
    def trans(A,B):
        yield from ((u+j,-i)for i,j in fields(A))
        yield from ((v+j,i)for i,j in fields(B))
    def rim(i,j):return min(i,w-i,b+j,c-j)
    gap=set(trans(a,d))
    gap.update((i,0)for i in range(2,w,2))
    gap.update((2,j)for j in range(2-b,0,2))
    assert len(gap)==len(a)//2+len(d)//2+w//2+b//2-2
    go=set(trans(x,X))
    high=unfold(tpl[l],tpl[r],dl,dr,fields(y),fields(Y))
    assert {(1,-1),(2,0)}<=high
    next_high=pack(p for p in high if rim(*p)<=4)
    high-={(1,-1),(2,0)}
    def okay(p):return p not in high and all(q not in high for q in neighbours(p))
    # If no possible predecessor remains, the face cannot be used by
    # a goal or as a paid passage from a centre labelled 1 to its parent.
    dead=z+Z;pending=[]
    for p in gap:
        if not okay(p):
            dead+=1
        elif rim(*p)==2:
            pending.append(p)
        elif not any(q in go and okay(q)for q in neighbours(p)):
            dead+=1
    return pack(pending),pack(p for p in go if rim(*p)<=3),next_high,dead
def lowerK(limit=17):
    prev={};dead={};baseline={}
    for h in range(7,97):
        now={}
        for k,t in enumerate(levels):
            if t!=h:continue
            if h==7:
                now[k]=profile(k);baseline[k]=0
                continue
            (l,u,_),(r,v,_)=ch[k]
            dl,dr=map(int,trees[k][2:4])
            stem=max(u+dl,v+dr)//2-1
            baseline[k]=baseline[l]+baseline[r]+stem
            if h<=limit:
                now[k]=merge(k,prev[l],prev[r])
                dead[k]=now[k][-1]
            else:dead[k]=dead[l]+dead[r]+stem
        if 7<h<=limit:print('Height extra',h,min(dead[k]-baseline[k] for k in now),max(dead[k]-baseline[k] for k in now),flush=True)
        prev=now
    return [dead[k]-baseline[k]for k in roots]
if __name__=='__main__':
 import sys
 c=lowerK(int(sys.argv[1])if len(sys.argv)>1 else 17)
 print('cut',c,c[0]/2**96,c[0]/tpl[roots[0]].F)
