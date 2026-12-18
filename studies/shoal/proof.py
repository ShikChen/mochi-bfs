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
def lower():
    for c in range(3):
        spec=job(1,c)
        for k in range(3):yield f'1u{c}-3-{k}-9',spec,'ledger',str(c),'3',str(k),'9'
    for c in range(3):
        pairs=[]
        for r in range(6):
            if c!=2 and r in (0,2):pairs.extend([(12,r),(12,r+6)])
            else:pairs.append((6,r))
        for j in range(12):assert sum(j%m==r for m,r in pairs)==1
        spec=job(3,c)
        for m,k in pairs:
            exe='relax' if k==0 or (c==0 and k==6)else 'block'
            yield f'{exe}-3u{c}-{m}-{k}-12',spec,exe,str(c),str(m),str(k),'12'
def compare():
    # All jobs have the same 21 remaining faces. The eight live corners
    # and domains used after this cut are identical, including the output.
    ref=None
    for c in range(3):
        lines=job(3,c).splitlines()
        q,n,i,j=map(int,lines[0].split())
        assert q==3 and (i,j)==(5,7)
        faces=lines[279:279+n]
        cut=faces.index('9 14')
        assert len(faces)-cut==21
        suffix=(lines[272:279],faces[cut:],lines[279+n:],
                [lines[1+(x-1)*19+y-1]for x in range(8,15)for y in range(11,15)])
        if ref is not None:assert suffix==ref
        ref=suffix
def scan(folder):
    for tag,data,exe,c,m,k,n in lower():
        print('lower',tag,flush=True)
        call(['./'+exe,folder/'tab'/tag,folder/('slim'+c),c,m,k,n]+(['head']if exe=='block'else[]),data)
def common(folder):
    compare()
    part=folder/'tab'
    pieces=sorted(part/tag for tag,data,exe,*_ in lower() if exe=='block')
    call(['./block',part/'tail','none','0','1','0','12','tail',*pieces],job(3,0))
def finish(folder):
    part=folder/'tab'
    for exe,name in [('ledger','left'),('relax','right')]:
        fs=sorted(part/t for t,_,module,*_ in lower()if module==exe)
        if exe=='relax':fs.append(part/'tail')
        call(['./fold',folder/name,*fs])
    out=sp.check_output(['./seam',folder/'left',folder/'right','131'],text=True)
    print(out,end='')
    rows=[list(map(int,t.split()))for t in out.splitlines()[-4:]]
    assert rows==[[131,0,0,0]]+[[0]*4 for _ in range(3)]
    print('Weighted bound 131 verified for up to 12 and 16 omissions')
if __name__=='__main__':
    with TemporaryDirectory()as t:
        folder=Path(t)
        (folder/'tab').mkdir()
        for b in range(3):
            solve(folder,b)
            sp.run([Path('split').resolve(),str(b)],cwd=folder,check=True)
        scan(folder)
        common(folder)
        finish(folder)
