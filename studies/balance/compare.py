"""Compare the actual targets in the two versions of board 46."""
from replay import *
k=46;v=tpl[k];w,b,c=v[:3];_,n,code=Path('boards.txt').read_text().splitlines()[0].split()
lab=labels(v,sites(k));new=labels(v._replace(D=v.D+1,F=int(n)),unpack(k,n,code))
allowed={q for p,l in lab.items()if l==0 for q in neighbours(p)
         if (q[0]>2 or q[1]>2)and 0<q[0]<w and -b<q[1]<c and q not in lab and not any(lab.get(h,0)>0 for h in neighbours(q))}
inside=set()
for q,path in getboxes(k):
 u,r,s=seeds[q][0][:3]
 inside.update(coord(path,(i,j))for i in range(2,u,2)for j in range(2-r,s,2))
T={p for p,t in new.items()if t==0}
need=[set(T)]
for i in range(1,12):need.append({u for p in need[-1] for u in neighbours(p)if new.get(u)==i})
for A,B in [(allowed-inside,T-inside),(allowed&inside,T&inside)]:
 print('old, new, common, newonly, earlier, missing',len(A),len(B),len(A&B),len(B-A),len((A-B)&new.keys()),len(A-new.keys()))
 print(Counter(new.get(p) for p in A-B),Counter(new.get(p) for p in (A-B)&set.union(*need)))
 print('maximum t around empty positions',Counter(max(new.get(z,-1)for z in neighbours(p))for p in A-new.keys()))
 print('other live',Counter((any(z in need[1] for z in neighbours(p)),any(new.get(z,-1)>1 for z in neighbours(p)))for p in A-new.keys()))
def pt(i,j):return ((i+j)//2,(i-j)//2)
for p in [(20,108)]:
 x,y=p;a=x+y,x-y;t=new[a];assert a in allowed&inside&need[t]
 nxt={a}
 for j in range(t-1,-1,-1):nxt={z for p in nxt for z in neighbours(p)if z in need[j]}
 print('reachable',p,359-t,len(nxt),len(nxt&inside),len(nxt-allowed),sorted(pt(*q) for q in nxt))

assert len(allowed)==3365 and len(T)==6208
for X,Y,sp in [(allowed-inside,T-inside,(1940,1494,1486,8,0,454)),
               (allowed&inside,T&inside,(1425,4714,812,3902,259,354))]:
    assert (len(X),len(Y),len(X&Y),len(Y-X),len((X-Y)&new.keys()),len(X-new.keys()))==sp
assert {p for p in allowed-inside-new.keys() if any(n in new for n in neighbours(p))}=={(4,2)}
assert len(nxt)==14 and len(nxt&inside)==9 and 359-t==353
print('Example verified.')
