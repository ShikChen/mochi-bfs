"""Certify the ceiling with all leaves at the same height, clocks ignored."""
from tables import tables


def child(dp):
    groups = {}
    for (x,y),n in dp.items():
        groups.setdefault(y,[]).append((x,n))
    out = {}
    for y,L in groups.items():
        x = 2*y+1
        for u,n in L:
            for v,m in groups.get(y+1,()):
                key = x,(u+v)//2
                if out.get(key,0)<n+m:
                    out[key] = n+m
    return out


def cap(g):
    p,q = 203174,10**6
    unit = 64*p*10**8
    hidden = None
    assert 141421356**2 < 2*10**16
    for k in range(16):
        values = {}
        for (x,y),n in g.items():
            assert 2*x*y>=32
            values[x,y] = (64*(p*x*y-q*n)-p*(x*x+2*y*y+512))*10**8 + (2*x*y-32)*141421356*p
        low = min(values.values())
        best = low if hidden is None else min(low,hidden)
        print('level',k,'states',len(g),'min scaled lower bound',best)
        if best>=0:
            print('Same height upper bound',p,'/',q)
            return
        cut = 360*unit
        if any(z>cut for z in values.values()):
            hidden = cut if hidden is None else min(hidden,cut)
        if hidden is not None:
            hidden += best
        g = child({v:n for v,n in g.items() if values[v]<=cut})
    raise AssertionError("No bound obtained")


if __name__=='__main__':
    cap(tables()['all'])
