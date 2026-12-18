"""Check the sharp 2/3 example, deletions and H trees with standalone BFS.
Python 3.9+. Run with assertions enabled. No third-party dependencies.
"""
from collections import deque,Counter
from itertools import combinations,product

if not __debug__:
    raise RuntimeError('Assertions must be enabled')

# Each chain goes from label 1 to 17 in the rotated coordinates.
L = [(0,0),(0,1),(0,2),(1,3),(2,4),(3,4),(4,4),(5,3),(4,2),(3,2),
     (3,1),(3,0),(3,-1),(3,-2),(2,-3),(1,-4),(0,-5)]
R = [(2,0),(1,-1),(1,-2),(0,-3),(-1,-3),(-2,-2),(-2,-1),(-3,-1),
     (-4,-2),(-4,-3),(-4,-4),(-4,-5),(-4,-6),(-3,-6),(-2,-6),(-1,-6),(0,-5)]
L, R = [[(10+i+j,6+i-j) for i,j in line] for line in (L,R)]
H, W = 19,13
S = L[-1]
centers = {x:k for line in (L,R) for k,x in enumerate(line,1)}
A, B, C, J, K = (9,5),(9,7),(12,6),(8,6),(13,7)
a, b, c = (9,4),(8,7),(13,6)
goals = {a,b,c}

def adj(p):
    i,j = p
    return {(i-1,j),(i+1,j),(i,j-1),(i,j+1)}

def bfs(cells,s):
    dist = {s:0}
    q = deque([s])
    while q:
        p = q.popleft()
        for v in adj(p) & cells:
            if v not in dist:
                dist[v] = dist[p]+1
                q.append(v)
    return dist

def subsets(X):
    for k in range(len(X)+1):
        for t in combinations(sorted(X),k):
            yield set(t)

def draw(H,W,board,chosen=()):
    return '\n'.join(''.join('S' if (i,j)==S else 'O' if (i,j) in chosen else
                '#' if (i,j) in board else '.' for j in range(W)) for i in range(H))

def model(H,W,h):
    # Odd D. Enumerate only faces within one further step of the centers' faces.
    def inside(x):
        return 0<=x[0]<H and 0<=x[1]<W
    assert all(inside(p) for p in h)
    near = {f for p in h for f in adj(p) if inside(f)}
    Lf = {f:{h[p] for p in adj(f) if p in h} for f in near}
    max_k = max(h.values())
    opts = {p:{f for f in adj(p) if Lf.get(f)=={k,k+1}}
            for p,k in h.items() if k<max_k}
    clean = {f for f in near if Lf[f]=={1}}
    Z = {v for f in clean for v in adj(f) if v not in h and inside(v)}
    gives = {z:{t for t in adj(z) if inside(t) and t not in near} for z in Z}
    gives = {z:t for z,t in gives.items() if t}
    return opts,clean,gives,Lf

def allowed(opts,Z):
    return all(any(adj(f).isdisjoint(Z) for f in options) for options in opts.values())

def covers(gives,Z):
    return {t for z in Z for t in gives[z]}

def constraints(opts,gives):
    blocks = set()
    for options in opts.values():
        assert 1<=len(options)<=3
        Bf = [adj(f).intersection(gives) for f in sorted(options)]
        for take in product(*Bf):
            blocks.add(frozenset(take))
    return {s for s in blocks if all(frozenset(t) not in blocks for t in subsets(s) if t!=s)}

def realize(s,D,h,Z,m):
    opts,clean,gives,_ = m
    assert Z<=gives.keys() and allowed(opts,Z)
    lab = {p:2*k+1 for p,k in h.items()}
    for p,fs in opts.items():
        lab[min(f for f in fs if adj(f).isdisjoint(Z))] = lab[p]+1
    for v in Z:
        lab[v] = 1
        lab[min(adj(v)&clean)] = 2
    target = covers(gives,Z)
    lab.update({t:0 for t in target})
    cells = set(lab)
    d = bfs(cells,s)
    assert d == {p:D-t for p,t in lab.items()}
    # Test that every retained cell lies on some shortest route to a goal.
    paths = target.copy()
    for t in sorted(lab,key=lab.get):
        if t in paths:
            paths.update(q for q in adj(t) if lab.get(q)==lab[t]+1)
    return cells,target,paths

def previous():
    pairs = [[(0,0),(1,0)],[(0,1),(1,-1)],[(0,2),(2,-2)],
             [(1,3),(3,-1)],[(2,3),(3,0)],[(3,3),(3,1)],[(3,2)]]
    h={(4+i+j,4+i-j):k for k,row in enumerate(pairs,1) for i,j in row}
    m=model(12,11,h)
    z={(3,3),(2,4),(7,5)}
    _,t,_=realize((9,5),15,h,z,m)
    assert t==covers(m[2],set(m[2])) and len(t)==5
    print('Previous example',sorted(z),'achieves all',len(t),'goals')

