"""Independent sparse check of the routing in the square construction.
A, B are the half spans of one module, m*B is the side of the square minus 1.
The full interior of each module is represented by its entry and two successors.
"""
from collections import deque
from fractions import Fraction
from itertools import product
import sys
from pathlib import Path
import lzma

def plan(a,b,m):
    assert a%64==b%64==0 and b>=768 and a>=128 and m>=4
    L=m*b
    G=320*(m+1)
    p,q=2*a+G,2*b+G
    n=L//p+1
    rows={}
    for i in range(-n,n+1):
        end=(L-abs(i*p)-p//2)//q
        if end>0:rows[i*p-a]=end
    assert rows
    first=min(rows)-G//2
    length=max(u-first+j*q+q//2-8 for u,h in rows.items() for j in range(h))+64
    return L,G,p,q,rows,first,length

def bumps(b,m,z):
    assert z%4==0 and 64<=z<=3*m*b+64
    upper=256*(m+1)-8
    slots=b//64-1
    assert slots*upper>=3*m*b+64
    while z:
        t=min(z,upper)
        if 0<z-t<24:t=z-24
        d=t//2+4
        assert 16<=d<=128*(m+1) and d%2==0
        yield d
        z-=t

def waypoints(u,j,sign,first,length,b,q,G,m):
    # List contains only bends, together with a start and an end.
    w=u-G//2+(32 if sign==1 else 64)
    J=j*q+q//2
    r=J-b//2
    x=u-G//2+96
    path=[(first,0),(w,0),(w,r),(x,r)]
    extra=length-(u-first+J-8)
    for k,d in enumerate(bumps(b,m,extra)):
        y=r+16+k*32
        assert y+32<=J and x+d<=u-16
        path.extend([(x,y),(x+d,y),(x+d,y+16),(x,y+16)])
    path.extend([(x,J),(u,J)])
    return [(v,sign*y) for v,y in path]

def unit(v):return (v>0)-(v<0)
def turn_plan(path):
    """Expand each rectilinear bend into two diagonal steps.
    For straight continuations choose the zigzag side opposite any branch.
    Each coarse T has at most one perpendicular branch.
    """
    signs={}
    for (u,v),(x,y),(s,t) in zip(path,path[1:],path[2:]):
        du,dv=unit(x-u),unit(y-v)
        ex,ey=unit(s-x),unit(t-y)
        assert du*ex+dv*ey==0
        for j in [-1,1]:
            signs[x+j*du,y+j*dv]=(-ex,-ey)
    return signs

def fine(path,signs):
    yield path[0]
    for i,((u,v),(x,y)) in enumerate(zip(path,path[1:])):
        du,dv=unit(x-u),unit(y-v)
        n=abs(x-u)+abs(y-v)
        assert abs(du)+abs(dv)==1 and n>=16 and n%2==0
        if i:
            h,k=path[i-1]
            yield u-unit(u-h)+du,v-unit(v-k)+dv
            yield u+2*du,v+2*dv
        for j in range(3 if i else 1,n+1 if i==len(path)-2 else n-1):
            a,b=u+j*du,v+j*dv
            if j%2:
                dx,dy=signs.get((a,b),(abs(dv),abs(du)))
                a+=dx;b+=dy
            yield a,b

def check(a,b,m,stream=False):
    L,G,p,q,rows,first,length=plan(a,b,m)
    routes={}
    signs={}
    for u,h in rows.items():
        for j,sign in product(range(h),[1,-1]):
            path=waypoints(u,j,sign,first,length,b,q,G,m)
            routes[path[-1]]=path
            for pt,sg in turn_plan(path).items():
                assert signs.setdefault(pt,sg)==sg
    nodes={}
    for end,path in routes.items():
        for k,pt in enumerate(fine(path,signs)):
            assert nodes.setdefault(pt,k)==k
        assert k==length and pt==end
    # Test with an artificial continuation at the entry of every module.
    for u,v in routes:
        nodes[u+1,v-1]=length+1
        nodes[u+2,v]=length+2
    for (x,y),k in nodes.items():
        assert abs(x)+abs(y)<=L and (x+y)%2==0
        if k<length:
            # No route touches a module other than at its intended entry.
            i=(x+p//2)//p
            U=i*p-a
            z=abs(y)//q
            if z<rows.get(U,0):
                J=(z*q+q//2)*(1 if y>=0 else -1)
                if abs(y-J)<=b+1:
                    assert not (U<=x<=U+2*a)
                    if x==U-1:assert abs(y-J)==1 and k==length-1
        for dx,dy in product([1,-1],repeat=2):
            t=nodes.get((x+dx,y+dy))
            if t is not None:assert abs(t-k)==1
    # Independent BFS with the four original moves in rotated coordinates.
    start=(first,0)
    q0=deque([start]);dist={start:0}
    while q0:
        x,y=q0.popleft()
        for u,v in [(x+1,y-1),(x+1,y+1),(x-1,y-1),(x-1,y+1)]:
            if (u,v) in nodes and (u,v) not in dist:
                dist[u,v]=dist[x,y]+1;q0.append((u,v))
    assert dist==nodes
    if stream:
        print(L,first,length,len(routes),sum(k<length for k in nodes.values()))
        for u,v in routes:print(u,v)
        for (u,v),k in nodes.items():
            if k<length:print(u,v)
        return
    print('m',m,'side',L+1,'modules',len(routes),'entry distance',length,'checked cells',len(nodes))

def finite(a,b,t,m):
    # No large board is stored. After 4 log2(m) joins, both spans scale by m^2.
    assert m>=4 and not m&(m-1)
    a*=m*m;b*=m*m;t*=m**4
    G=320*(m+1)
    L=m*b
    p,q=2*a+G,2*b+G
    assert L>p+q
    f=Fraction(2*(L-p-q)**2*t,p*q*(L+1)**2)
    print('m',m,'side',L+1,'guarantee',f,f'{float(f):.12%}')
    assert 5*f>1

if __name__=='__main__':
    if not __debug__:sys.exit('Keep assert checks enabled.')
    if sys.argv[1:2]==['tile']:
        assert len(sys.argv)==3 and sys.argv[2] in ['seed','small']
        sys.stdout.buffer.write(lzma.decompress(Path(__file__).with_name(sys.argv[2]+'.xz').read_bytes()))
    elif sys.argv[1:2]==['square']:
        assert int(sys.argv[2]) in (6,8,12,16)
        check(1152,1536,int(sys.argv[2]),True)
    else:
        for m in (6,8,12,16):check(1152,1536,m)
        finite(1152,1536,709372,4096)
