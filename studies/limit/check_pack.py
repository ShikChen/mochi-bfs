"""Check all round shifts of the replicated input, for varying sizes and layouts."""
from random import Random
from amplify import pack, profile, square, turn

if not __debug__:
    raise SystemExit("Keep assertions enabled.")
rng=Random(4567)
for it in range(144):
    n=1+it%12
    a=[''.join(rng.choice('.###') for _ in range(n)) for _ in range(n)]
    a[0]='#'+a[0][1:]
    p=profile(a)
    steps=rng.randrange(3)
    b,d=square(a,steps)
    copies=4**steps
    for _ in range(2):
        r=rng.randrange(1,1+min(4,len(b[0])//2))
        j=rng.randrange(2)
        b,z=pack(turn(b),r,j)
        d+=z
        copies*=r*(2**j)
    assert profile(b)[d:]==[copies*x for x in p]
print('checked every copied layer of 144 square and rectangle constructions')
