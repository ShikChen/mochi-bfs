"""Bound the number of occupied ancestors under the sole capacity constraint j^2."""
from fractions import Fraction as F

def layer_cost(height):
    # c[x] = minimum total number of nodes through this layer, with one
    # cluster of x units here. Each layer-j cluster holds at most j^2 units.
    c=[0,1]
    for j in range(2,height+1):
        d=[0]
        for x in range(1,j*j+1):
            best=c[x] if x<len(c) else 10**9
            for t in range(1,x//2+1):
                best=min(best,d[t]+d[x-t])
            d.append(best)
        c=[0]+[1+y for y in d[1:]]
    return min((F(cost,x),x) for x,cost in enumerate(c) if x)

def check():
    first,x=layer_cost(32)
    assert (first,x)==(F(979,576),576)
    tail=sum(F(1,j*j) for j in range(33,36))+F(1,36)
    print('layers 1..32:',first,'at',x,'tail >',tail,'total >',first+tail)
    assert first+tail>F(173,100)
    lo=F(5968189,33030144)
    for i,m in [(3,16),(4,72),(5,240),(6,768)]:
        gap=F(173,100)*lo/(F(2149,4114)*(m+1)**2+36)
        assert gap>F(1,10**i)
        print('tolerance',F(1,10**i),'requires L >=',m,'gap if L =',m-1,'>',gap)

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    check()
