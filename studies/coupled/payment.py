"""Signed seam deductions. A unit is one quarter of a target."""
def price(n,entry_edge,code):
    if not entry_edge:return 5
    if code==12 and n in (1,8):return 7
    if code==17 and n==6:return 7
    if code in (21,22) and n in (6,9):return 4
    return 5

def terms(code,lam,two):
    # Empty, maximum 1 without grant, maximum >=2, maximum 1 with grant.
    if code in (0,1,2):return [0,0,0,4 if two and code else 0]
    if code==3:return [0,-4,0,-4]  # candidate inside the leaf
    if code==4:return [4,0,4,0]
    if code==8:return [1,-1,1,-1]
    if code==12:return [0,0,4-lam,0]
    if code==17:return [0,0,0,lam]
    assert code in (21,22)
    return [0,0,4-lam,lam]

def bonus(n,i,j,H,W,x):
    if x in (12,17) and not i and n in (4,7,10) and 0<j<W:return 2
    if x in (21,22) and i==H:return 1
    return 0
def rates(code,lam,two,p):
    cost=[2*t for t in terms(code,lam,two)]
    cost[0]+=p
    cost[1]-=p
    if code==12:cost[3]-=p # unreachable, no outside predecessor
    return cost
def fee(code,lam,two,p,isolated):
    cost=rates(code,lam,two,p)
    offset=max(cost)
    extra=0 if code==3 else code%4
    return offset,[extra]+[offset-x for x in cost]+[4 if isolated else 0]
def check_pair(a,b):
    ca,pa,x=a
    cb,pb,y=b
    assert x==y
    if ca==8:
        assert cb==8
    else:
        assert sorted([ca,cb])==[12,17] or ca in (21,22)and cb in (21,22)
        assert pa==pb and 2*pa>=8+x
    for i,j in ((i,j)for i in range(4) for j in range(4)):
        if i==3 and (ca%4==0 or j!=2):continue
        if j==3 and (cb%4==0 or i!=2):continue
        loss=rates(ca,pa,True,x)[i]+rates(cb,pb,True,y)[j]
        assert loss<=8
        if max(i,j)==1:assert loss<=0
        if i==j==1:assert loss==(-4 if ca==8 else -2*x)
        # Either orientation of a second face hit by an isolated grant.
        if ca in (17,21,22) and j==2 and i!=3:assert loss<=0
        if cb in (17,21,22) and i==2 and j!=3:assert loss<=0
