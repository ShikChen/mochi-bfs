"""Compare the frontier solver with full enumeration of physical grids."""
from pathlib import Path
from subprocess import run, PIPE, DEVNULL

def get(*args):
    return run(list(map(str, args)), check=True, stdout=PIPE, stderr=DEVNULL,
               text=True).stdout

def main():
    count = cases = calls = 0
    for h,w in [(1,5),(1,6),(2,3),(2,4),(2,5),(3,3),(3,4),(4,3)]:
        for root in range(w-1):
            n = h*w+(h+1)*(w+1)-2*(root+2)
            if n > 23:
                continue
            num, *best = map(int, get('./brute', h,w,root).split())
            assert num == 2**n and len(best) == 15
            count += num
            cases += 1
            for t, expected in enumerate(best,1):
                for rev,prune in [(0,1),(1,1),(0,0),(1,0)]:
                    got = int(get('./solve',root,t,rev,h,w,prune).split()[0])
                    assert got == expected, (h,w,root,t,rev,prune,got,expected)
                    calls += 1
            print(h,w,root,num,best,flush=True)
    print(f'OK. {cases} shapes, {count:,} boards, {calls} comparisons.')

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    main()
