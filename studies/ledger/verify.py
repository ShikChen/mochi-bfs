"""Verify the joint bound. Python >= 3.10 and g++ with C++17, no other packages."""
from batch import *
import random
from payment import fee,price
from rim import lowerK

def problem(n,d):
    w,b,c=seeds[n][0][:3]
    H,W=w//2,(b+c)//2
    def pos(i,j,z):
        if n in (4,6,10,11,13,14,15,16): j=W-1+z-j
        return z*H*W+j*(H+z)+i
    assert len(d)==H*W+(H+1)*(W+1)
    offset=0
    g=[H,W,offset,(H-1)//2]+[d[pos(i,j,0)]for j in range(W)for i in range(H)]
    for j in range(W+1):
        for i in range(H+1):
            x=d[pos(i,j,1)]
            if 0<i<H and 0<j<W:assert x in [0,3]
            else:assert x%4<=2
            lam=price(n,i==0 and 0<j<W,x)
            offset,f=fee(x,lam,(i in (0,H))!=(j in (0,W)))
            g[2]+=offset
            g.extend(f)
    return g

def solve(exe,g):
    raw=subprocess.check_output([exe],input=' '.join(map(str,g))+'\n',text=True)
    return tuple(map(int,raw.split()))

def small(exe):
    rng=random.Random(299136)
    count=0
    for trial in range(180):
        h=3+trial%2
        w=2+trial//2%2
        opts=[(0,x)for x in range(1,7)]+[(0,1,2),(0,1,2,3),(0,)]
        domains=[rng.choice(opts)for _ in range(h*w)]
        pts=[(i,j)for j in range(w)for i in range(h)]
        faces=[(i,j)for j in range(w+1)for i in range(h+1)]
        adj=[[k for k,(a,b)in enumerate(pts)if 0<=i-a<=1 and 0<=j-b<=1]for i,j in faces]
        codes=[rng.choice([0,1,2,4,8,12,17,21,22])if i in (0,h)or j in (0,w)
               else rng.choice([0,3,3]) for i,j in faces]
        payments=[fee(c,(4,5,7)[(trial+u)%3],bool(u%2))[1]for u,c in enumerate(codes)]
        opt=0
        for vals in product(*domains):
            count+=1
            need=sum(1<<i for i,x in enumerate(vals)if 0<x<6)
            pay=0;credits=[]
            for ids,terms in zip(adj,payments):
                used={vals[k]for k in ids}-{0}
                top=max(used,default=0)
                ext,*score=terms
                pay+=score[min(top,2)]
                if len(used)==2 and min(used)+1==top:
                    for k in ids:
                        if vals[k]==top-1:need&=~(1<<k)
                if ext:
                    mask=sum(1<<k for k in ids if 0<vals[k]<=ext)
                    if top==1 and score[3]<score[1]:credits.append((mask,score[1]-score[3]))
                    else:need&=~mask
            # Exhaust all useful subsets of paid outside grants.
            todo=[(need,pay)]
            while todo:
                m,v=todo.pop()
                if v<=opt:continue
                if not m:opt=v;continue
                todo.extend((m&~a,v-loss)for a,loss in credits if m&-m&a)
        data=[sum(1<<x for x in d)for d in domains]+[z for f in payments for z in f]
        for t in (opt-1,opt):
            cut=(h-1)//2 if t<opt else h//2
            assert solve(exe,[h,w,t,cut]+data)[0]==opt
    print('Small tests / assignments',trial+1,count,flush=True)

def audit(exe):
    cuts=lowerK(20)
    R=batch()
    tables=sorted(set().union(*(c for c,K,F in R)))
    caps={(int(n),h):int(v) for n,h,v in (line.split() for line in Path('bounds.txt').read_text().splitlines())}
    assert len(caps)==len(tables)==179
    saved={};values={};peak=memo=work=0
    for z,(n,d) in enumerate(tables):
        g=problem(n,d)
        cap=caps[n,sha256(d).hexdigest()]
        g[2]+=cap
        if tuple(g)not in saved:saved[tuple(g)]=solve(exe,g)
        ans,p,t,m=saved[tuple(g)]
        print('Table',z,n,cap,g[2],ans,p,t,m,flush=True)
        assert ans==g[2]
        peak=max(peak,p);memo=max(memo,m);work+=t
        values[n,d]=cap
    print('Tables / distinct / peak / memo / work',len(tables),len(saved),peak,memo,work)
    total=0
    for k,(c,K,F),cut in zip(roots,R,cuts):
        print('Original K and reduction',K,cut)
        K-=cut
        assert 0<K and K*10**8 < 30645778*F
        assert sum(c.values())==2**96
        v=4*K+sum(v*values[t]for t,v in c.items())
        print('Root F K 4Ncap',k,F,K,v,v/(4*F))
        assert v*10**8 < 102474243*4*F
        total+=v
    w,b,_=map(int,Path('pivot96.txt').read_text().splitlines()[0].split())
    print('Asymptotic upper',Fraction(total,32*w*b),total/(32*w*b))
    assert total*10**8 < 20780673*32*w*b
if __name__=='__main__':
    validate()
    with tempfile.TemporaryDirectory()as tmp:
        exe=Path(tmp).resolve()/'joint'
        subprocess.run(['g++','-std=c++17','-O3','joint.cpp','-o',exe],check=True)
        small(exe)
        audit(exe)
    print('Seam and grant bound verified.')
