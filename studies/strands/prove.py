from certify import *
from arcs import *
import sys
def turn(ix,cutoff,side='U'):
 g,pos=data(*keys[ix]);h,w=g[:2]
 order=sorted(range(w),key=lambda j:pos(0,j)[1],reverse=side=='D')
 out=[h+1,w,cutoff,4]
 for t,j in enumerate(order):
    out.extend([1]+g[4+j*h:4+(j+1)*h])
 out+=[1]+[3]*h
 x=4+h*w
 for j in range(w+1):
    u=j if order[0]==0 else w-j
    out.extend([0]+g[x+u*(h+1):x+(u+1)*(h+1)])
 return out+[31]*(h+1)+[1,1]+[0]*10

def side(exe,ix,target,donor):
    n=len(coordinates(ix))
    g=instance(ix,target,([9] if donor else [11])*n)
    h,w=g[:2]
    if h==11:g[3]=5
    for j in range(w):g[3+h*(j+1)]=3
    return Words(exe,g)
def extract(A,side,ix):
    # Only words with at most two gates are needed.
    pos=coordinates(ix) if side=='R' else list(range(A.w*2-2,-1,-2))
    assert A.w==len(pos)
    def records(x,i,M):
        if x==1:
            assert i==len(pos)
            yield M
            return
        for digit,to in enumerate(A.arcs[x]):
            if not to:continue
            assert digit in (0,1,3)
            if digit and len(M)==2:continue
            yield from records(to,i+1,M+[(pos[i],digit)] if digit else M)
    d={}
    for score,t in sorted(A.roots.items()):
        for rec in records(t,0,[]):
            S=tuple(p for p,v in rec)
            if side=='U':assert 0 not in S
            sup=tuple(p for p,v in rec if v==3)
            d[S,sup]=score
    return d
def supplement(exe,i,floor,P,Q):
    Y=coordinates(i)
    masks=[1+8*(j in P)+2*(j in Q) for j in Y]
    g=instance(i,floor,masks)
    h,w=g[:2]
    if h==11:g[3]=5
    for j in range(w):
        g[3+h*(j+1)]=1 if masks[-j-1]==1 else 3
    A=Words(exe,g)
    T=extract(A,'R',i)
    bounds={(p,q):T.get((tuple(sorted((p,q),reverse=True)),(p,)),floor-1)
              for p in P for q in Q if p!=q}
    print('Mixed',i,floor,len(bounds),max(bounds.values()),A.stats,flush=True)
    return bounds

def tally(tables):
    print('Checking all shifts',flush=True)
    from totals import checktables
    checktables(tables)
def run():
    with tempfile.TemporaryDirectory() as tmp:
        exe={}
        for f in ['big','turn']:
            exe[f]=Path(tmp).resolve()/f
            subprocess.run(['g++','-std=c++17','-O3','-march=native',f+'.cpp','-o',exe[f]],check=True)
        D={}
        for i in [0,1,3,10,11,22,25]:
            A=Words(exe['turn'],turn(i,caps[i]-3))
            D['U',i]=extract(A,'U',i)
            print('U',i,len(D['U',i]),A.count,A.stats,flush=True)
        for i in [2,4,5,8,12,13,14,15,16,17,20,24,26,27,28]:
            high=side(exe['big'],i,caps[i]+(2 if i in (20,24) else 1),False)
            low=side(exe['big'],i,caps[i]-3,True)
            assert max(low.roots)==caps[i]
            Z=extract(low,'R',i)
            assert all(s==t for s,t in Z)
            Z.update(extract(high,'R',i))
            D['R',i]=Z
            print('R',i,len(Z),high.count,low.count,high.stats,low.stats,flush=True)
        for i in (4,5,14,15,17):
            D['mix',i]=supplement(exe['big'],i,caps[i],[-6,-8],[6,8,10,12])
        D['mix',24]=supplement(exe['big'],24,77,[-6,-4,-2],[-12,-10,-8,-6,-4,-2,0,2,6,8,10])
        return D
if __name__=='__main__':
    D=run()
    tally(D)
