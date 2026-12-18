"""Optional heuristic search. The upper bounds do not rely on its pruning."""
from pathlib import Path
from fractions import Fraction
from collections import defaultdict
from check import basic, rules


def best(f):
    winner = (Fraction(0), None)
    for w, b, c, d in f:
        if b != c:
            continue
        total = 0
        for m in range(8):
            value = f.get((w-2*(m & 1), b-(m & 2), b-2*(m >> 2), d))
            if not value:
                break
            total += value
        else:
            winner = max(winner, (Fraction(total, 8*w*b), (w, b, d)))
    return winner


def pressure(v,r):
    w,b,c,d=v
    return (w+1)*(b+c+2)//2*r.numerator


def walk(top,rad=36):
    layers=[]
    data={}
    f={}
    tiles = Path('tiles.txt').read_text().splitlines()
    for index in [2,3,7,5,1,4,6,8]:
        line = tiles[index-1]
        x=line.split()
        if len(x)==4:
            m=basic(*map(int,x[:3]),x[3])
            f[m[:4]]=m.last
            data[m[:4]]=line
    layers.append(data)
    rho=Fraction(17394737,85832112)
    for k in range(1,top+1):
        pairs=defaultdict(list)
        for key,n in f.items():
            w,b,c,d=key
            pairs[b,c,d].append((key,n))
        g={}; choice={}
        for l,n in f.items():
            x,b,c,d=l
            s=b+2;w=s+c
            for gap,diff in sorted(rules):
                t=s-gap
                h=max(s+d,t+d-diff)-2
                for r,num in pairs.get((t,w-t,d-diff),()):
                    key=w,x,r[0],h
                    if n+num>g.get(key,0):
                        g[key]=n+num
                        choice[key]=(l,r)
        layers.append(choice)
        a,p=best(g)
        if a>rho: rho=a
        val={v:pressure(v,rho)-n*rho.denominator for v,n in g.items()}
        low=min(val.values())
        f={v:n for v,n in g.items() if val[v]<=low+rad*rho.numerator}
        print(k,len(g),len(f),round(low/rho.numerator,4),p,a,'%.16f'%float(a),flush=True)
        if a==rho: record=(k,p)
    k,(w,b,d)=record
    stack=[]; ids={}
    def emit(k,node):
        if (k,node) in ids:return ids[k,node]
        code=layers[k][node]
        if k:code=' '.join(str(emit(k-1,z)) for z in code)
        ids[k,node]=len(stack)
        stack.append(code)
        return len(stack)-1
    roots=[emit(k,(w-2*(m & 1), b-(m & 2), b-2*(m >> 2), d)) for m in range(8)]
    Path(f"candidate{top}.txt").write_text(f"{w} {b} {len(stack)}\n"+' '.join(map(str,roots))+'\n'+'\n'.join(stack)+'\n')
    print('best',k,rho,flush=True)
if __name__=='__main__':
    for depth in [13,96]:
        walk(depth)
        assert Path(f'candidate{depth}.txt').read_bytes()==Path('short.txt' if depth==13 else 'eight96.txt').read_bytes()
