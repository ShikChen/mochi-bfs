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
import bundle,debt
from holes import verify
def pieces(mode,q,c):
    if mode=='d':
        if q==1:return [(1,0)]
        if c==1:return [(3,2),(6,0),(6,3),(6,1),(6,4)]
        return [(3,i)for i in range(3)]
    return [(3,i)for i in range(3)] if q==3 and c else [(1,0)]
focused={'3d0_3-0','3d0_3-1','3d1_6-0'}
def selected(tag):return tag.replace('d','f') if tag in focused else tag
def lower(mode):
    if mode=='f':
        for tag,*rest in lower('d'):
            if tag in focused:yield selected(tag),*rest
        return
    for q,c in product([1,3],range(3)):
        spec=(bundle if mode=='d' else debt).job(q,c)
        parts=pieces(mode,q,c)
        for w in range(12):
            assert sum(w%a==b for a,b in parts)==1
        for a,b in parts:
            assert 12%a==0
            yield f'{q}{mode}{c}_{a}-{b}',spec,str(c),str(a),str(b)

def scan(folder,mode):
    src={'d':'joint','f':'strict','c':'four'}[mode]
    for tag,data,c,a,b in lower(mode):
        print('lower',tag,flush=True)
        call(['./'+src,folder/'tab'/tag,folder/('slim'+c),c,a,b],data)

def finish(folder,mode):
    for q,name in [(1,'left'),(3,'right')]:
        fs=[folder/'tab'/t for t,*_ in lower(mode)if t.startswith(str(q))]
        if mode=='f':
            # Only require the corner in some parts. Remaining cases
            # without this requirement can only increase the bound.
            fs=[folder/'tab'/selected(t) for t,*_ in lower('d')if t.startswith(str(q))]
        call(['./fold',folder/name,*fs])
    out=sp.check_output(['./seam',folder/'left',folder/'right','125' if mode!='c' else '131'],text=True)
    print(out,end='')
    rows=[list(map(int,t.split()))for t in out.splitlines()[-4:]]
    assert len(rows)==4 and all(len(r)==4 for r in rows)
    if mode=='d':
        assert rows==[[131-i-j+int(i>=2 and j==3) for j in range(4)]for i in range(4)]
        print('16 upper bounds for gaps and branches')
    elif mode=='f':
        assert rows[2][3]==126
        print('All right omissions except the corner bounded by 126 with both branches and left intact')
    else:
        assert rows[0][0]==131 and sum(map(sum,rows))==131
        print('Regional upper bound 131 verified')
    return rows

if __name__=='__main__':
    verify()
    with TemporaryDirectory()as t:
        folder=Path(t)
        (folder/'tab').mkdir()
        for b in range(3):
            solve(folder,b)
            sp.run([Path('split').resolve(),str(b)],cwd=folder,check=True)
        for mode in ['d','f','c']:
            scan(folder,mode)
            finish(folder,mode)
            if mode=='f':
                for job in ['d','f']:
                    for t,*_ in lower(job):(folder/'tab'/t).unlink()
