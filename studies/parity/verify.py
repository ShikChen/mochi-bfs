"""Verify each cap from the original leaves and assembly instructions."""
from solver import *

def audit(exe):
    R=batch2()
    print('Geometry checked',flush=True)
    tables=sorted({(n,e) for c,K,F in R for n,d,e in c})
    caps={(int(n),h):int(v) for n,h,v in (line.split() for line in Path('bounds.txt').read_text().splitlines())}
    assert len(caps)==len(tables)
    saved={};peak=memo=work=0
    for z,(n,d) in enumerate(tables):
        g=problem(n,d)
        cap=caps[n,sha256(d).hexdigest()]
        g[2]+=cap
        if tuple(g)not in saved:saved[tuple(g)]=solve(exe,g)
        ans,p,t,m=saved[tuple(g)]
        print('Table',z,n,cap,g[2],ans,p,t,m,flush=True)
        assert ans==g[2]
        peak=max(peak,p);memo=max(memo,m);work+=t
    print('Tables / distinct / peak / memo / work',len(tables),len(saved),peak,memo,work)
if __name__=='__main__':
    validate()
    with tempfile.TemporaryDirectory()as tmp:
        exe=Path(tmp).resolve()/'iso'
        subprocess.run(['g++','-std=c++17','-O3','-march=native','frontier.cpp','-o',exe],check=True)
        audit(exe)
    print('All parity table bounds verified.')
