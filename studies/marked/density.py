"""Certified ceilings for sequences with H/log(W) -> c (natural logarithm).
All parameters are rational. Optional arguments: c, t, e.g. 3 1.573.
No floating-point operations are used.
"""
from fractions import Fraction as Q
import sys

LO=Q(11848369,66060288)
HI=Q(23269,89204)
cases=[('.5','4','4'),('1','2','2'),('1.5','4/3','4/3'),('2','1.565','1.291'),
       ('2.5','1.799','1.436'),('3','2','1.573'),('3.25','2.09','1.638'),
       ('4','2.335','1.816'),('5','2.601','2.029'),('8','3.173','2.527'),
       ('10','3.445','2.78'),('12.027','3.64','2.997'),('20','4.287','3.596'),('100','6.188','5.507')]

def expminus(t):
    # e^t strictly exceeds its finite Taylor sum at every positive t.
    term=total=Q(1)
    for k in range(1,101):
        term*=t/k
        total+=term
    return 1/total

def cap(c,t,r):
    assert c>0 and t>=2/c and 0<r<Q(3,8)
    x=expminus(t)
    return (t-2/c+Q(8,3)*x)/(t+Q(22,3)*r*x)

def percent(x):
    y=-((-x*10**9)//1)
    return f'{y//10000000}.{y%10000000:07d}%'

def report(c,t,u):
    c,t,u=map(Q,(c,t,u))
    p=cap(c,t,LO)
    s=HI*cap(c,u,HI)
    print(str(c).rjust(8),str(t).rjust(8),percent(p).rjust(11),str(u).rjust(8),percent(s).rjust(11))
    return p,s

if __name__=='__main__':
    if not __debug__:
        raise SystemExit("Keep assertions enabled.")
    print('       c    t_rel    relative     t_abs    absolute')
    if len(sys.argv)==1:
        for triple in cases:
            p,s=report(*triple)
            assert p<1
            if triple[0]=='3.25':assert s<Q(1,5)
            if triple[0]=='12.027':assert s<Q(1,4)
    elif len(sys.argv)==3:
        report(sys.argv[1],sys.argv[2],sys.argv[2])
    else:
        raise SystemExit('Usage: python3 density.py [c t]')
