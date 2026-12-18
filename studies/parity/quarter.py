"""Bound the number of lost targets per prefix discrepancy."""
from itertools import combinations,product
from pathlib import Path
import subprocess,tempfile,os
os.chdir(Path(__file__).resolve().parent)
if not __debug__:raise RuntimeError("Enable assertions")
def expanded(s):
    return {(x+i,y+j)for x,y in s for i,j in product(range(-1,2),repeat=2)}
def elementary():
    four=set(product(range(2),repeat=2))
    grow=[max(len(expanded(four)-expanded(set(a)))for a in combinations(four,4-t))for t in range(4)]
    assert grow==[0,1,4,7]
    c=[0]*145
    c[4]=16
    for k in range(5,145):
        c[k]=min(144,max(c[k-t]+grow[t]for t in range(1,min(k-4,3)+1)))
    assert max(c[k]-k+4 for k in range(4,145))==88
    print("Extra area",grow,"elementary bound 88")
if __name__=='__main__':
    elementary()
    with tempfile.TemporaryDirectory()as tmp:
        exe=Path(tmp).resolve()/'quarter'
        subprocess.run(['g++','-std=c++17','-O3','-march=native','quarter.cpp','-o',exe],check=True)
        s=subprocess.check_output([exe],text=True)
    print(s,end='')
    local=int(s.splitlines()[0].split()[-1])
    assert 0<local<=88
    divisor=(local*10**9//(3172616*500)+1)*500
    assert local*10**9<3172616*divisor
    print("Prefix loss coefficient and divisor",local,divisor)
