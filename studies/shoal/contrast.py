"""A single upper root. Compare the cost of forcing the inner or outer root."""
from panels import *
for s in range(2):
    for h in (1,2):
        a,b=(0,h) if s else(h,0)
        if h==2:p=witness(a,b)
        else:p,_=both((0,a,int(a>0),0),(0,b,int(b>0),0))
        d=bfs(p)
        layer=lambda c:{v for v in d if d[v]==c}
        assert all(d[v]<18 for v in trunk-{(16,-4),(14,4)})
        assert layer(18)=={(16,-4),(14,4)} and layer(20)==prior|inc(s,0,h)
        assert max(d.values())==37 and len(layer(37))==130
        assert len(layer(37)-U)==h
        print('side',s,'upper',h,len(layer(37)&U),'old, new',sorted(layer(37)-U))
