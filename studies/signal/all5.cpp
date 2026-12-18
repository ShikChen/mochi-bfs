// Enumerate all 2^24 obstacle sets, including disconnected boards.
#include <algorithm>
#include <cassert>
#include <iostream>
using namespace std;
int main(){
  unsigned best=0,count=0,example=0;
  constexpr unsigned N=5, all=(1u<<25)-1, S=1u<<2, L=all/31,R=L<<4;
  for(unsigned a=0;a<1u<<24;++a){
    unsigned board=((a&3)|S|((a&~3)<<1));
    unsigned frontier=S, left=board^S, peak=1;
    while(frontier){
      unsigned u=frontier;
      frontier=left&((u<<5)|(u>>5)|((u&~L)>>1)|((u&~R)<<1));
      left^=frontier;
      peak=max(peak,(unsigned)__builtin_popcount(frontier));
    }
    if(peak>best){best=peak;example=board;count=0;}
    count+=(peak==best);
  }
  cout<<"5x5 peak "<<best<<" witnesses "<<count<<'\n';
  for(unsigned i=0;i<N*N;++i){
    cout<<(i==2?'S':((example>>i)&1)?'#':'.');
    if(i%N==N-1)cout<<'\n';
  }
}
