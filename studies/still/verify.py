"""Check prices by exact integer maximization over every local problem."""
import ten, contexts, json
from ten import *
from contexts import face,off
from boards import grid
D,B=map(int,Path('scale.txt').read_text().split())
assert (D,B)==(120,0)
Q={};T={};S={};J={}
for row in Path('prices.txt').read_text().splitlines():
    t,n,x,y,v=row.split()
    assert t in ('q','t','s','j') and 0<=int(v)<=D
    z=(int(n),int(x),int(y))
    dest={'q':Q,'t':T,'s':S,'j':J}[t]
    assert z not in dest
    dest[z]=int(v)
for (a,x,y),v in T.items():
    assert a==16 and (x==21 or y==-15)
    if x==21:assert v>=Q[a,x,y]
assert set(S)=={(7,19,y) for y in (-9,-11,11,13)} and all(S[z]>=Q[z] for z in S)
for n in [4,8]:assert seeds[n][0].W==20
assert seeds[7][0][:3]==(20,12,18)
assert seeds[10][0][:3]==(22,14,16)
assert set(J)=={(7,19,15)} and J[7,19,15]>=Q[7,19,15]
def rate(h,z):
    if z in J:return Q[z] if h else J[z]
    if z in S:return S[z] if h else Q[z]
    if z==off:return 0
    return Q[z] if h else T.get(z,Q[z])
def scenarios(profiles):
    groups={(n,h):sets for n,h,sets in json.loads(Path('groups.json').read_text())}
    allrows={}
    for n,ls in profiles.items():
        options=[{tuple(t[:2]):tuple(t[2:])for t in row}for row in ls]
        for h in range(1+(n>=15 or n==7)):
            choices=[]
            for s in ([1,0]if n==15 else [1]):
                for row in sorted(options,key=lambda r:face(n,r)==1):
                    f=face(n,row)
                    if n==16 and h and f!=1:continue
                    if n==7 and h and contexts.conflict7(row):continue
                    pay={}
                    for p,z in row.items():
                        if z in J:
                            higher=n==7 and p in ((21,15),(21,17))
                            pay[p]=(z,rate(not higher,z))
                            continue
                        if z in S:
                            higher = n in (4,8) if z[2]<0 else n==7 and contexts.extra(p,z)
                            pay[p]=(z,rate(higher,z))
                            continue
                        if n==16 and f==1 and not h and p==(23,-13):
                            continue  # position not sent
                        if n==16 and f:
                            tag=0
                        elif n==15 and p[0]<=19 and p[1]==-13:
                            tag=s
                        elif n==15 and p in ((21,-11),(21,-13)) and z==(16,21,-15):
                            tag=0
                        elif n==15 and p==(21,-9) and z==(16,21,-15):
                            tag=h
                        else:tag=1
                        pay[p]=(z,rate(tag,z))
                    choices.append(pay)
            batch=groups[n,h]
            assert sorted(i for g in batch for i in g)==list(range(len(choices)))
            for j,g in enumerate(batch):
                allrows[n,h,j]={(p,z,t)for i in g for p,(z,t) in choices[i].items()}
    return allrows

def audit(binary,rows,border,reverse):
    peak=ts=0
    checks={}
    for (n,h,j),row in rows.items():
        p,q={},{}
        for xy,z,t in row:p[xy]=max(p.get(xy,0),D-t)
        for a,x,y in Q:
            if a==n:q[x,y]=rate(h,(n,x,y))+B*int((x,y) in old(n))
        for a,x,y in border:
            if a==n:q.setdefault((x,y),B)
        if n==15 and not h:q[19,-11]=0
        data,pts=grid(n,p,q,D,B,reverse,n==15 and h)
        target=(D+B)*len(old(n))
        assert data[2]==target-1
        data[2]=target
        info,table=run(binary,data)
        assert not table,(n,h,j,target,table)
        checks[n,h,j]=target
        peak=max(peak,info[0]);ts+=info[1]
        print(n,h,j,'target',target,'peak',info[0],flush=True)
    print('Tables',len(checks),'states',ts,'peak',peak)
    return checks

def main():
    _,border=ten.prepare()
    ten.sites.cache_clear()
    profiles=contexts.build()
    rows=scenarios(profiles)
    print('Scenarios',len(rows),'prices',len(Q)+len(T)+len(S)+len(J))
    with tempfile.TemporaryDirectory() as td:
        binary=str(Path(td)/'scan')
        subprocess.run(['g++','-std=c++17','-O3','scan.cpp','-o',binary],check=True)
        ten.small(binary)
        from short import earlier
        earlier(binary)
        assert audit(binary,rows,border,False)==audit(binary,rows,border,True)
    import equal
    equal.check()
    print('Verified: 120 * k <= 0 for every height >= 96')
if __name__=='__main__':main()
