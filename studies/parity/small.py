"""Independent enumeration of corner labels and subsets of outside help."""
from solver import *
def brute(exe):
    rng=random.Random(715912)
    tested=configs=nonzero=changed=0
    for trial in range(180):
        h=3+trial%2
        w=4+trial//2%2
        pts=[(i,j)for j in range(w)for i in range(h)]
        faces=[(i,j)for j in range(w+1)for i in range(h+1)]
        adj=[[k for k,(a,b)in enumerate(pts)if 0<=i-a<=1 and 0<=j-b<=1]for i,j in faces]
        # Including the all-zero assignment makes the optimum nonnegative.
        domains=[(0,)for _ in pts]
        for q in rng.sample(range(h*w),7):
            domains[q]=rng.choice([(0,1),(0,1),(0,1,2),(0,2),(0,6),(0,3,4),(0,5)])
        domains[h]=(0,1)
        payments=[]
        for i,j in faces:
            mid=i in (0,h) and 0<j<w
            edge=(i in (0,h))!=(j in (0,w))
            x=rng.choice([17,21,22]) if mid else rng.choice([0,1,2,4,8,12,17]) if edge or i in (0,h) else rng.choice([0,3,3])
            payments.append(fee([1,3,6,8,12][trial%5],i,j,h,w,x)[1])
        opt=plain=0
        for vals in product(*domains):
            tested+=1
            need=sum(1<<i for i,x in enumerate(vals)if 0<x<6)
            pay=0;credits=[];early=set()
            for u,(ids,row) in enumerate(zip(adj,payments)):
                used={vals[k]for k in ids}-{0}
                top=max(used,default=0)
                ext,*score=row
                pay+=score[min(top,2)]
                if top>=2:early.add(u)
                if len(used)==2 and min(used)+1==top:
                    for k in ids:
                        if vals[k]==top-1:need&=~(1<<k)
                if ext:
                    mask=sum(1<<k for k in ids if 0<vals[k]<=ext)
                    if top==1 and score[3]!=score[1]:credits.append((mask,score[1]-score[3],u))
                    else:need&=~mask
            possible=0
            for mask,_,_ in credits:possible|=mask
            if need&~possible:continue
            for picks in range(1<<len(credits)):
                m,v,taken=need,pay,set()
                for b,(mask,cost,u) in enumerate(credits):
                    if picks>>b&1:
                        taken.add(u)
                        m&=~mask
                        v-=cost
                if m:continue
                configs+=1
                # Sum over maximal runs directly, without relying on the solver's transition.
                tax=0
                for edge in (0,h):
                    for group,sign in [(taken,1),(early,-1)]:
                        j=0
                        while j<=w:
                            u=j*(h+1)+edge
                            code=payments[u][-1]
                            j+=1
                            if not code or u not in group:continue
                            length=1
                            while j<=w and j*(h+1)+edge in group and payments[j*(h+1)+edge][-1]==code:
                                length+=1
                                j+=1
                            tax+=sign*(code%16 if length%2 else code//16%16)
                if tax:nonzero+=1
                plain=max(plain,v)
                opt=max(opt,v-tax)
        changed+=plain>opt
        data=[sum(1<<x for x in d)for d in domains]+[z for f in payments for z in f]
        for t in (opt-1,opt):
            cut=(h-1)//2 if t<opt else h//2
            assert solve(exe,[h,w,t,cut]+data)[0]==opt,(trial,t,opt)
    print('Tests / assignments / feasible choices / charged / changed optimum',trial+1,tested,configs,nonzero,changed)
    assert changed>0 and nonzero>0

if __name__=='__main__':
    with tempfile.TemporaryDirectory()as tmp:
        exe=Path(tmp).resolve()/'iso'
        subprocess.run(['g++','-std=c++17','-O3','frontier.cpp','-o',exe],check=True)
        brute(exe)
    print('Exhaustive comparison passed.')
