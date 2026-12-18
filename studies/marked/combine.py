from fractions import Fraction as F
A=133888*79**2
B=26057
r=F(A*(321134400-153597600)+B*(2592-1248),2*(A*321134400+B*2592))
assert r==F(729129759225599,2795190641714739)<F(23269,89204)
print("upper =",r, "approx.",float(r))
print("strict gain =",F(23269,89204)-r)
