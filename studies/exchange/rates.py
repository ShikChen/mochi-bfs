"""Certificates for slopes 1/3 and 1/5. See README.md for the counting argument."""
from boards import *
special={4:(2,6),7:(3,9),8:(3,6),15:(3,9),16:(2,6)}
prices={}
for line in Path('prices.txt').read_text().splitlines():
    tag,a,x,y,p3,p5=line.split()
    assert tag in ('p','q')
    key=(tag,int(a),int(x),int(y))
    assert key not in prices
    prices[key]=(int(p3),int(p5))
    assert 0<=int(p3)<=12 and 0<=int(p5)<=15
P={k[1:]:v for k,v in prices.items() if k[0]=='p'}
Q={k[1:]:v for k,v in prices.items() if k[0]=='q'}
assert P[15,21,-5]==(0,5) and P[15,21,-3]==(4,4)
assert Q[15,19,-7][1]>=9
def allowed(a,b):return all(x<=y for x,y in zip(P[a],Q[b]))
def shift(a,b):return a==(15,21,-5) and b==(15,19,-9)
def schedules(n,slope,exposed,outer,border,offset=False,pure=False):
    assert slope in (3,5)
    index=int(slope==5)
    den,bonus=(12,4) if slope==3 else (15,3)
    out={(x,y):den-v[index] for (a,x,y),v in P.items() if a==n}
    inc={(x,y):v[index]+bonus*int((x,y)in old(n))for (a,x,y),v in Q.items() if a==n}
    for a,x,y in border:
        if a==n:inc.setdefault((x,y),bonus)
    if pure:
        assert slope==3
        out={};inc={}
    if offset:
        assert n==15 and not exposed and slope==5 and not pure
        out[21,-5]=den
        out[21,-3]=den-9
    g=h=0
    if exposed:
        g,h=special[n]
        out.update({p:den for p in outer[n]})
    bound=den*g-bonus*h
    return out,inc,den,bonus,bound

def audit(binary,outer,border,mirror):
    result=[]
    for slope,pure in [(3,False),(3,True),(5,False)]:
        states=peak=rows=0
        for n in seeds:
            modes=[(False,False)]
            if n in special:modes.append((True,False))
            if n==15 and slope==5:modes.append((False,True))
            for exposed,offset in modes:
                out,inc,d,b,more=schedules(n,slope,exposed,outer,border,offset,pure)
                payload,pts=grid(n,out,inc,d,b,mirror,pure)
                payload[2]+=more
                target=payload[2]+1
                (p,t,_),tab=run(binary,payload)
                peak=max(peak,p);states+=t;rows+=1
                assert tab and max(s for s,m in tab.values())==target,(n,slope,exposed,offset,tab)
                if pure:
                    assert all(s==target for s,m in tab.values())
                    gs=sorted(i-len(old(n))for i in tab)
                    want={4:[0,2],7:[0,2,3],8:[3],15:[0,3],16:[0,2]}
                    assert gs==(want[n]if exposed else[0]),(n,exposed,gs)
                    if exposed:print('  Exposed',n,'possible excess at equality',gs)
                    result.append(gs)
                else:
                    assert list(tab)==[0]
                    mask=tab[0][1][0]
                    sends={pt for j,pt in enumerate(pts)if mask>>j&1}
                    if slope==3:assert sends<=(outer[n]if exposed else set()),(n,exposed,sends)
                    result.append((target,sorted(sends)))
        print('slope 1/'+str(slope),'isolated' if pure else 'priced','tables',rows,'frontier sum',states,'peak',peak,flush=True)
    return result
