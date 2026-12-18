"""Enumerate simultaneous destinations, with two possible roles for type 16."""
from ten import *
contacts={n:set() for n in seeds}
sources={}
targets={}
ident={}
return_probe={}
duo={}
seen=Counter()
added=Counter()
def extra(p,z):
    return z[:2]==(7,19) and z[2] in (11,13) and p[0]==21 and z[2]-p[1] in (4,6)
def check7(p,z,roles):
    if extra(p,z):
        assert tuple(roles) in ((4,4),(8,8))
        added[p[1],z[2],roles[0]]+=1
# For every occurrence, remember its origin until after eliminating dominated rows.
parents={}
history=[]
def upgrade(profiles):
    n=7
    rows=profiles[n]
    def vals(row):return {p[:2]:p[2:]for p in row}
    def cls(row):return conflict7(vals(row))
    old=rows[10]
    assert vals(old)[21,15]==vals(old)[21,17]==off
    assert vals(old)[21,11]==(7,19,15)
    
    cnt=Counter()
    for raw,key,path in history:
        if any(idx!=10 and cls(raw)==cls(row) and set(raw)<=set(row) for idx,row in enumerate(rows)):
            continue
        assert key in parents and set(raw)<=set(old) and cls(raw)==cls(old),(key,raw)
        k,m,edge,d=key
        assert levels[k]==levels[m]==7 and edge=='T'
        for a,b,delta,side in sorted(parents[key]):
            assert levels[a]==levels[b]==8
            assert ch[a][side][0]==k and ch[b][side][0]==m
            assert delta==(-d if side==0 else d)
            for y in (15,17):
                if (21,y) not in vals(raw):continue
                assert vals(raw)[21,y]==off
                i,j=coord(path,(21,y))
                assert j==tpl[k].C+1 and (i,j) == (18-y,tpl[k].C+1)
                u,v=coord((ch[a][side][1:],),(i,j))
                assert u==tpl[a].W+1
                at=(tpl[b].W-1,v+delta)
                assert side==0 and delta==4 and at[1]==y-14
                # The target is across the centre of the *other* level-8 block.
                owners=[]
                for h,p in getboxes(b):
                    if h==10 and coord(p,(21,30-y))==at:
                        owners.append(p)
                assert len(owners)==1 and owners[0][-1][1]==1
                assert 0<21<seeds[10][0].W and -seeds[10][0].B<30-y<seeds[10][0].C
                cnt[a,b,y]+=1
    assert cnt
    print('Turn across level 8',sorted(cnt.items()))
    fixed=vals(old)
    for y in (15,17):fixed[21,y]=(10,21,30-y)
    assert conflict7(fixed)==cls(old)
    rows[10]=tuple(sorted(p+z for p,z in fixed.items()))
collisions=Counter()
seven_probe={}
seven_count=Counter()
off=(0,0,0)
specials=Counter()
def conflict7(r):
    z=r.get((21,-3),off)
    if z[0] in (7,10):
        w,b,c=seeds[z[0]][0][:3]
        if z[1]==w-1 and -b+8<z[2]<c-8:return True
    return r.get((21,1)) in ((10,21,1),(10,21,-1))
def shifted(n,d):
    return int(n==16 and d.get((23,-13))==(15,19,-11))

def face(n,d):
    if shifted(n,d):return 1
    return 2 if n==16 and d.get((23,-13))==(16,21,-15) else 0

def store(n,d,key=None,path=None):
    if n==7:history.append((tuple(sorted(p+z for p,z in d.items())),key,path))
    for (i,j),(z,x,y) in d.items():
        if z==16 and y==-15 and x<21:
            assert (n,i,j)==(15,x-2,-13)
    if n==7 and any(z[0]==10 and z[2]>=p[1]-2 for p,z in d.items()):
        assert d.get((21,1)) in ((10,21,1),(10,21,-1)),d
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
                        if n==7 and i==19 and j in (-9,-11):
                            seven_probe[k,edge,u]=coord(path,(21,j))
                        if n==7 and i==19 and j in (11,13,15,17):
                            duo[k,edge,u]=[coord(path,(21,a)) for a in (-9,-11)]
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
                if n==7 and x==21 and owner[u,j][:2]==(7,19) and owner[u,j][2] in (11,13,15,17):
                    a=tuple(owner.get(coord(boxes[who[u,j]][1],(21,b)),(0,))[0]for b in (-9,-11))
                    check7((x,y),owner[u,j],a)
                    if y in (15,17) and owner[u,j][2]==15:
                        assert a==(7,7)
                        seen[y,'local']+=1
                if n in (4,8) and owner[u,j][:2]==(7,19) and owner[u,j][2] in (-9,-11):
                    assert x==21 and -12<y<14
                    q=coord(boxes[who[u,j]][1],(21,owner[u,j][2]))
                    assert q==coord(path,(19,y)),(n,y,q)
                    seven_count['local',n,owner[u,j][2]]+=1
                if n==15 and x<=19 and y==-13:
                    assert owner[u,j]==(16,x+2,-15)
                    lateral.add(who[u,j])
                if n in (15,16) and x==w+1 and owner[u,j][0]==16:
                    far.add(who[u,j])
                    if n==15 and owner[u,j]==(16,21,-15) and (x,y)==(21,-9):
                        assert coord(boxes[who[u,j]][1],(23,-13))==coord(path,(19,-11))
                if n==15 and (x,y) in ((21,-11),(21,-13)) and owner[u,j]==(16,21,-15):
                    assert owner[coord(boxes[who[u,j]][1],(23,-13))][0]==16
                    collisions["local",y]+=1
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
            sources[k,edges.pop()].append((n,dst,ext,coord(path,(19,-11)),path))
