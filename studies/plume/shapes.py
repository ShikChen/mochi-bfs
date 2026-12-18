"""Enumerate terminal sets, then independently test 96 physical boards by BFS."""
from pathlib import Path
from collections import deque, Counter
from itertools import product
import json
if not __debug__:raise RuntimeError('Enable assertions')

# Each row contains the alternatives for one group, in diagonal coordinates.
groups=[
 [[[25,-3],[27,-3]],[[27,-3],[27,-1]],[[27,-1],[29,-1]]],
 [[[3,-3],[5,-13],[5,-3]],[[3,-3],[5,-9],[5,-3]],
  [[5,-13],[5,-5],[5,-3]],[[5,-13],[5,-5],[7,-5]]],
 [[[1,3],[3,3],[3,9]],[[1,3],[3,3],[3,13]],
  [[3,3],[3,5],[3,13]],[[3,5],[3,13],[5,5]]],
 [[[9,17],[17,15],[17,17],[19,13]],[[11,13],[13,15],[13,17],[21,17]]]]
trunk={(i,0)for i in range(2,16,2)}|{(16,-j)for j in (2,4,6)}|{(14,j)for j in (2,4,6)}
tips={(16,-8),(14,8)}
forks={(16,-10),(18,-10),(14,10),(16,10)}
assert len(trunk)==13

def half(s,row):
    assert len(row)==126
    k={(2*i,2*j):int(row[(i-1)*9+a],20)for i in range(1,15)
       for a,j in enumerate(range(-9,0) if s==0 else range(1,10))}
    p={v for v in k if k[v]}
    for i in range(1,8):k[2*i,0]=19-i
    terminal=set()
    for i in range(1,30,2):
        for j in range(-19+20*s,20*s,2):
            if i==1 and j<=2:continue
            c={k.get((i+u,j+v),0)for u in (-1,1)for v in (-1,1)}-{0}
            if c=={1}:p.add((i,j));terminal.add((i,j))
            if len(c)==2 and max(c)-min(c)==1:p.add((i,j))
    return p,frozenset(terminal)

