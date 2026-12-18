from pathlib import Path
import sys
def grow(s):
 ls=Path(s+'.dat').read_text().splitlines()
 a,b,d,t=map(int,ls[0].split())
 f=[]
 for j in range(-b,b+1):
    cut=''.join(ls[i+1][(j+b)//2] for i in range(2-j%2,2*a+1,2))
    if j%2:
       z=cut[::-1]+cut
       if j<=-3:z=z[:a-1]+'#'+z[a:]
    else:z=cut[::-1]+('#' if j<0 else '.')+cut
    assert len(z)==2*a+1-(j%2)
    f.append(z)
 Path(s+'x.dat').write_text(f'{b} {2*a} {d+b-2} {2*t}\n'+'\n'.join(f)+'\n')
s=sys.argv[1]
for j in range(int(sys.argv[2])):grow(s);s+='x'
