"""Verify all-odd upper bounds. Uses up to a few GB of temporary disk per job."""
from pathlib import Path
import sys, tempfile, subprocess

def call(args,work):
    z=subprocess.run([str(x) for x in args],check=True,cwd=work,
                     capture_output=True,text=True)
    return z.stdout.split(),[list(map(int,line.split())) for line in z.stderr.splitlines()]

def odd(root,goal,exe):
    with tempfile.TemporaryDirectory() as work:
        for k in range(3,11):
            ans,stats=call([exe,root,k,0,goal],work)
            assert len(stats) in (117,234)
            assert [x[0] for x in stats[:117]]==list(range(117))
            peak=max(x[2] for x in stats[:117])
            states=sum(x[2] for x in stats[:117])
            label=f'B={2*root+2:2d}  target={goal}  K={k}'
            if len(stats)==117:
                assert ans==['0'] and stats[-1][2]==0
                print(label,'empty',states,peak,flush=True)
                return
            assert len(ans)==2 and ans[0]==ans[1] and int(ans[0])>=goal
            assert [x[0] for x in stats[117:]]==list(reversed(range(117)))
            assert stats[-1][2:]==[1,1]
            print(label,'max',ans[0],states,peak,max(x[3] for x in stats[117:]),flush=True)
    raise RuntimeError('target still possible')

def main(args):
    with tempfile.TemporaryDirectory() as folder:
        exe=Path(folder).resolve()/'odd'
        subprocess.run(['g++','-std=c++17','-O3','-march=native','odd.cpp','-o',exe],check=True)
        if args==['late']:
            for r in [4,5,6]:
                odd(r,53,exe)
            return
        for r in ([int(x) for x in args] if args else range(3,9)):
            assert 3<=r<=8
            odd(r,[53,54,54,54,52,50][r-3],exe)
if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main(sys.argv[1:])
