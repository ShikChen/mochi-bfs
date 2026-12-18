"""Carry possible final centres and unresolved seam faces along the bounding box."""
from batch import *
from array import array
def pack(data):return array('i',(x for p in data for x in p))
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
def merge(k,first,second,live=None):
    (l,u,_),(r,v,_)=ch[k]
    w,b,c=tpl[k][:3]
    a,x,y,z=first;d,X,Y,Z=second
    dl,dr=map(int,trees[k][2:4])
    def trans(A,B):
        yield from ((u+j,-i)for i,j in fields(A))
        yield from ((v+j,i)for i,j in fields(B))
    def rim(i,j):return min(i,w-i,b+j,c-j)
    # Each child pending list is distinct, inside its own open frame.
    # The new positions are outside both frames. No set is needed.
    from itertools import chain
    gap=chain(trans(a,d),((i,0)for i in range(2,w,2)),((2,j)for j in range(2-b,0,2)))
    base=500000
    key=lambda i,j:base*i+j
    assert max(w,b,c)<base//3
    go={key(*p)for p in trans(x,X)}
    def xy(num):
        i=(num+base//2)//base
        return i,num-i*base
    high=unfold(tpl[l],tpl[r],dl,dr,fields(y),fields(Y))
    assert {(1,-1),(2,0)}<=high
    next_high=pack(p for p in high if rim(*p)<=4)
    high-={(1,-1),(2,0)}
    high={key(*p)for p in high}
    adj=(-base-1,-base+1,base-1,base+1)
    def okay(num):return num not in high and all(num+a not in high for a in adj)
    # If no possible predecessor remains, the face cannot be used by
    # a goal or as a paid passage from a centre labelled 1 to its parent.
    dead=z+Z;pending=array("i")
    for p in gap:
        num=key(*p)
        if not okay(num):
            dead+=1
        elif rim(*p)==2:
            pending.extend(p)
        elif not any(num+t in go and okay(num+t)for t in adj):
            dead+=1
        elif live is not None:live.add(p[0]*100000+p[1])
    return pending,pack(p for p in map(xy,go) if rim(*p)<=3),next_high,dead
def lowerK(limit=22):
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
 c=lowerK(int(sys.argv[1])if len(sys.argv)>1 else 22)
 print('cut',c,c[0]/2**96,c[0]/tpl[roots[0]].F)
