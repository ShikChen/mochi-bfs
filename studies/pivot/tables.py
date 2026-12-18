from pathlib import Path
from lower import leaf


def tables():
    rows = Path("library.txt").read_text().splitlines()
    pivot = {row for row in Path("pivot96.txt").read_text().splitlines()[2:]
             if len(row.split()) == 4}
    assert len(rows)==len(set(rows))==4371 and len(pivot)==16 and pivot<=set(rows)
    groups = {'pivot':{}, 'wide':{}, 'all':{}}
    endpoints = []
    count=0
    for row in rows:
        shape,_=leaf(row)
        w,b,c,d,n,h=shape
        key = w+1,(b+c+2)//2
        assert w>=16 or w in (10,12,14)
        count += w>=16
        if (key,n) in [((11,9),20),((17,10),34)]:
            endpoints.append(tuple(shape))
        for condition,tag in [(row in pivot, 'pivot'),(w>=16, 'wide'),(True,'all')]:
            if condition:
                g=groups[tag]
                g[key]=max(g.get(key,0),n)
    assert count==3669
    assert sorted(endpoints)==[(10,8,8,9,20,0)]+[(16,8,10,15,34,0)]*2
    a=groups["all"]
    assert a[19,14]==53
    assert [a[x,9]+a[28-x,10] for x in (11,13,15,17)]==[54,53,52,49]
    return {"pivot":groups["pivot"], "wide":groups["wide"], "minus":a, "all":a}


if __name__=='__main__':
    for tag,g in tables().items():
        print(tag,len(g))
        for (x,y),n in sorted(g.items()):
            print(x,y,n)
