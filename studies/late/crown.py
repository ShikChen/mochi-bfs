from itertools import product,combinations
def near(x):return {(x[0]+i,x[1]+j)for i,j in [(1,0),(-1,0),(0,1),(0,-1)]}
def cover(s):return set().union(*(near(p)for p in s))
def subsets(s):
 return (set(t) for i in range(1,len(s)+1)for t in combinations(s,i))
root={(0,0)}
def four():
 p5={(0,-1)}
 best={}
 for v3 in subsets(cover(root)-p5):
  v2=cover(v3)-cover(p5)
  for m in subsets(v2):
   v1=cover(m)-cover(root)
   v0=cover(v1)-cover(v3|p5)
   z=(len(v3),len(m))
   best[z]=max(best.get(z,0),len(v0))
 return best
four_results=four()
def six():
 p7={(0,-1)}
 best={}
 for v5 in subsets(cover(root)-p7):
  for v4 in subsets(cover(v5)-cover(p7)):
   for v3 in subsets(cover(v4)-cover(root)):
    v2=cover(v3)-cover(v5|p7)
    v1=cover(v2)-cover(v4|root)
    v0=cover(v1)-cover(v3|v5|p7)
    z=len(v4)
    best[z]=max(best.get(z,0),len(v0))
 return best
six_results=six()
# Cover all possible third levels, then allow every available age-2
# and age-1 vertex. Admitting extra vertices here only raises the bound.
from fractions import Fraction as F
from math import isqrt
if not __debug__:raise SystemExit('Keep assertions enabled.')
for (parents,b),value in four_results.items():
    assert value<=min(5*b,13)
    assert 3*value<=10*(1+b)
assert max(six_results.values())==25
print('four-step maxima by age-2 count',
      [max(v for (p,k),v in four_results.items() if k==j) for j in range(1,6)])
print('six-step maxima by age-4 count',[six_results[i] for i in range(1,6)])
s=F(67,50)
for j in range(4,10):
    blocked=j+1+isqrt(4*j-1)+1
    s*=1+F(1,(2*j+1)**2-blocked)
s*=F(41,40)
assert s>F(143,100)
print('white factor',s,float(s))
