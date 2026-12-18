"""Bound the last layer when the two upper groups branch without fixing L22."""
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
    folder.mkdir()
    ref=folder/'ref'
    top=folder/'top'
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
    for q in (1,3):
        out=folder/('side'+str(q//2))
        if b==2:
            data=branch.specification(q,0,32,seq2[f'{q}032'])
            print('late lower',q,end=' ',flush=True)
            call(['./probe',out,top,'0'],data)
        else:
            for a in range(4):
                for tag in regular.kinds(q,a):
                    data=regular.gen(q,a,int(tag[2:]),seq[tag])
                    print('lower',b,tag,end=' ',flush=True)
                    call(['./bottom',out,top,str(a)],data)

def certify(left,right,i,j):
    print('joined',i,j,flush=True)
    s=sp.check_output(['./weight',left,right,'131',str(i),str(j)],text=True)
    print(s,end='')
    grid=[list(map(int,row.split()))for row in s.splitlines()[-4:]]
    assert len(grid)==4 and all(len(row)==4 for row in grid)
    assert max(map(max,grid))<=131
    if i==j==0:assert min(map(min,grid))==131

if __name__=='__main__':
    with TemporaryDirectory()as t:
        dirs=[Path(t)/str(j)for j in range(3)]
        for i,f in enumerate(dirs):solve(f,i)
        for i,j in product(range(3),repeat=2):certify(dirs[i],dirs[j],i,j)
        print('All 16 upper choices certified')
