from atlas import *

def stack(z):
    yield from sorted(bit[t].bit_length()for t in cells(z))
def index():
    with open('ids','w')as f:
        print(len(flat),*(int(t in U)for t in flat),file=f)
        for s in range(2):
            for a in range(12):
                for m in cand(s,a):
                    print(s,deficit(s,a,m),m.bit_count(),*stack(m),file=f)
                readside.cache_clear()
        for w in json.loads(Path('joint.json').read_text()).values():
            for m in w:print(2,2,m.bit_count(),*stack(m),file=f)
index()
