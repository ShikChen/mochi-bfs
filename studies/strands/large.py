"""Independently render every 32-tile board and a selection of larger examples."""
from totals import *
def full(k,z):
    h=levels[k]
    if h==4:return stage4(k,z)
    (a,A),(b,B)=[full(*t)for t in sub(k,z)]
    d,e=map(int,trees[k][2:4])
    sh=join(a,b,d,e)
    V=unfold(a,b,d,e,A,B)
    updates={}
    if h%2:
        check_edge(k,z)
        for (i,j,p,si,q,sj),L in crossings(k,z).items():
            key=(p,q,L[0][2]-L[0][1])
            if key not in moves:continue
            assert i not in updates and j not in updates
            updates[i],updates[j]=moves[key]
    if updates:sh,V=alter(k,z,sh,V,updates)
    else:check_board(k,z,V,sh.F)
    assert sh.F==sum(subtotal(k,z))
    return sh,V
def test():
    for k,z in sorted(groups(5)):
        sh,V=full(k,z)
        print('32 tiles',k,z,subtotal(k,z),sh.F,flush=True)
    samples=[]
    for k,z in sorted(groups(7)):
        if any(key in moves for key in stage(k,z)):
            samples.append((k,z))
    for k,z in samples[:3]:
        sh,V=full(k,z)
        print('128 tiles',k,z,subtotal(k,z),sh.F,flush=True)
if __name__=='__main__':test()