def base():
    assert S==R[-1]==(5,11) and len(centers)==33
    m = model(H,W,centers)
    opts,_,gives,Lf = m
    assert gives=={A:{a}, B:{b}, J:{b}, C:{c}, K:{c}}
    assert all(any(Lf.get(f)=={1} if k==1 else Lf.get(f)=={k-1,k}
                   for f in adj(p)) for p,k in centers.items())
    bans = constraints(opts,gives)
    assert bans=={frozenset({J}),frozenset({K}),frozenset({A,B,C})}
    print('Base',H,W,'source',S,'D',35,'positive centers',len(centers))
    print('Candidates and goals',[(z,sorted(gives[z])) for z in sorted(gives)])
    print('Minimal conflicts',sorted(sorted(s) for s in bans))
    counts = Counter()
    for Z in subsets(gives):
        full = allowed(opts,Z)
        pair = all(allowed(opts,Q) for Q in subsets(Z) if len(Q)<=2)
        assert full == (not any(T<=Z for T in bans))
        assert pair == (not any(T<=Z and len(T)<=2 for T in bans))
        n = len(covers(gives,Z))
        if pair:
            counts['pair',n]+=1
            # Check the color bound goal by goal, even for unequal rewards.
            votes = Counter()
            for t in range(3):
                kept = {v for v in Z if sum(v)%3!=t}
                assert allowed(opts,kept)
                votes.update(covers(gives,kept))
            assert all(votes[u]>=2 for u in covers(gives,Z))
        if full:
            counts['exact',n]+=1
            cells,tgt,paths = realize(S,35,centers,Z,m)
            if n==2:
                print('Selected',sorted(Z),'goals',sorted(tgt),'all on routes',paths==cells)
                if Z=={B,C}:
                    assert paths==cells
                    print(draw(H,W,cells,tgt))
    print('Counts for 0,1,2,3 goals',[(x,[counts[x,n] for n in range(4)]) for x in ('pair','exact')])
    assert [counts['pair',n] for n in range(4)]==[1,3,3,1]
    assert [counts['exact',n] for n in range(4)]==[1,3,3,0]

def deletion():
    # Enumerate all subsets admitting an upward path. No downward test is used.
    # At each height, even the empty set of sites is considered.
    tested,valid,pair_hits,exact_hits = 0,0,0,0
    def visit(h,k):
        nonlocal tested,valid,pair_hits,exact_hits
        if k>0:
            candidates = {p for p in centers if centers[p]==k and
                       any(ell==k+1 and adj(p)&adj(q) for q,ell in h.items())}
            for group in subsets(candidates):
                child = h.copy()
                child.update({p:k for p in group})
                visit(child,k-1)
            return
        tested += 1
        opts,_,gives,_ = model(H,W,h)
        if not allowed(opts,set()):
            return
        valid += 1
        # One witness mark per prescribed goal suffices by downward closure.
        pair = exact = False
        for markers in product(*[sorted(v for v in gives if f in gives[v]) for f in sorted(goals)]):
            Z = set(markers)
            if all(allowed(opts,T) for T in subsets(Z) if len(T)<=2):
                pair = True
                assert h==centers and Z=={A,B,C}
                exact |= allowed(opts,Z)
        pair_hits += pair
        exact_hits += exact
    visit({S:17},16)
    assert (pair_hits,exact_hits)==(1,0)
    print('Deletion: subsets after adjacency test',tested,'legal returns',valid,
          'all 3 prescribed goals in pair model',pair_hits,'exact',exact_hits)

def tree(n):
    size = 32*n
    # Generate every grid vertex of the connecting tree before placing the modules.
    net = set()
    ports = {}
    def build(y,x,u,sign=1):
        net.add((y,x))
        if u==1:
            ports[y,x]=sign
            return
        d = 8*u
        for s in (-1,1):
            v = y+d*s
            for i in range(1,d+1):
                net.add((y+i*s,x))
            for t in (-1,1):
                for j in range(1,d+1):
                    net.add((v,x+j*t))
                build(v,x+d*t,u//2,-t)
    root = size//2,size//2
    build(*root,n)
    depth = bfs(net,root)
    length = 32*(n-1)
    assert len(ports)==n*n and {depth[v] for v in ports}=={length}
    assert len(net)==len(depth) and sum(len(adj(p)&net) for p in net)==2*(len(net)-1)
    D = length+35
    h = {p:(D-1-t)//2 for p,t in depth.items() if t%2==0}
    expected,marks,all3,bans = {},set(),set(),set()
    for (y,x),sign in ports.items():
        def at(p):
            return (y+p[0]-S[0],x+sign*(p[1]-S[1]))
        add = {at(p):k for p,k in centers.items()}
        assert set(add).intersection(h)=={(y,x)} and h[y,x]==17
        h.update(add)
        for p,tgt in [(A,a),(B,b),(J,b),(C,c),(K,c)]:
            expected[at(p)]={at(tgt)}
        bans.update(frozenset(map(at,Q)) for Q in ({J},{K},{A,B,C}))
        marks.update(map(at,(B,C)))
        all3.update(map(at,(A,B,C)))
    m = model(size,size,h)
    opts,_,gives,Lf = m
    assert all(any(Lf.get(f)=={1} if k==1 else Lf.get(f)=={k-1,k}
                   for f in adj(p)) for p,k in h.items())
    assert gives==expected
    assert constraints(opts,gives)==bans
    assert len(covers(gives,all3))==3*n*n
    cells,tgt,paths = realize(root,D,h,marks,m)
    assert len(tgt)==2*n*n and paths==cells
    print('H-tree',size,'x',size,'copies',n*n,'D',D,'pair',3*n*n,
          'BFS',len(tgt),'cells on paths',len(paths))

if __name__=='__main__':
    previous()
    base()
    deletion()
    for side in (1,2,4,8,16):
        tree(side)
    print('Verified.')
