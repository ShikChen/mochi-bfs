"""Run the integer certificates using Python 3.10+ and g++ with C++17."""
from patches import *
import random

def scan(exe,h,w,target,data,mirror=False):
    cut=(h-1)//2
    if mirror:cut=h-1-cut
    payload=[h,w,target,cut]+list(data)
    out=subprocess.check_output([exe],input=' '.join(map(str,payload))+'\n',text=True)
    ans,peak,work,memo=map(int,out.split())
    return ans,peak,work,memo

def small(exe):
    rng=random.Random(281648)
    count=0
    for trial in range(180):
        h=3+trial%2
        w=2+(trial//2)%2
        domains=[rng.choice([(0,1),(0,2),(0,3),(0,4),(0,5),(0,6),
                             (0,1,2),(0,1,2,3),(0,)]) for _ in range(w*h)]
        pts=[(i,j)for j in range(w)for i in range(h)]
        faces=[(i,j)for j in range(w+1)for i in range(h+1)]
        adj=[[k for k,(a,b)in enumerate(pts)if 0<=i-a<=1 and 0<=j-b<=1]for i,j in faces]
        flags=[rng.choice([0,1,2,3,3])if i in (0,h)or j in (0,w)else rng.choice([0,3,3])
               for i,j in faces]
        opt=0
        for vals in product(*domains):
            count+=1
            need={k for k,x in enumerate(vals) if 0<x<6}
            v=0
            for ids,mode in zip(adj,flags):
                labels={vals[x] for x in ids}-{0}
                if mode==3 and labels=={1}:v+=1
                if mode in (1,2):
                    need.difference_update(k for k in ids if vals[k]<=mode)
                if len(labels)==2 and max(labels)==min(labels)+1:
                    need.difference_update(k for k in ids if vals[k]==min(labels))
            if not need:opt=max(opt,v)
        data=[sum(1<<x for x in d)for d in domains]+flags
        for t in (opt-1,opt):
            assert scan(exe,h,w,t,data,t==opt)[0]==opt
    print('Tiny cases and assignments',trial+1,count)

def reorder(n,d,flip):
    w,b,c=seeds[n][0][:3]
    H,W=w//2,(b+c)//2
    assert len(d)==H*W+(H+1)*(W+1)
    assert all(0<x<128 for x in d[:H*W])
    for j in range(W+1):
        for i in range(H+1):
            v=d[H*W+j*(H+1)+i]
            if i in (0,H) or j in (0,W):assert 0<=v<=2
            else:assert v in (0,3)
    def loc(i,j,a):
        if flip:i=H-1+a-i
        if n in (4,6,10,11,13,14,15,16):j=W-1+a-j
        return a*H*W+j*(H+a)+i
    return H,W,[d[loc(i,j,a)] for a in (0,1)for j in range(W+a) for i in range(H+a)]

def audit(exe,E,use,flip):
    maxp=maxm=total=0
    print('Reversed' if flip else 'Forward')
    for k,(n,d) in enumerate(use):
        H,W,data=reorder(n,d,flip)
        target=E[n,d]
        ans,peak,work,memo=scan(exe,H,W,target,data,flip)
        print(k,n,target,ans,peak,work,memo,flush=True)
        assert target==ans
        maxp=max(maxp,peak)
        maxm=max(maxm,memo)
        total+=work
    print('Checked',len(use),'peak',maxp,'memo',maxm,'sum',total)

if __name__=='__main__':
    validate()
    E,use=prepare()
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp).resolve()/'scan'
        subprocess.run(['g++','-std=c++17','-O3','scan.cpp','-o',exe],check=True)
        small(exe)
        for flip in (False,True):audit(exe,E,use,flip)
    from exact import extend, numbers
    extend(numbers())
    print('All checks passed.')
