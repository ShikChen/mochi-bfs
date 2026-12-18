"""Run from any directory with Python >= 3.10 and GNU C++17. Assertions required."""
import ten, seams, rates, witnesses
from pathlib import Path
import tempfile, subprocess
from itertools import product
def cost(k,M,P,Q):
    J=2*P+3*Q
    assert 0<=k<=3*M+J+P
    x=k-3*M
    if x<=0:return 2*k+k%3
    if x==1:return 6*M+4
    if x<=J:return 6*M+3*x
    return 6*M+3*J+5*(x-J)

def tiny_budgets():
    count=0
    for M,A,B,C,D in product(range(1,4),repeat=5):
        dp=[0]
        for n,r in [(8,M),(4,A),(16,B),(7,C),(15,D)]:
            for _ in range(r):
                arr=dp+[10**6]*3
                for name,b,g in witnesses.patches[n]:
                    for k,v in enumerate(dp):arr[k+g]=min(arr[k+g],v+b)
                dp=arr
        best=10**6
        for k in reversed(range(len(dp))):
            best=min(best,dp[k])
            assert best==cost(k,M,A+B,C+D)
            count+=1
    print('Small knapsacks',3**5,'budget checks',count)

def main():
    arcs,border=ten.prepare()
    ten.sites.cache_clear()
    far=seams.certify(arcs)
    mods=witnesses.boards()
    count=witnesses.numbers()
    rows=witnesses.report(count)
    for k,f,M,P,Q,J,B2,K2,B3,K3 in rows:
        assert cost(K2,M,P,Q)==B2 and cost(K3,M,P,Q)==B3
    tiny_budgets()
    witnesses.audit_boards(mods,count)
    with tempfile.TemporaryDirectory() as td:
        binary=str(Path(td)/'scan')
        subprocess.run(['g++','-std=c++17','-O3','scan.cpp','-o',binary],check=True)
        ten.small(binary)
        print('Earlier bound on the first part',flush=True)
        assert ten.prove(binary,arcs,border,False)==ten.prove(binary,arcs,border,True)
        print('Second and third parts: forward',flush=True)
        f=rates.audit(binary,far,border,False)
        print('Second and third parts: reverse',flush=True)
        r=rates.audit(binary,far,border,True)
        assert f==r
    print('Verified: 96 paired first-part tables and 128 new tables including both directions.')
if __name__=='__main__':main()
