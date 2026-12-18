"""Check the hypothetical certificates, templates, or a supplied diagonal board."""
from verify import *
import sys

def coords(b):
    return [[(i,j)for j in range(1-b,b)if (i+j)%2==0]for i in range(1,20)]

def show(b,P):
    return ''.join(''.join('#' if p in P else '.' for p in row)+'\n' for row in coords(b))

def template(i):
    b=14 if i else 16
    line=Path('ex%d.txt'%i).read_text()
    v,P=decode(line)
    assert v[:5]==(20,b,b,23,63 if i else 71) and (i or v[5][2])
    return b,P

def labels(i):
    b,P=template(i)
    d={(0,0):0}
    fringe={(0,0)}
    while fringe:
        fringe={z for x,y in fringe for z in [(x+1,y+1),(x+1,y-1),(x-1,y+1),(x-1,y-1)] if z in P and z not in d}
        d.update(dict.fromkeys(fringe,max(d.values())+1))
    assert len(d)==len(P)+1 and max(d.values())==23
    return [i]+[(24-d.get((x,y),24))//2 for x in range(2,20,2) for y in range(2-b,b,2)]

def trial(i,file=None):
    b,P=template(i)
    tag='A' if i else 'B'
    name='if%d.txt'%i
    seeds=set(Path('seeds%d.txt'%i).read_text().splitlines())
    goal=64 if i else 72
    if file is None:
        assert Path('board'+tag+'.txt').read_text()==show(b,P)
        flags=(False,False,not i,False,False)
        print('CONDITIONAL',tag,'assuming the missing board exists')
        r,m=check(name,6,seeds,'?',(20,b,b,23,goal,flags))
        assert r==Fraction(847,4176)>Fraction(507,2500)
        assert m==(68 if i else 60)
    else:
        rows=Path(file).read_text().splitlines()
        assert len(rows)==19
        P=set()
        for text,ps in zip(rows,coords(b)):
            assert len(text)==len(ps) and set(text)<=set('.#')
            P.update(z for z,c in zip(ps,text) if c=='#')
    v,a=audit(20,b,b,P)
    assert v[3]==23 and (i or v[5][2])
    print(tag,'candidate',v,'goal',goal)
    from compare import encode
    from lower import Shape
    code=encode(Shape(*v),P)
    assert decode(code)==(v,P)
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/('actual'+tag+'.txt')
        path.write_text(Path(name).read_text().replace('?',code))
        actual,_=check(path,6,seeds|{code})
        assert actual==Fraction(37268+(v[4]-goal)*(68 if i else 60),8*174*132)
        if v[4]>=goal:
            assert actual>Fraction(507,2500)
            print('Target achieved. Use this seed:',code)
        else:print('Short by',goal-v[4])

if __name__=='__main__':
    if sys.argv[1:]==['--labels']:
        for i in (1,0): print(*labels(i))
    elif len(sys.argv)==3 and sys.argv[1] in ('A','B'):
        trial(int(sys.argv[1]=='A'),sys.argv[2])
    elif len(sys.argv)==1:
        for i in (1,0):trial(i)
    else:sys.exit('Usage: python3 challenge.py [--labels | A myboard.txt | B myboard.txt]')
