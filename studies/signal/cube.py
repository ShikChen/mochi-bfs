"""Integer evaluation by transfer along the columns of one face.
For a general power of two n this uses O(n^2) bits for a state name,
but exponentially many states. Run without -O.
"""
from collections import defaultdict
from itertools import product
from math import log2
import sys

def thue(n):
    return tuple(bin(i).count("1") % 2 for i in range(n))

def cube(n):
    assert n>0 and not n & (n-1)
    words = (None,) + tuple(product(range(2), repeat=n))
    s = thue(n)
    # Cells are read one after another by rows. A frontier entry
    # stores the signal and a flag for a missing forward neighbor.
    dp = {((None,False),)*n: 1}
    for i,j in product(range(n),repeat=2):
        interior = 0<i<n-1 and 0<j<n-1
        nd = defaultdict(int)
        for state, num in dp.items():
            a, need_a = state[0]
            b, need_b = state[-1] if j else (None,False)
            for w in words:
                if not w:
                    if need_a:continue
                    nd[state[1:]+((None,False),)] += num
                    continue
                wa = a and w[1:]==a[:-1]
                aw = a and a[1:]==w[:-1]
                if (need_a and not aw) or (a and not (wa or aw)):continue
                wb = b and w[1:]==b[:-1]
                bw = b and b[1:]==w[:-1]
                if b and not (wb or bw):continue
                left = state[1:]
                if bw and need_b: left = left[:-1]+((b,False),)
                right = ((w,interior and not (wa or wb)),)
                factor = 1 + (2**n if (i+j)%2==0 and w==s else 0)
                nd[left+right] += num * factor
        dp = nd
    return sum(num for state,num in dp.items() if not any(t for _,t in state))

def direct(n):
    # Explicit five-symbol cube. For n=1,2 there are no interior columns.
    assert n in (1,2)
    count=0
    for a in product(range(5),repeat=n**3):
        cols=[]
        for p in range(n*n):
            word=a[n*p:n*p+n]
            if max(word)==0: cols.append(None)
            elif min(word)>0 and max(word)<=2:cols.append(tuple(t-1 for t in word))
            elif min(word)>2 and (p//n+p%n)%2==0:cols.append(thue(n))
            else:break
        if len(cols)<n*n:continue
        if all(not cols[i] or not cols[j] or cols[i][1:]==cols[j][:-1] or cols[j][1:]==cols[i][:-1]
               for i in range(n*n) for j in range(i)
               if abs(i//n-j//n)+abs(i%n-j%n)==1):count+=1
    return count

if __name__=='__main__':
    assert __debug__
    z=1
    for j in range(3):
        n=1<<j
        prev,z=z,cube(n)
        if n<=2:assert z==direct(n)
        if j:assert z<=prev**8
        print(j,n,z,log2(z)/n**3)
