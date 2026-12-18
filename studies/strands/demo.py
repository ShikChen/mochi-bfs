"""Rebuild node 23 and all sixteen combinations of its four independent edits."""
from large import *
import json
def demo():
    sh,A=combine(23,0)
    assert sh.F==1743
    specs=[]
    pairs=[(4,12),(20,28),(9,25),(11,27)]
    for a,b,d in [(0,0,-2),(0,1,0)]:
        x,y=uppair(a,b,d)
        specs.append(((x,*upper[a,x],'U'),(y,*upper[b,y],'U')))
    specs.extend([moves[2,13,-2],moves[8,14,2]])
    D=[];G=[]
    for (i,j),(s,t)in zip(pairs,specs):
        v,B=alter(23,0,sh,A,{i:s,j:t})
        C=set()
        for l in (i,j):
            n,path=getboxes(23)[l]
            w,b,c=seeds[n][0][:3]
            C|={coord(path,(x,y))for x in range(1,w)for y in range(1-b,c)if not (x+y)%2}
        X=sorted(B-A-C)
        assert len(X) in (1,2)
        print('Patch',i+1,j+1,s[0],t[0],v.F-sh.F,len(A^B),X)
        D.append(sorted(A^B));G.append(X)
    assert len(set().union(*D))==sum(map(len,D))
    for m in range(16):
        T=A^set().union(*(D[i]for i in range(4)if m>>i&1))
        v,L=check_board(23,0,T,1743+m.bit_count()+(m&1))
        assert all(L[p]==1 for i in range(4)if m>>i&1 for p in G[i])
        print('Case',m,v.F)
    assert full(23,0)==(v,T)
    return [sorted(A),D,G]
if __name__=='__main__':
    out=demo()
    if len(__import__('sys').argv)>1:Path('demo.json').write_text(json.dumps(out,separators=(',',':')))
