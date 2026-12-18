"""Enumerate simultaneous destinations, with two possible roles for type 16."""
from ten import *
contacts={n:set() for n in seeds}
sources={}
targets={}
ident={}
return_probe={}
off=(0,0,0)
specials=Counter()
def shifted(n,d):
    return int(n==16 and d.get((23,-13))==(15,19,-11))

def face(n,d):
    if shifted(n,d):return 1
    return 2 if n==16 and d.get((23,-13))==(16,21,-15) else 0

def store(n,d):
    for (i,j),(z,x,y) in d.items():
        if z==16 and y==-15 and x<21:
            assert (n,i,j)==(15,x-2,-13)
    contacts[n].add(tuple(sorted(p+z for p,z in d.items())))

def level7(k):
    v=tpl[k];boxes=getboxes(k)
    high={p for p,t in labels(v,sites(k)).items() if t>=10 and p not in {(0,0),(1,-1),(2,0)}}
    owner={};who={}
    for idx,(n,path) in enumerate(boxes):
        w,b,c=seeds[n][0][:3]
        for i in range(1,w,2):
            for j in range(1-b,c,2):
                u,a=coord(path,(i,j))
                assert (u,a)not in owner
                owner[u,a]=(n,i,j);who[u,a]=idx
                for edge,at in [('B',1-v.B),('T',v.C-1)]:
                    if a==at:
                        targets[k,edge,u]=owner[u,a]
                        ident[k,edge,u]=idx
                        if n==16:
                            return_probe[k,edge,u]=coord(path,(23,-13))
    for e in 'BT':sources[k,e]=[]
    for n,path in boxes:
        w,b,c=seeds[n][0][:3]
        dst={};ext={};edges=set();lateral=set();back=[];far=set()
        for x,y in exterior(n):
            u,j=coord(path,(x,y))
            if any(q in high for q in neighbours((u,j))):continue
            if (u,j) in owner:
                dst[x,y]=owner[u,j]
                if n==15 and x<=19 and y==-13:
                    assert owner[u,j]==(16,x+2,-15)
                    lateral.add(who[u,j])
                if n in (15,16) and x==w+1 and owner[u,j][0]==16:
                    far.add(who[u,j])
                    if n==15 and owner[u,j]==(16,21,-15) and (x,y)==(21,-9):
                        assert coord(boxes[who[u,j]][1],(23,-13))==coord(path,(19,-11))
                if n==16 and owner[u,j][0]==16:
                    back.append(coord(boxes[who[u,j]][1],(23,-13)))
                continue
            if (u,j)==(1,1):
                assert (n,x,y)==(7,21,17)
                dst[x,y]=off
                continue
            assert j in (-v.B-1,v.C+1) and 1<=u<v.W
            edge='B' if j<0 else 'T'
            assert x==w+1 and coord(path,(w,y))==(u,j+(1 if j<0 else -1))
            if u in (1,v.W-1):
                dst[x,y]=off
                continue
            edges.add(edge)
            ext[x,y]=u
        assert len(lateral)<=1 and len(far)<=1,(k,n,dst,far)
        if n==15:assert all((x,-13)in dst and dst[x,-13]==(16,x+2,-15) for x in range(1,20,2))
        if face(n,dst):
            assert not ext
            for p in back:assert owner[p][0]==16
            specials['local']+=1
        store(n,dst)
        if ext:
            assert not back and not far and len(edges)==1
            sources[k,edges.pop()].append((n,dst,ext,coord(path,(19,-11))))
@lru_cache(None)
def pair(k,m,edge,d):
    # A transverse coordinate y on k maps to y+d on the opposite side.
    assert levels[k]==levels[m]
    if levels[k]==7:
        assert edge in 'BT'
        for n,local,ext,ret in sources[k,edge]:
            match=local.copy()
            for p,y in ext.items():match[p]=targets.get((m,edge,y+d),off)
            if n in (15,16):
                far={ident[m,edge,y+d] for p,y in ext.items() if match[p][0]==16}
                assert len(far)<=1,(k,m,edge,d,n,ext,match)
                if n==15 and (21,-9) in ext and match[21,-9]==(16,21,-15):
                    i,j=return_probe[m,edge,ext[21,-9]+d]
                    assert j==(-tpl[m].B-1 if edge=='B'else tpl[m].C+1)
                    assert ret==(i-d,1-tpl[k].B if edge=='B'else tpl[k].C-1)
            if face(n,match):
                for p,y in ext.items():
                    if match[p][0]==16:
                        i,j=return_probe[m,edge,y+d]
                        assert j==(-tpl[m].B-1 if edge=='B'else tpl[m].C+1)
                        assert targets[k,edge,i-d][0]==16
                specials['paired',face(n,match)]+=1
            store(n,match)
        return
    (l,u,_),(r,v,_)=ch[k];(L,U,_),(R,V,_)=ch[m]
    if edge=='B':pair(l,L,'R',d+u-U)
    elif edge=='T':pair(r,R,'R',d+v-V)
    else:
        assert edge=='R'
        pair(l,L,'T',-d);pair(r,R,'T',d)

def build():
    for k,h in enumerate(levels):
        if h==7:
            level7(k);sites.cache_clear()
        if h<9 or h%2==0:continue
        for j in (0,1):
            a,u,_=ch[k][j];b,v,_=ch[k][1-j]
            l=ch[a][0][0]
            assert tpl[a].B==tpl[l].W and u in (tpl[l].W,tpl[l].W+2)
            assert u>=12 and int(trees[k][2+j])>=-4
            aa=ch[a][1][0];bb=ch[b][1][0]
            assert tpl[a].C==tpl[aa].W and tpl[b].C==tpl[bb].W
            pair(aa,bb,'B',u-v)
    profiles={}
    for n,c in contacts.items():
        def tag(t):return face(n,{e[:2]:e[2:]for e in t})
        profiles[n]=sorted(t for t in c if not any(tag(t)==tag(s) and set(t)<set(s)for s in c))
        assert all(any(tag(t)==tag(s) and set(t)<=set(s)for s in profiles[n])for t in c)
    print('Side pairs',pair.cache_info().misses,'shift checks',sorted(specials.items()))
    print('Profiles by type',list(map(len,profiles.values())),'total',sum(map(len,profiles.values())))
    return profiles
if __name__=='__main__':build()
