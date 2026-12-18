"""Recompute top frontiers, then solve the bottom blocks and join them."""
from pathlib import Path
import subprocess as sp
from itertools import product
from tempfile import TemporaryDirectory
import branch,regular
if not __debug__:raise RuntimeError("Enable assertions")

def readorder(f):
    return {tag:seq for tag,*seq in (s.split()for s in Path(f).read_text().splitlines())}

def call(args,data=None):
    sp.run(args,check=True,text=True,input=data)

def solve(folder,b):
    # b = 0 if the central L22 site is present, 1 for absent, 2 for late.
    
    ref=folder/'ref'
    top=folder/('top'+str(b))
    if b!=2:
        regular.missing=bool(b)
        seq=readorder('off.txt' if b else 'orders.txt')
        for a in range(4):
            for tag in regular.kinds(0,a):
                data=regular.gen(0,a,int(tag[2:]),seq[tag])
                print('old upper',b,tag,end=' ',flush=True)
                call(['./sector',ref,ref,str(a)],data)
    seq2=readorder('routes.txt')
    with TemporaryDirectory() as t:
        pieces=[]
        for a,c in branch.keys(b):
            tag=f'0{a}{c}'
            data=branch.specification(0,a,c,seq2[tag])
            count=3 if tag=='022' else 1
            for j in range(count):
                f=Path(t)/(tag+'-'+str(j))
                pieces.append(str(a)+str(f))
                print('upper',tag,j,end=' ',flush=True)
                call(['./thin',f,'none','0',str(count),str(j)],data)
        start=['./joinlate',top] if b==2 else ['./mix',top,ref]
        call(start+pieces)
    if ref.exists():ref.unlink()

from account import job
RIGHT=[[(12, 0), (12, 6), (6, 1), (6, 2), (6, 3), (6, 4), (6, 5)], [(12, 0), (12, 6), (3, 1), (6, 2), (6, 3), (6, 5)], [(3, 1), (3, 2), (6, 0), (6, 3)]]
def lower():
    for q,c in product([1,3],range(3)):
        spec=job(q,c)
        parts=[(1,0)]if q==1 else RIGHT[c]
        cap=8 if q==1 else 11
        flag='p' if q==1 else 'j'
        for m,k in parts:assert 24%m==0 and 0<=k<m
        for i in range(24):assert sum(i%m==k for m,k in parts)==1
        for m,k in parts:
            yield f'{q}{flag}{c}-{m}-{k}-{cap}',spec,str(c),str(m),str(k),str(cap)
def scan(folder):
    for tag,data,c,m,k,n in lower():
        print('lower',tag,flush=True)
        call(['./ledger',folder/'tab'/tag,folder/('slim'+c),c,m,k,n],data)
def finish(folder):
    for q,name in [(1,'left'),(3,'right')]:
        fs=[folder/'tab'/t for t,*_ in lower()if t.startswith(str(q))]
        call(['./fold',folder/name,*fs])
    out=sp.check_output(['./seam',folder/'left',folder/'right','131'],text=True)
    print(out,end='')
    rows=[list(map(int,t.split()))for t in out.splitlines()[-4:]]
    assert rows==[[131,0,0,0]]+[[0]*4 for _ in range(3)]
    print('Weighted bound 131 verified for up to 11 and 15 omissions')
if __name__=='__main__':
    with TemporaryDirectory()as t:
        folder=Path(t)
        (folder/'tab').mkdir()
        for b in range(3):
            solve(folder,b)
            sp.run([Path('split').resolve(),str(b)],cwd=folder,check=True)
        scan(folder)
        finish(folder)
