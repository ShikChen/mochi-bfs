from edges import *
@lru_cache(None)
def aim(T):
    k,z=T
    r=sub(k,z)[1]
    j,y=sub(*r)[0]
    # At the entrance edge i=0 of T, local j of T equals
    # B[j]+2 plus local j of its right-left grandchild j at i=W[j].
    assert tpl[k].B<=tpl[k].W and tpl[r[0]].B==tpl[j].W
    assert tpl[k].C==tpl[r[0]].W==tpl[j].B+2+tpl[j].C
    return (j,y),tpl[j].B+2
@lru_cache(None)
def end(T,b):
    k,z=T;v=tpl[k]
    f=sub(k,z)[b]
    p,x=sub(*f)[1]
    assert (v.C if b else v.B)==tpl[f[0]].W==tpl[p].B+tpl[p].C
    assert v.W==ch[k][b][1]+tpl[f[0]].C
    assert tpl[f[0]].C==tpl[p].W
    if levels[k]==2:
        key=keys.index(patch(k,z)[2*b+1])
        assert keys[key][0]==getboxes(p)[0][0]
        return key,tpl[p].B
    return (p,x),tpl[p].B
@lru_cache(None)
def meet(L,R,d):
    h=levels[L[0]];assert h==levels[R[0]] and h%2==0
    a=Counter()
    for b in (0,1):
        p,u=end(L,b);q,v=end(R,b)
        delta=(2*b-1)*d+u-v
        if h==2:a[p,q,delta]+=1
        else:a.update(meet(p,q,delta))
    return a
@lru_cache(None)
def stage(k,z):
    (l,x),(r,y)=sub(k,z)
    p,u=aim((l,x));q,v=aim((r,y))
    (a,s,_),(b,t,_)=ch[k]
    assert s+u-t-v==tpl[q[0]].C-tpl[p[0]].C
    return meet(p,q,s+u-t-v)
def check_edge(k,z):
    M=Counter()
    for (i,j,a,x,b,y),L in crossings(k,z).items():
        assert x==y=='R'
        shift=L[0][2]-L[0][1]
        assert all(t+shift==r for u,t,r in L)
        M[a,b,shift]+=1
    assert M==stage(k,z),(k,M,stage(k,z))
