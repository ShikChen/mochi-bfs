"""Compare relaxed upper bounds with the physical maxima on small grids.
Only the dimensions, root range, and output selection are varied in temp copies.
"""
from pathlib import Path
from subprocess import run, PIPE, DEVNULL
import tempfile

def checked(cmd,where):
    return list(map(int,run([str(x) for x in cmd],cwd=where,check=True,
                           stdout=PIPE,stderr=DEVNULL,text=True).stdout.split()))

def edit(s,before,after):
    if before not in s:
        raise ValueError(before)
    return s.replace(before,after)

def test(folder):
    odd=Path('odd.cpp').read_text()
    odd=edit(odd, 'argc != 5 || root < 3 || root > 8', 'argc != 7 || root < 0')
    odd=edit(odd, '  prep();', '  H = atoi(argv[5]); W = atoi(argv[6]); prep();')
    even=Path('even.cpp').read_text().split('int main()')[0]+'''
int main(int argc,char **argv) {
  H=atoi(argv[1])+1; W=atoi(argv[2])+1; int pos=atoi(argv[3]);
  prep();
  Table open;open.reset();open.add(0,0);
  for(int j=0;j<=W;j++)open=advance_col(move(open),j,pos);
  cout<<(open.n?int(open.t[0]>>56)-1:0)<<endl;
}
'''
    brute=Path('brute.cpp').read_text()
    brute=edit(brute, 'd >= 3 && d % 2', 'd >= 3')
    brute=edit(brute, 'i += 2)', 'i++)')
    for name,src in [('odd',odd),('even',even),('brute',brute)]:
        (folder/(name+'.cpp')).write_text(src)
        run(['g++','-O3','-std=c++17',name+'.cpp','-o',name],cwd=folder,check=True)
    count=cases=0
    print('h w root boards  upper bounds for odd K=3..6  even K=2')
    for h,w in [(1,5),(1,6),(2,3),(2,4),(2,5),(3,3),(3,4),(4,3)]:
        for c in range(w-1):
            if h*w+(h+1)*(w+1)-2*(c+2)>23:
                continue
            n,*vec=checked(['./brute',h,w,c],folder)
            best=[0,0,0]+vec
            caps=[]
            for k in range(3,7):
                if not caps or caps[-1]:
                    a=checked(['./odd',c,k,0,1,h,w],folder)
                    assert len(a)==2 and a[0]==a[1] or a==[0]
                    caps.append(a[0])
                else:
                    caps.append(0)
                assert caps[-1]>=max(best[2*k+1::2]),(h,w,c,k,caps,best)
            e,=checked(['./even',h,w,c],folder)
            assert e>=max(best[4::2]),(h,w,c,e,best)
            print(h,w,c,n,caps,e,flush=True)
            cases+=1
            count+=n
    print(f'OK. {cases} shapes, {count:,} boards, {5*cases} upper bounds.')

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    with tempfile.TemporaryDirectory() as folder:
        test(Path(folder))
