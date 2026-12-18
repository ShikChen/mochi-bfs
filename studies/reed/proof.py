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
        pieces=[];restricted=[]
        for a,c in branch.keys(b):
            tag=f'0{a}{c}'
            data=branch.specification(0,a,c,seq2[tag])
            count=3 if tag=='022' else 1
            for j in range(count):
                f=Path(t)/(tag+'-'+str(j))
                pieces.append(str(a)+str(f))
                if b==0 and (7,6)in branch.prepare(0,a,c)[2]:
                    restricted.append(pieces[-1])
                print('upper',tag,j,end=' ',flush=True)
                call(['./thin',f,'none','0',str(count),str(j)],data)
        start=['./joinlate',top] if b==2 else ['./mix',top,ref]
        call(start+pieces)
        if b==0:
            assert len(restricted)==15
            call(['./mix',folder/'top3',ref]+restricted)
    if ref.exists():ref.unlink()


import struct,ring
from boards import gain,pairs
def codes(q,b):
    # 0 for unrestricted early C, 1 for omitted C, 2 for late C.
    # 3 and 4 require a possible path to early C through the upper/lower group.
    # 5 omits the late-C state with code 30.
    yield from ([0] if b==0 else [3,4])
    yield 1
    if (q,b)!=(3,0):yield 2
    if q==3 and b in [1,3]:yield 5
def tasks():
    routes=readorder('lower.txt')
    done=set()
    for q,b in product([1,3],range(4)):
        for c in codes(q,b):
            code=c if c<=2 else 2 if c==5 else 0
            t=f'{q}{b}{c}';v=f'{q}{b}{code}'
            done.add(v)
            data=ring.specification(q,b,16*code,routes[v])
            if c==4:
                i,j=(9,6)if q==1 else (8,14)
                rows=data.splitlines()
                n=1+19*(i-1)+j-1
                assert int(rows[n].split()[1])&257==257
                rows[n]='0 257 0'
                data='\n'.join(rows)+'\n'
            src=['top0','top1','slim2'if q==3 else 'top2','slim3','slim0','without'][c]
            yield t,src,code,data
    assert set(routes)==done
def reduce(folder):
    for b in (0,2,3):
        sp.run([Path('split').resolve(),str(b)],cwd=folder,check=True)
    data=(folder/'slim2').read_bytes()
    with (folder/'without').open('wb')as f:
        for k,v in struct.iter_unpack('=QI',data):
            if k&31!=30:f.write(struct.pack('=QI',k,v))
def join(folder,exclude=False):
    count=hits=0
    for b,d in product(range(4),repeat=2):
        if exclude and not (d==3 or (b==3 and d==1)):continue
        l='012' if not b else '3412'
        r='01' if not d else '3415' if exclude else '3412'
        print(b,d,flush=True)
        out=sp.check_output([Path('open').resolve(),l,r,'132' if exclude else '131',str(b),str(d)],cwd=folder,text=True)
        print(out,end='')
        rows=[list(map(int,z.split()))for z in out.splitlines()[-4:]]
        assert len(rows)==4 and all(len(z)==4 for z in rows)
        if exclude:
            assert max(map(max,rows))<132
            continue
        for a,c in product(range(4),repeat=2):
            if (a,b)not in pairs or (c,d)not in pairs:
                assert rows[a][c]==0
                continue
            bonus=gain(pairs.index((a,b)),pairs.index((c,d)))
            assert rows[a][c]==131+bonus
            count+=1;hits+=bonus
    if not exclude:
        assert (count,hits)==(144,20)
        print('Verified 144 upper bounds including 20 gains')
    else:print('No gain remains without the delayed return')
if __name__=='__main__':
    with TemporaryDirectory()as t:
        folder=Path(t)
        (folder/'tab').mkdir()
        for b in range(3):solve(folder,b)
        reduce(folder)
        for tag,src,code,data in tasks():
            print('lower',tag,flush=True)
            call(['./rim',folder/'tab'/tag,folder/src,str(code)],data)
        join(folder)
        join(folder,True)
