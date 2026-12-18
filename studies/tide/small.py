"""Exhaustive small boards. Check every (score, word), not only an optimum."""
from certify import *
import random

def cases():
    rng=random.Random(7304)
    # Guaranteed examples of both supply times.
    for t in (1,2):
        h=7-t
        yield h,1,[[0,v]for v in range(6,t-1,-1)],[1]*(h*2),[31],0,2
    for _ in range(140):
        h=rng.randint(3,5)
        w=rng.randint(1,3 if h<=4 else 2)
        d=[]
        for j in range(w):
            for i in range(h):
                if i==h-1:d.append([0,1,2])
                elif i==h-2:d.append([0,rng.choice([1,2,3])])
                elif rng.randrange(3)==0:d.append([0,6])
                else:d.append([0,rng.randint(1,6)])
        f=[int(rng.random()<0.85)for _ in range(h*(w+1))]
        m=[rng.choice([31,31,31,3,9,11,27,rng.randint(0,31)])for _ in range(w)]
        yield h,w,d,f,m,rng.choice([0,0,0,1,2,3]),rng.randrange(1,h-1)

def direct(h,w,d,f,m,low,cut):
    corners=[]
    for j in range(w+1):
        for i in range(h):
            if f[j*h+i]:
                corners.append([s*h+r for s in (j-1,j)for r in (i-1,i)if 0<=s<w and 0<=r<h])
    out=set()
    tried=0
    for z in product(*d):
        tried+=1
        score=0
        supported=set()
        for sq in corners:
            labels={z[t]for t in sq if z[t]}
            if labels=={1}:score+=1
            if labels and max(labels)==min(labels)+1:
                supported.update(t for t in sq if z[t]==min(labels))
        if score<low or any(0<v<6 and i%h!=h-1 and i not in supported for i,v in enumerate(z)):continue
        word=[z[i]+2*int(i in supported)for i in range(h-1,h*w,h)]
        if all(mask>>digit&1 for mask,digit in zip(m,word)):out.add((score,tuple(reversed(word))))
    return out,tried

def automated(exe,h,w,d,f,m,low,cut):
    raw=[h,w,low,cut]+[sum(1<<v for v in vals)for vals in d]
    for j in range(w+1):raw+=f[j*h:(j+1)*h]+[-1]
    A=Words(exe,raw+m)
    def unpack(x):
        if x==1:yield ()
        elif x:
            for i,y in enumerate(A.arcs[x]):
                for tail in unpack(y):yield (i,)+tail
    return {(k,t)for k,x in A.roots.items()for t in unpack(x)}

def main():
    n=total=used=0
    digits=set()
    with tempfile.TemporaryDirectory()as tmp:
        exe=compile_words(tmp)
        for arg in cases():
            n+=1
            A,count=direct(*arg)
            B=automated(exe,*arg)
            assert A==B,(arg,A-B,B-A)
            total+=count
            used+=len(A)
            for k,t in A:digits.update(t)
    assert digits==set(range(5))
    print('Direct enumeration',n,total,used,sorted(digits))
if __name__=='__main__':main()
