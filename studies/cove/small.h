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


// The low-to-high bytes are the four possible upper configurations.
// Zero means impossible. Otherwise store score+1. All scores fit in 7 bits.
using Pack=uint32_t;
constexpr Pack hi=0x80808080u;
Pack pointwise(Pack a,Pack b){
    Pack v=((a|hi)-b)&hi,mask=v-(v>>7);
    return (a&mask)|(b&~mask);
}
Pack increase(Pack a){
    Pack v=((a|hi)-0x01010101u)&hi;
    return a+(v>>7);
}
int lane(Pack a,int i){return (a>>(8*i))&255;}
int best(Pack a){return max({lane(a,0),lane(a,1),lane(a,2),lane(a,3)});}

constexpr int bits=23,sz=1<<bits;
struct Table{
 vector<U> d=vector<U>(sz),b=vector<U>(sz/64);
 int size=0;
 void add(U k,int value){
   assert(value>0&&value<256&&k<(1ULL<<56));
   auto v=(k^(k>>30))*0xbf58476d1ce4e5b9ULL;
   v=(v^(v>>27))*0x94d049bb133111ebULL;v^=v>>31;
   int h=v>>(64-bits);
   while(d[h] && (d[h]>>8)!=k)h=(h+1)&(sz-1);
   if(!d[h]){
     if(size>=sz*4/5){cerr<<"overflow\n";exit(2);}
     ++size;b[h>>6]|=1ULL<<(h&63);
   }
   d[h]=max(d[h],(k<<8)+value);
 }
 template<class F>void each(F go){
    for(int a=0;a<sz/64;a++)if(b[a]){
        for(U u=b[a];u;u&=u-1){
           int w=a*64+__builtin_ctzll(u);
           U t=d[w];d[w]=0;
           go(t>>8,int(t&255));
        }
        b[a]=0;
    }
    size=0;
 }
};
