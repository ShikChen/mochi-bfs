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

def fee(code,lam,two):
    cost=terms(code,lam,two)
    offset=max(cost)
    extra=0 if code==3 else code%4
    return offset,[extra]+[offset-x for x in cost]

def check_pair(a,b):
    # Status 3 requires a genuine early neighbour on the other side.
    # A site that is a target has status 1 on at least one side.
    ca,pa=a;cb,pb=b
    if ca==8:
        assert cb==8
    else:
        assert sorted([ca,cb])==[12,17] or ca in (21,22)and cb in (21,22)
        assert pa==pb
    for i in range(4):
        for j in range(4):
            if i==3 and (ca%4==0 or j!=2):continue
            if j==3 and (cb%4==0 or i!=2):continue
            loss=terms(ca,pa,True)[i]+terms(cb,pb,True)[j]
            assert loss<=4
            if max(i,j)==1:assert loss<=0
