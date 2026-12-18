"""Verify the formulas by explicit examples in ordinary coordinates."""
from rules import *
from base64 import b64decode
special=json.loads(Path('extra.json').read_text())
def decode(x):
    z=int.from_bytes(b64decode(x),'little')
    return {v for i,v in enumerate([p for row in coords()for p in row]) if z>>i&1}
@lru_cache(None)
def plans(s,a):
    p,x=listing(s,a)
    yielders={}
    values=special[s*12+a]
    assert len(values)==len(x)
    for m,t in zip(sorted(x),values):
        _,j,n,z,w,u=x[m]
        board=decode(t)
        assert all(v[1]*(2*s-1)>0 for v in board)
        yielders[m]=(board,j,n,z,w,u)
    return p,yielders
def singles(s,a):
    p,x=plans(s,a)
    b={}
    for m,(z,*_)in p.items():
        for t in cells(m&old):
            assert t in z
            b[m^bit[t]]=(m,t)
    assert not x.keys()&b.keys()
    return b
def twice(s,i,j):
    p=read(['left.txt','right.txt'][s])
    k=getk(bfs(p))
    k.update(dict.fromkeys(added(i,j),9))
    return make(k)
def escape():
    src=[(5,-13),(3,13)]
    other=[(5,-9),(3,9)]
    sets=[t for p,t in family().values()]
    for s in [0,1]:
        assert all({src[s],other[s]}-t for t in sets)
        for i,j in product(range(12),repeat=2):
            p=twice(s,i,j);ds=bfs(p);ext=added(i,j)
            layer=lambda k:{v for v in ds if ds[v]==k}
            e=layer(37)
            assert layer(18)=={(16,-4),(14,4)} and layer(20)==prior|ext and max(ds.values())==37
            assert all(ds[v]<18 for v in trunk-layer(18))
            assert e<=U and len(e)==129-len(excluded(ext)) and {src[s],other[s]}<=e
            assert min(len(e-t)for t in sets)==1
            r=16-2*s
            col={(r-x,(2*s-1)*11)for x in (9,11,13)}
            assert any(e==(t-excluded(ext)-col)|{src[s],other[s]}for t in sets)
    print('Checked both two-loss examples for all 144 patterns')
def templates():
    for s in range(2):
        for e in range(2):
            for a in range(12):
                m,x=plans(s,a)
                for k,values in (x if e else m).items():
                    yield s,e,a,k,values[0]
                if e:
                    for k,(v,t)in singles(s,a).items():yield s,e,a,k,m[v][0]-{t}
def stream():
    def encode(seq):return ' '.join(str(z)for t in sorted(seq)for z in t)
    def send(p):return str(len(p))+' '+encode(p)
    print(send(trunk-{(14,4),(16,-4)}))
    print(send({(14,4),(16,-4)}))
    print(send(line))
    for s,e,a,k,board in templates():
        t=cells(k)
        chosen=inc(s,0,pairs[a][0])|inc(s,1,pairs[a][1])|{(16-2*s,(2*s-1)*6)}
        assert k in allowed(s,a)[e]and all(z[1]*(2*s-1)>0 for z in board)
        print(s,e,a,send(chosen),send(board),send(t))
if __name__=='__main__':
    import sys
    if len(sys.argv)>1:stream()
    else:escape()
