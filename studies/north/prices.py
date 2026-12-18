"""Independent check of the two tables, without invoking the frontier DP."""
from pathlib import Path
from itertools import product
if not __debug__:raise RuntimeError('Enable assertions')

def contribution(corners):
    # Positive labels on an odd cell's four adjacent even cells.
    levels=set(corners)-{0}
    if levels=={1}:
        reward=64
        earlier,later=1,None
    elif len(levels)==2 and max(levels)==min(levels)+1:
        reward=0
        earlier,later=max(levels),min(levels)
    else:
        reward=0
        earlier=later=None
    def role(x):
        if x==0:return 3
        return int(x==later)+2*int(x==earlier and corners.count(x)==1)
    a,b,c,d=corners
    return (a,c,role(a),role(c)), (b,d,role(b),role(d)), reward

def check(name,length,patterns):
    entries=[[{}for j in range(4)]for i in range(length+1)]
    for row in Path(name).read_text().splitlines():
        i,j,a,c,x,y,v=map(int,row.split())
        assert 1<=i<=length and 0<=j<4
        assert (a,c,x,y) not in entries[i][j]
        entries[i][j][a,c,x,y]=v
    n=0
    for i in range(1,length+1):
        for j in (0,2):
            left=entries[i][j]
            right=entries[i][j+1]
            for x,y,r in patterns:
                assert left[x]+right[y]>=r
                n+=1
    print('independent price check',name,n)
if __name__=='__main__':
    patterns=[contribution(v)for v in product(range(12),repeat=4)]
    check('A.txt',14,patterns)
    check('B.txt',16,patterns)
