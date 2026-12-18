#include <algorithm>
#include <cassert>
#include <array>
#include <cstdint>
#include <iostream>
#include <fstream>

#include <vector>
#include <ctime>
using namespace std;
using U=uint64_t;
struct Face{
 int up=0,down=0,score=0;
 int flags(int x)const{
  if(!x)return 3;
  return (x==up)+2*(x==down);
 }
};
inline Face match(int a,int b,int c,int d) {
 int h=max(max(a,b),max(c,d));
 if(!h)return {};
 int count=(a==h)+(b==h)+(c==h)+(d==h);
 if(h==1)return {0,count==1,1};
 int lo=min(min(a?a:100000,b?b:100000),min(c?c:100000,d?d:100000));
 if(lo+1!=h)return {};
 return {lo,count==1?h:0,0};
}
#ifdef NDEBUG
#error use asserts
#endif

#include <cstdlib>
#include <string>
using namespace std;



// Each merged frontier keeps two independent bounds. The parents of the
// minimum loss and maximum score are allowed to differ.
struct Pack{unsigned char score,loss;};
constexpr int sz=17<<19;
struct Table{
 vector<U> d=vector<U>(sz),b=vector<U>(sz/64);
 vector<Pack> scores=vector<Pack>(sz);
 int size=0;
 void add(U k,Pack value){
   if(!value.score)return;
   assert(value.score<128&&k<(1ULL<<60));
   auto v=(k^(k>>30))*0xbf58476d1ce4e5b9ULL;
   v=(v^(v>>27))*0x94d049bb133111ebULL;v^=v>>31;
   int h=((v>>32)*sz)>>32;
   while(d[h] && d[h]!=k+1){if(++h==sz)h=0;}
   if(!d[h]){
     if(size>=sz*3/4){cerr<<"overflow\n";exit(2);}
     ++size;b[h>>6]|=1ULL<<(h&63);d[h]=k+1;scores[h]=value;
   }else {auto &t=scores[h]; t.score=max(t.score,value.score); t.loss=min(t.loss,value.loss);}
 }
 template<class F>void each(F go){
    for(int a=0;a<sz/64;a++)if(b[a]){
        for(U u=b[a];u;u&=u-1){
           int w=a*64+__builtin_ctzll(u);
           U t=d[w];d[w]=0;
           go(t-1,scores[w]);
        }
        b[a]=0;
    }
    size=0;
 }
};
