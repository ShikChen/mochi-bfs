from common import *
U=frozenset.union(*(frozenset.union(*a)for a in cols))
assert len(U)==143
def branches(s):
    return set().union(*(near(*t)for t in inc(s,1,3)))&cm
