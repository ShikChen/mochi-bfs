"""Build the boundary conditions of the four tiles in one arm."""
from certify import *
def words(A,k):
    def walk(x,s):
        if x==1:
            yield s
            return
        for digit,t in enumerate(A.arcs[x]):
            if t:yield from walk(t,s+str(digit))
    if k in A.roots:yield from walk(A.roots[k],'')

def store_digits(s):
    return sum([0,1,2,9,10][int(c)]<<(4*i)for i,c in enumerate(s))

def grid(ix):
    g,pos=data(*keys[ix])
    h,w=g[:2];x=4+h*w
    dom={pos(i,j):g[4+j*h+i] for i in range(h) for j in range(w)}
    flags={pos(i,j,1):g[x+j*(h+1)+i] for i in range(h+1)for j in range(w+1)}
    return dom,flags

def left(ix,m,threshold):
    # Increasing y, within each row start at largest x.
    g,pos=data(*keys[ix])
    h,w=g[:2]
    order=sorted(range(w),key=lambda j:pos(0,j)[1])
    raw=[h+1,w,threshold,4]
    x=4+h*w
    for t,j in enumerate(order):
        raw.extend(g[4+j*h:4+(j+1)*h][::-1]+[7 if t>=w-m else 1])
    for j in range(w+1):
        u=j if order[0]==0 else w-j
        raw.extend(g[x+u*(h+1):x+(u+1)*(h+1)][::-1]+[-1])
    if ix==1:
        assert (h,w)==(8,11)
        out=[h+2,w,threshold,4]
        for t,j in enumerate(order):
            assert pos(0,j)[1]==-10+2*t
            v=4+t*(h+1)
            out.extend([7 if t<9 else 1]+raw[v:v+h+1])
        for j in range(w+1):
            v=4+w*(h+1)+j*(h+2)
            out.extend([0]+raw[v:v+h+2])
        raw=out
    return raw+[31]*w

def price(A,leaf,m):
    # Relative to cap(leaf)-4. For words not obtained at that threshold+1
    # assume a zero premium even if the word is impossible.
    offer={}
    for k in sorted(A.roots):
        for s in words(A,k):
            assert not s[m:].strip('0')
            for seq in product(*[[u for u,v in compatible if v==int(c)]for c in s[:m]]):
                offer[seq]=k-caps[leaf]+4
    cost=[None]
    ids={}
    def rec(seq):
        if len(seq)==m:return 0,offer.get(seq,0)
        arcs=tuple(rec(seq+(v,))for v in range(5))
        bonus=min(v for i,v in arcs)
        shape=tuple((i,v-bonus)for i,v in arcs)
        if shape not in ids:
            ids[shape]=len(cost)
            cost.append(shape)
        return ids[shape],bonus
    root,start=rec(())
    assert start==0 and root==len(cost)-1
    return [m,root]+[x for row in cost[1:] for arc in row for x in arc]

def turn(ix,leaf,A):
    # Decreasing y, increasing x. Last row is the D edge.
    g,pos=data(*keys[ix]);h,w=g[:2]
    m=4+leaf
    cutoff={12:53,17:57}[ix]
    order=sorted(range(w),key=lambda j:-pos(0,j)[1])
    out=[h+1,w,cutoff+4,5]
    for t,j in enumerate(order):
        out.extend([7 if t<m else 1]+g[4+j*h:4+(j+1)*h])
    out+=[1]+[3 if leaf or i else 1 for i in range(h)]
    x=4+h*w
    for j in range(w+1):
        u=j if order[0]==0 else w-j
        out.extend([0]+g[x+u*(h+1):x+(u+1)*(h+1)])
    return out+[31]*(h+1)+price(A,leaf,m)

def door(A,ix):
    # A wins k-4 above the first tile's baseline. Charge relative to
    # the next lower score than the second tile's retained cutoff.
    m={12:8,17:9}[ix]
    base={12:52,17:56}[ix]
    out={}
    for k in A.roots:
        for s in words(A,k):
            assert not s[m:].strip('0') and set(s)<=set('013')
            q=store_digits(s[:m])
            out[q]=max(out.get(q,0),k-4-base)
    for z in product([0,9],repeat=m):
        # Below cutoff, all active D sites get a predecessor for free.
        q=sum(v<<(4*i)for i,v in enumerate(z))
        out.setdefault(q,0)
    return out

def relay(ix,second,B):
    offset={12:2,17:3}[second]
    start=door(B,second)
    return left(ix,7,64+offset)+[len(start)]+[x for item in start.items()for x in item]

def supplies(C,offset):
    # Common seven-site L edge, convert to increasing y.
    init=[]
    for k in C.roots:
        for s in words(C,k):
            assert len(s)==7 and '4' not in s
            init.append((store_digits(s[::-1]),k-offset-66))
    # Last-column domains of both neighboring tiles exclude label 3.
    # Thus a shared 2 must be supplied by tile 7 itself.
    for t in product([0,9,2],repeat=7):
        init.append((sum(v<<(4*i)for i,v in enumerate(t)),-3))
    return init

def pocket_raw(init):
    dom,f=grid(7)
    raw=[7,5,len(init)]+[z for pair in init for z in pair]
    for x in range(2,11,2):
        assert dom[x,0]==1
        raw.extend(dom[x,y] for y in range(2,15,2))
        raw.extend(f[x-1,y] for y in range(1,16,2))
    return raw

def pack(scores):
    # Use the maximum score below each prefix as a potential. All future
    # increments are nonpositive and can safely be dropped in upper bounds.
    nodes=[None]
    ids={}
    def rec(r,depth):
        if not depth:return 0,r[0]
        groups={}
        for k,v in r.items():groups.setdefault(k%16,{})[k//16]=v
        arcs={d:rec(v,depth-1)for d,v in groups.items()}
        mx=max(v for i,v in arcs.values())
        shape=tuple((d,i,v-mx)for d,(i,v)in sorted(arcs.items()))
        if shape not in ids:
            ids[shape]=len(nodes)
            nodes.append(shape)
        return ids[shape],mx
    assert all(k%256==0 for k in scores)
    root,mx=rec({k//256:v for k,v in scores.items()},5)
    assert root==len(nodes)-1
    return [root,mx]+[v for row in nodes[1:]for v in [len(row),*(x for edge in row for x in edge)]]

def fold(t,cost,masks):
    g=instance(7,t,masks[:13])
    h,w=g[:2]
    x=4+h*w
    assert (h,w)==(10,13)
    # Remove the interiors and scores already handled by the pocket.
    for j in range(6,w):
        for i in range(4):g[4+j*h+i]=1
    for j in range(6,w+1):
        for i in range(5):g[x+j*(h+1)+i]=0
    assert len(masks)==14
    a=[10,14,t,4]+[1,1]+[3]*8+g[4:x]+[0]*10+[-1]+g[x:-13]+masks[::-1]
    return a+cost
