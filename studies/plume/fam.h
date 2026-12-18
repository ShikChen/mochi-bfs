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


#ifdef __BMI2__
U packbits(U x,U bits){return __builtin_ia32_pext_di(x,bits);}
#else
U packbits(U x,U bits){
 U y=0;int w=0;
 while(bits){
    int b=__builtin_ctzll(bits);U a=bits>>b;
    int n=(~a)?__builtin_ctzll(~a):64;
    U mask=n==64?~0ULL:(1ULL<<n)-1;
    y|=((x>>b)&mask)<<w;bits&=~(mask<<b);w+=n;
 }
 return y;
}
#endif
#include "dd.h"
constexpr int H=5<<19;
constexpr U M=(1ULL<<56)-1;
struct Entry{U key,meta;};
struct Table{
 vector<Entry>a=vector<Entry>(H);
 vector<U>b=vector<U>(H/64);
 vector<unsigned> mask=vector<unsigned>(H);
 int size=0;
 void add(U k,U state,U val){
    assert(!(state>>56));
    U v=k+0x9e3779b97f4a7c15ULL*(state+777);
    v=(v^(v>>30))*0xbf58476d1ce4e5b9ULL;
    v=(v^(v>>27))*0x94d049bb133111ebULL;v^=v>>31;
    int h=((v>>32)*H)>>32;
    while(a[h].meta&&(a[h].key!=k||(a[h].meta&M)!=state))if(++h==H)h=0;
    if(!a[h].meta){
        if(++size>H*3/4){cerr<<"overflow\n";exit(2);}
        b[h>>6]|=1ULL<<(h&63);
        a[h].key=k;mask[h]=0;
    }
    a[h].meta=state|(1ULL<<56);mask[h]=unite(mask[h],val);
 }
 template<class F>void each(F go){
    for(int i=0;i<H/64;i++)if(b[i]){
        for(U u=b[i];u;u&=u-1){
            int h=i*64+__builtin_ctzll(u);
            go(a[h].key,a[h].meta&M,mask[h]);
            a[h].meta=0;
        }
        b[i]=0;
    }
    size=0;
 }
};
