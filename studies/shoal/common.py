from boards import *
P=json.loads(Path('examples.json').read_text())
cols=[[half(i,r)[1] for r in section]for i,section in enumerate(P)]
cm=frozenset.union(*(frozenset.intersection(*col)for col in cols))
assert len(cm)==119
low=[{(i,j)for i,j in cm if i>(16-2*s) and (s*2-1)*j>2}for s in range(2)]
if __name__=='__main__':
 for s in range(2):
    print(len(low[s]))
    for i in range(15-2*s,30,2):
        print(i,''.join('x' if (i,k*(2*s-1))in low[s] else '.'for k in range(19,1,-2)))
