"""Read raw diagonal text. Independently count the layers on a Cartesian grid."""
from pathlib import Path
from collections import Counter,deque
if not __debug__: raise RuntimeError('Enable assertions')
def check(letter,w,b,c,last,goal):
    grid=Path('board'+letter+'.txt').read_text().splitlines()
    assert len(grid)==w-1
    live={(0,0)}
    for i,row in enumerate(grid,1):
        js=[j for j in range(1-b,c)if (i+j)%2==0]
        assert set(row)<=set('#.') and len(js)==len(row)
        live.update((i,j) for j,v in zip(js,row) if v=='#')
    assert {(i,j)for i,j in live if i<=2 and j<=2}=={(0,0),(1,-1),(2,0)}
    if letter=='B':assert (3,-15) not in live
    if letter=='D':assert (3,-15) in live
    S={((i+j)//2,(i-j)//2)for i,j in live}
    d={(0,0):0}
    q=deque(d)
    while q:
        x,y=q.popleft()
        for u in [(x,y+1),(x+1,y),(x-1,y),(x,y-1)]:
            if u in S and u not in d:
                d[u]=d[x,y]+1
                q.append(u)
    assert set(d)==S
    if letter=='D':assert d[-6,9]==23
    profile=Counter(d.values())
    assert max(profile)==last and max(profile.values())==profile[last]==goal
    print(letter,'cells',len(S),'profile',*[profile[i]for i in range(last+1)])
    print(letter,'round',last+1,goal)
if __name__=='__main__':
    check('A',20,14,14,23,63)
    check('B',20,16,16,23,71)
    check('D',20,16,16,23,72)
    for b,n in zip(range(8,20,2),[52,53,53,53,51,49]):
        check('C'+(str(b) if b!=10 else ''),18,b,26-b,19,n)
