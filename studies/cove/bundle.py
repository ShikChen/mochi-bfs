from ring import *
def job(q,c):
    order={t:s for t,*s in (r.split() for r in Path('lower.txt').read_text().splitlines())}
    tasks=[specification(q,a,16*c,order[f'{q}1{c}']).splitlines()for a in range(4)]
    for i in range(1,267):
        v=0
        for t in tasks:v|=int(t[i].split()[1])
        if v.bit_count()>1: tasks[0][i]=f'0 {v} 0'
    return '\n'.join(tasks[0])+'\n'
if __name__=='__main__':
    for q,c in product((1,3),range(3)):
        Path(f'jobs/{q}a{c}').write_text(job(q,c))
