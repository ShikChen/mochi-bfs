"""Two separate witnesses with six new centres at excess loss three."""
from validate import *
for s in (0,1):
    i,j=(3,11) if s else (11,3)
    p=read(f'six{s}.txt')
    hits,d=test(p,i,j)
    assert len(hits&U)==120==131-len(excluded(added(i,j)))-3
    r,sg=16-2*s,2*s-1
    X={(r-7,5*sg)};YZ={(r-5,5*sg),(r-5,7*sg)}
    target={(11,-5),(11,-7),(9,5),(9,7),(r+5,3*sg),(r+5,5*sg)}
    assert hits-U==target
    # Recover the old slot, replace Y,Z by X, then check both
    # halves against the certified catalogue of inclusion-maximal sets.
    before=hits-YZ|X|{(r-3,3*sg)}
    assert len(before-U)==5 and len(before&U)==121
    for side,a in enumerate((i,j)):
        z=mask(before&set(F[side]))
        assert z in cand(side,a)
    print('side',s,'old',len(hits&U),'new',sorted(hits-U),'F',len(hits))