@lru_cache(None)
def pair(k,m,edge,d):
    covered.add((k,m,edge,d))
    # A transverse coordinate y on k maps to y+d on the opposite side.
    assert levels[k]==levels[m]
    if levels[k]==7:
        assert edge in 'BT'
        for n,local,ext,ret,path in sources[k,edge]:
            match=local.copy()
            for p,y in ext.items():match[p]=targets.get((m,edge,y+d),off)
            if n==7:
                for p,y in ext.items():
                    if match[p][:2]==(7,19) and match[p][2] in (11,13,15,17):
                        a=[]
                        for i,j in duo[m,edge,y+d]:
                            assert j==(-tpl[m].B-1 if edge=='B'else tpl[m].C+1)
                            a.append(targets.get((k,edge,i-d),(0,))[0])
                        check7(p,match[p],a)
                        if p[1] in (15,17) and match[p][2]==15:
                            assert tuple(a)==(7,7)
                            seen[p[1],'pair']+=1
            if n in (4,8):
                for p,y in ext.items():
                    if match[p][:2]==(7,19) and match[p][2] in (-9,-11):
                        assert p[0]==21 and -12<p[1]<14
                        i,j=seven_probe[m,edge,y+d]
                        assert (i,j)==(y+d,(-tpl[m].B-1 if edge=='B'else tpl[m].C+1)),(n,p,k,m,d)
                        seven_count['paired',n,match[p][2]]+=1
            if n in (15,16):
                far={ident[m,edge,y+d] for p,y in ext.items() if match[p][0]==16}
                assert len(far)<=1,(k,m,edge,d,n,ext,match)
                if n==15 and (21,-9) in ext and match[21,-9]==(16,21,-15):
                    i,j=return_probe[m,edge,ext[21,-9]+d]
                    assert j==(-tpl[m].B-1 if edge=='B'else tpl[m].C+1)
                    assert ret==(i-d,1-tpl[k].B if edge=='B'else tpl[k].C-1)
            if n==15:
                for p,y in ext.items():
                    if p in ((21,-11),(21,-13)) and match[p]==(16,21,-15):
                        i,j=return_probe[m,edge,y+d]
                        assert j==(-tpl[m].B-1 if edge=='B'else tpl[m].C+1)
                        assert targets[k,edge,i-d][0]==16,(p,k,m,d,targets[k,edge,i-d])
                        collisions["paired",p[1]]+=1
            if face(n,match):
                for p,y in ext.items():
                    if match[p][0]==16:
                        i,j=return_probe[m,edge,y+d]
                        assert j==(-tpl[m].B-1 if edge=='B'else tpl[m].C+1)
                        assert targets[k,edge,i-d][0]==16
                specials['paired',face(n,match)]+=1
            store(n,match,(k,m,edge,d),path)
        return
    (l,u,_),(r,v,_)=ch[k];(L,U,_),(R,V,_)=ch[m]
    if edge=='B':pair(l,L,'R',d+u-U)
    elif edge=='T':pair(r,R,'R',d+v-V)
    else:
        assert edge=='R'
        if levels[k]==8:
            parents.setdefault((l,L,'T',-d),set()).add((k,m,d,0))
            parents.setdefault((r,R,'T',d),set()).add((k,m,d,1))
        pair(l,L,'T',-d);pair(r,R,'T',d)

covered=set()
def extend():
    roots=list(map(int,Path('pivot96.txt').read_text().splitlines()[1].split()))
    W,B,_=map(int,Path('pivot96.txt').read_text().splitlines()[0].split())
    before=covered.copy()
    # Height 97. Both shifts equal B, so the transverse displacement is zero.
    for mask in range(8):
        a,b,c=mask&1,mask>>1&1,mask>>2
        k,m=roots[b+2+4*a],roots[c+4*a]
        assert tpl[k].B+2==tpl[m].B==B
        sh=join(tpl[k],tpl[m],-2,-2)
        assert sh[:4]==(2*B-2*a,W-2*b,W-2*c,B-2+tpl[k].D)
        assert sh.F==tpl[k].F+tpl[m].F
        for l,r in [(k,m),(m,k)]:
            assert tpl[l].B==tpl[ch[l][0][0]].W
            assert tpl[l].C==tpl[ch[l][1][0]].W
            pair(ch[l][1][0],ch[r][1][0],'B',0)
    h97=len(covered)-len(before)
    # Every higher odd fork reaches a pair of height-96 far edges with d=0.
    for k in roots:
        for m in roots:pair(k,m,'R',0)
    delta=covered-before
    assert len(before)==11540 and len(delta)==298 and min(levels[x] for x,_,_,_ in delta)==81
    print('All heights:',len(before),'plus',h97,'and',len(delta)-h97,'min extra height',min(levels[x]for x,_,_,_ in delta))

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
    extend()
    profiles={}
    for n,c in contacts.items():
        def tag(t):
            row={e[:2]:e[2:] for e in t}
            if n==7:return conflict7(row)
            return face(n,row)
        profiles[n]=sorted(t for t in c if not any(tag(t)==tag(s) and set(t)<set(s)for s in c))
        assert all(any(tag(t)==tag(s) and set(t)<=set(s)for s in profiles[n])for t in c)
    print('Side pairs',pair.cache_info().misses,'shift checks',sorted(specials.items()))
    print('Profiles by type',list(map(len,profiles.values())),'total',sum(map(len,profiles.values())))
    print("7 checks",sorted(seven_count.items()))
    print("15 extra",sorted(collisions.items()))
    print("further checks",sorted(seen.items()))
    upgrade(profiles)
    print("New contacts",sorted(added.items()),sum(added.values()))
    return profiles
if __name__=='__main__':build()
