from check import *
def fifth(s):
    i,j=(3,11)if s else(11,3)
    p=read('five%d.txt'%s)
    d=bfs(p);layer=lambda k:{v for v,n in d.items()if n==k}
    assert max(d.values())==37 and all(0<d[t]<18 for t in trunk-{(16,-4),(14,4)})
    assert layer(18)=={(16,-4),(14,4)} and layer(20)==prior|added(i,j)
    L=layer(37)
    assert len(L&U)==121==129-len(excluded(added(i,j)))
    assert L-U==new_sites(0,6)|new_sites(1,6)|{(23-2*s,3*(2*s-1))}
    a=part(s,2,11,0,2-s)[0]
    b=part(1-s,0,3,6,0)[0]
    ref=a|b|line
    d=bfs(ref)
    assert layer(18)=={(16,-4),(14,4)} and layer(20)==prior|added(i,j)
    assert max(d.values())==37 and len(layer(37))==125
    assert layer(37)-L=={(13-2*s,(2*s-1)*3),(21-2*s,(2*s-1)*7)}
    assert L-layer(37)==new_sites(s,6)|{(23-2*s,3*(2*s-1))}
    print('Five new positions after two losses',s,len(L&U),len(L-U))
    return ref,p
if __name__=='__main__':
 for s in [0,1]:fifth(s)
