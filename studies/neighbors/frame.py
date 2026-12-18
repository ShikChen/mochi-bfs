"""Count extendible tight binary windows. Run ./upper --tight < proof.txt | python3 frame.py."""
from collections import defaultdict
import sys
def extend(a,r,w):
    low=(1<<(r*(w-1)))-1
    h=defaultdict(list)
    for q in a:
        h[q&low].append(q>>(r*(w-1)))
    return [q | (v<<(r*w)) for q in a for v in h[q>>r]]
def trans(a,r,w):
    chunks=[sum(((t>>j)&1)<<(j*w) for j in range(r)) for t in range(1<<r)]
    m=(1<<r)-1
    return [sum(chunks[(q>>(j*r))&m]<<j for j in range(w)) for q in a]
def crop(q,r,i,j):
    return sum(((q>>(r*(i+u)+j))&15)<<(4*u)for u in range(4))
def connected_to_frame(q,r):
    inside=sum(((1<<(r-2))-1)<<(r*i+1)for i in range(1,r-1))
    cur=q&~inside
    left=sum(((1<<r)-2)<<(i*r)for i in range(r))
    while cur!=q:
        x=cur | ((cur&left)>>1) | ((cur&(left>>1))<<1)
        y=q & (x | (x>>r) | (x<<r))
        if y==cur:return False
        cur=y
    return True
def prune(a,r):
    # Each overlap of size (r-1) x r must also occur on the opposite side.
    m=(1<<(r*(r-1)))-1
    global radius
    while True:
        n=len(a)
        for i in range(2):
            low={q&m for q in a}
            high={q>>r for q in a}
            b=[q for q in a if q>>r in low and q&m in high]
            if len(b)<len(a):
                radius+=1
            a=trans(b,r,r)
        if len(a)==n:return a
values={0:0}
for row in sys.stdin:
    z,e=map(int,row.split())
    assert z not in values
    values[z]=e
a=list(values)
def fsum5(q):
    total=0
    for r in range(2):
        for c in range(2):
            z=0
            for i in range(4):
                for j in range(4):
                    x=4-i if r else i
                    y=4-j if c else j
                    z |= ((q>>(5*x+y))&1)<<(4*i+j)
            total+=values[z]
    return total

assert __debug__ and len(set(a))==len(a)==436
assert all(0<=q<65536 for q in a)
radius=0
for r in range(4,7):
    j=0
    a=[q for q in a if connected_to_frame(q,r)]
    if r==5:a=[q for q in a if fsum5(q)==0]
    n=len(a)
    a=prune(a,r)
    print('side',r,'eligible',n,'stable',len(a),'top left nonempty',len({crop(q,r,j,j)for q in a})-1,flush=True)
    print('radius',radius)
    if r==6:break
    # All four overlapping squares at the preceding size have offsets at most 1.
    radius+=1
    b=extend(a,r,r)
    a=extend(trans(b,r,r+1),r+1,r)
v={crop(q,6,0,0) for q in a}-{0}
assert radius==21 and len(v)==180
assert v==set(map(int,open('allowed.txt').read().split()))
print('verified',len(v),'nonempty patterns')
