"""Count side requests on the old peak. Each old cell and each request has degree <=2."""
from batch import *

def example(k,lab,edges):
    number,f,h=Path('example.txt').read_text().split()
    assert k==int(number)==46
    v=tpl[k];w,b,c=v[:3]
    pos=[(i,j)for i in range(1,w)for j in range(2-b-i%2,c,2)]
    row=format(int(h,16),'b').zfill(len(pos))
    assert len(row)==len(pos)
    board={p for p,t in zip(pos,row)if t=='1'}
    new=labels(v._replace(D=v.D+1,F=int(f)),board)
    assert {p:x-1 for p,x in new.items()if x>=11}=={p:x for p,x in lab.items()if x>=10}
    add={q for p,t in lab.items()if t==0 for q in neighbours(p)if q not in lab
         and 0<q[0]<w and -b<q[1]<c and(q[0]>2 or q[1]>2)
         and not any(lab.get(z,0)>0 for z in neighbours(q))}
    def score(target,times,level):
        s=Counter()
        for p,sides in edges.items():
            if p in target:s[sum(any(times.get(q)==level for q in a) for a in sides)]+=1
            else:s[0]+=1
        return [s[i] for i in (1,2,0)]
    a=score(add,lab,0)
    d=score({p for p,t in new.items()if t==0},new,1)
    print('Example 46: one side, two sides, not used as a target',a,d)
    assert len(edges)==577 and a==[8,552,17] and d==[342,103,132]

def counts(k):
    data,off,t=raw(k)
    lab=labels(tpl[k],sites(k));sites.cache_clear()
    edges={}
    for (n,path),(z,d)in zip(getboxes(k),data):
        assert n==z
        w,b,c=seeds[n][0][:3]
        for i,j in rimlist(n):
            p=coord(path,(i,j))
            if d[w*(b+c)//4+((j+b)//2)*(w//2+1)+i//2]==8:
                corners=tuple(coord(path,q)for q in neighbours((i,j))if 0<q[0]<w and -b<q[1]<c)
                edges.setdefault(p,[]).append(corners)
    if k==46:example(k,lab,edges)
    assert all(len(row)==2 for row in edges.values())
    graph={}
    exempt=0
    for row in edges.values():
        sides=[tuple(q for q in a if lab.get(q)==0)for a in row]
        if not all(sides):
            exempt+=1
            continue
        for side in sides:
            assert 1<=len(side)<=2
            for p in side:graph.setdefault(p,[]).append(side)
    assert max(map(len,graph.values()))<=2
    exceptions=Counter()
    while graph:
        stack=[next(iter(graph))]
        size=singles=degree=0
        while stack:
            p=stack.pop()
            if p not in graph:continue
            size+=1
            for side in graph.pop(p):
                stack.extend(side)
                degree+=1
                singles+=len(side)==1
        # Singleton requests are seen once. All other requests are seen twice.
        assert (degree+singles)%2==0
        requests=(degree+singles)//2
        assert requests<=size+1
        if requests>size:
            assert size in (8,18)
            exceptions[size]+=1
    print('Block E E0 excess8 excess18',k,len(edges),exempt,exceptions[8],exceptions[18])
    return len(edges),exempt

def totals():
    a={}
    for k,h in enumerate(levels):
        if h==7:a[k]=counts(k)
        if h>7:a[k]=tuple(map(sum,zip(*(a[j]for j,x,s in ch[k]))))
    for k in roots:
        E,E0=a[k];f=tpl[k].F
        print('Root F E E0',k,f,E,E0,E/f,E0/f)
        assert E*10**8>7689947*f
        assert E0*10**8<319086*f
        assert (E-E0)*10**8>7370861*f
    # With all inequalities in 10^-8 units, N < h F + 9 M / 16.
    h=Fraction(102464139,10**8)-Fraction(7370861,2*10**8)
    required=(1-h)*16/9
    assert required>Fraction(217118,10**7)
    print('Constant / necessary fraction',h,required,float(h),float(required))
if __name__=='__main__':
    validate()
    totals()
    print('Old peak comparison verified.')
