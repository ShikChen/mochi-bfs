"""Exact infinite continuation of the eight standard mergers."""
from cord import *
from decimal import Decimal, getcontext
def good(*v):return int(1 in v and 2 not in v)
def ends(a):
    return (char(a,0),char(a,1),char(a,size(a)-2),char(a,size(a)-1))
def data(a):return ends(a),pairs(a,0,a,0,size(a))[2]
def extend(Z):
    old=roots.copy()
    val={}
    rows={}
    for h in range(96,111):
        if h>96:
            ids=[]
            for t in range(8):
                a,b,c=t&1,t>>1&1,t>>2
                left=old[b+2+4*a];right=old[c+4*a]
                u=tpl[left].B+2
                assert u==tpl[right].B
                k=len(tpl)
                trees.append([str(left),str(right),'-2','-2','+'])
                ch[k]=[(left,u,-1),(right,u,1)]
                tpl.append(join(tpl[left],tpl[right],-2,-2))
                levels.append(h)
                Z[k]=merge(k,Z[left],Z[right])
                ids.append(k)
                inc=Z[k][2]-Z[left][2]-Z[right][2]
                assert inc==Z[k][3]-Z[left][3]-Z[right][3]
                val[h,t]=inc
                if h>=99:
                    (x,px),(y,py)=rows[h-3,2+4*a]
                    (q,pq),(z,pz)=rows[h-3,3]
                    assert inc==py+good(y[0])+pz-good(*z[-2:])+2*good(x[0],y[0]),(h,t,inc,py,pz,x,y,z)
            old=ids
        for t,k in enumerate(old):
            rows[h,t]=tuple(data(x) for x in Z[k][0][-2:])
            if h>=98:
                a,b,c=t&1,t>>1&1,t>>2
                for j in range(2):
                    (v,f),(w,g)=rows[h-2,a+4*b][j],rows[h-2,a+4*c][j]
                    assert rows[h,t][j]==((v[-1],v[-2],w[-2],w[-1]),f+g+good(v[0],w[0]))
        if h>96:print('Increase',h,[val[h,t]for t in range(2)])
    for t in range(8):
        for h in (105,106):
            for g in range(h+4,111,2):
                assert val[g,t]-2*val[g-2,t]==val[h+2,t]-2*val[h,t]
    total=sum(tpl[k].F for k in roots)
    def J(h):return sum(val[h,t] for t in range(8))
    gain=sum(Fraction(J(h),2**(h-96))for h in range(97,105))
    for h in (105,106):
        c=J(h+2)-2*J(h)
        print('Tail',h,J(h),c)
        assert J(h+4)-2*J(h+2)==c
        gain+=Fraction(6*J(h)+2*c,3*2**(h-96))
    getcontext().prec=60
    print('Total F, M, S, correction',total,sum(Z[k][2]for k in roots),sum(Z[k][3]for k in roots),gain)
    for i in (2,3):
        r=(sum(Z[k][i]for k in roots)+gain)/total
        assert r==Fraction(27908335499846602068063660891707 if i==2 else 16811080521207994440568301095889,56275433601269095821003535319370)
        print('Limit' ,i,r,Decimal(r.numerator)/Decimal(r.denominator))
if __name__=='__main__':extend(numbers())
