from verify import *
for n in (8,12):
    t=timing[n];r=rings(n)
    want={p for p in r[0]if p[0]==21 and all(dist(p,u)>9 for u in t if t[u]==9)}
    records=Counter()
    def visit(p,h,lost,path):
        if len(lost)>2:return
        if not h:
            if p in want:
                records[p,tuple(sorted(lost)),path[1],path[3],path[5],path[7]]+=1
            return
        for u in neighbours(p):
            if u[0]!=p[0]+1 or u not in r[h-1]:continue
            gain={q for q in neighbours(u) if t.get(q)==0} if h in (10,8,6,4) else set()
            visit(u,h-1,lost|gain,path+[u])
    for u in r[10]:
        if u[0]==11:visit(u,10,set(),[u])

    z=0 if n==8 else 4
    a=-2 if n==8 else 6
    expected={((21,j),((19,z-1),(19,z+1)),(12,a),(14,a),(16,z),(18,z)) for j in range(z-3,z+4,2)}
    assert set(records)==expected and sum(records.values())==32
    print('Type',n,'paths',sum(records.values()))
    for k in sorted(records):print(k,records[k])

total=0
for k,h in enumerate(levels):
    if h!=7:continue
    lab=labels(tpl[k],sites(k))
    goal={coord(p,q) for n,p in getboxes(k) for q in timing[n] if timing[n][q]==0}
    assert goal=={q for q in lab if lab[q]==0}
    total+=len(goal)
print("Original height-seven goals agree",total)
