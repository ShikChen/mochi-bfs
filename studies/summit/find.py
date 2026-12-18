from search import *
from collections import Counter
from decimal import Decimal,getcontext
def journey(name,k,rad,tag):
 f={}
 raw={}
 for row in Path(name).read_text().splitlines():
    (w,b,c,d,n,h),_=leaf(row)
    if n>f.get((w,b,c,d,h),0):
       f[w,b,c,d,h]=n;raw[w,b,c,d,h]=row
 history=[];getcontext().prec=60
 print('start',len(f),flush=True)
 for j in range(k):
    g,choice=step(f)
    r,roots=pack(g)
    cost={v:(v[0]+1)*((v[1]+v[2]+2)//2)*202789225348166662844-n*10**21 for v,n in g.items()}
    limit=min(cost.values())+rad*202789225348166662844
    f={v:n for v,n in g.items() if cost[v]<=limit}
    history.append({v:choice[v]for v in (set(f)|set(roots or []))})
    q=Decimal(r.numerator)*100/r.denominator
    print(j+1,len(f),q,roots[0]if roots else '',flush=True)
    if not roots or j+1 not in [k,21]:continue
    ids={};out=[];used=[];times=Counter()
    def emit(y,v):
        if (y,v) not in ids:
            if y==0:
                row=raw[v];used.append(row)
            else:
                l,z,dl,dr=history[y-1][v]
                times[l[1]+2-z[1],dl,dr]+=1
                row=f"{emit(y-1,l)} {emit(y-1,z)} {dl} {dr} +"
            ids[y,v]=len(out)
            out.append(row)
        return ids[y,v]
    selected=[emit(j+1,v) for v in roots]
    w,b=roots[0][:2]
    filename=tag+str(j+1)+'.txt'
    Path(filename).write_text(f"{w} {b} {len(out)}\n"+' '.join(map(str,selected))+'\n'+'\n'.join(out)+'\n')
    print('cert',len(out),len(used),times,flush=True)
    assert witness(filename,j+1,4)[0]==r
if __name__=='__main__':
    for i in [0,1]:
        journey('only%d.txt'%i,96,10,'again%d-'%i)
        for k in [21,96]:
            assert Path('again%d-%d.txt'%(i,k)).read_bytes()==Path('one%d-%d.txt'%(i,k)).read_bytes()
    print('All four DAGs reproduced byte for byte.')
