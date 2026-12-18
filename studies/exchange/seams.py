"""Match transmitting ends of the 96-level construction by descending paired sides."""
from rates import *
sources={} # (node, side) -> (transverse position, source triple, orientation)
targets={} # (node, side, transverse position) -> recipient triple
special_pairs=set()
checked=set()

def level7(k):
    v=tpl[k]
    boxes=getboxes(k)
    high={p for p,t in labels(v,sites(k)).items()
          if t>=10 and p not in {(0,0),(1,-1),(2,0)}}
    owner={}
    for n,path in boxes:
        w,b,c=seeds[n][0][:3]
        for i in range(1,w,2):
            for j in range(1-b,c,2):
                u,a=coord(path,(i,j))
                assert (u,a) not in owner
                owner[u,a]=(n,i,j)
                if a==1-v.B:targets[k,'B',u]=owner[u,a]
                if a==v.C-1:targets[k,'T',u]=owner[u,a]
    for edge in 'BT':sources[k,edge]=[]
    for n,path in boxes:
        w,b,c=seeds[n][0][:3]
        for x,y in exterior(n):
            u,j=coord(path,(x,y))
            if any(q in high for q in neighbours((u,j))):continue
            a=n,x,y
            if (u,j) in owner:
                dest=owner[u,j]
                if shift(a,dest):
                    assert owner[coord(path,(21,-3))]==(15,19,-7)
                    special_pairs.add(('local',k))
                else:assert allowed(a,dest),(k,a,dest)
                continue
            assert a in P
            if (u,j)==(1,1):
                assert P[a]==(0,0)
                continue
            assert j in (-v.B-1,v.C+1) and 1<=u<v.W
            edge='B' if j<0 else 'T'
            assert x==w+1 and n in special and -b-1<=y<=c+1
            assert coord(path,(w,y))==(u,j+(1 if j<0 else -1))
            if P[a]==(0,0):continue
            assert 3<=u<=v.W-3
            s=coord(path,(x,y+2))[0]-u
            assert abs(s)==2
            sources[k,edge].append((u,a,s))

@lru_cache(None)
def pair(k,m,edge,d):
    # A transverse coordinate y on k maps to y+d inside m.
    assert levels[k]==levels[m]
    if levels[k]==7:
        assert edge in 'BT'
        for y,a,step in sources[k,edge]:
            dst=targets[m,edge,y+d]
            checked.add((a,dst))
            if shift(a,dst):
                assert targets[m,edge,y+step+d]==(15,19,-7)
                special_pairs.add(('paired',k,m,edge,d))
            else:assert allowed(a,dst),(k,m,a,dst)
        return
    (l,u,_),(r,v,_)=ch[k]
    (L,U,_),(R,V,_)=ch[m]
    if edge=='B':pair(l,L,'R',d+u-U)
    elif edge=='T':pair(r,R,'R',d+v-V)
    else:
        assert edge=='R'
        pair(l,L,'T',-d)
        pair(r,R,'T',d)

def certify(arcs):
    outer={n:set()for n in special}
    for a,i,j,z,u,v in arcs:
        assert (a,i,j) in P
        if not z:
            w,b,c=seeds[a][0][:3]
            assert i==w+1 and -b-1<=j<=c+1
            outer[a].add((i,j))
    for k,h in enumerate(levels):
        if h==7:
            level7(k);sites.cache_clear()
        if h<9 or h%2==0:continue
        for j in (0,1):
            a,u,_=ch[k][j]
            b,v,_=ch[k][1-j]
            # Negative side of the left grandchild: blocked by this node's spine.
            l=ch[a][0][0]
            assert tpl[a].B==tpl[l].W and u in (tpl[l].W,tpl[l].W+2)
            assert u>=12 and int(trees[k][2+j])>=-4
            # Negative side of the right grandchild: reaches the opposite child.
            aa=ch[a][1][0];bb=ch[b][1][0]
            assert tpl[a].C==tpl[aa].W and tpl[b].C==tpl[bb].W
            pair(aa,bb,'B',u-v)
    print('Paired side states',pair.cache_info().misses,'distinct priced correspondences',len(checked))
    print('Special shifts',len(special_pairs),'far ends per type',[(n,len(x)) for n,x in outer.items()])
    return outer
