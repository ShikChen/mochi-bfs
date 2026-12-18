#include <algorithm>
#include <cstdint>
#include <iostream>
#include <cassert>
using namespace std;
using Key=uint32_t;
int getv(Key x,int i){return (x>>(4*i))&15;}
Key put(Key x,int i,int v){return x^(Key(v^getv(x,i))<<(4*i));}
constexpr int stop=6; bool pending(int x){return 1<=x&&x<stop;}
int mix[16][16][16][8];
void setup(){
 for(int a=0;a<16;a++)for(int b=0;b<16;b++)for(int c=0;c<16;c++)for(int d=0;d<8;d++){
  int lo=99,hi=0;for(int v:{a&7,b&7,c&7,d})if(v)lo=min(lo,v),hi=max(hi,v);
  int up=(hi==lo+1?lo:0);auto mark=[&](int v){return pending(v)&&v==up?v+8:v;};
  mix[a][b][c][d]=pending(mark(a))?-1:mark(b)|(mark(c)<<4)|(mark(d)<<8)|(hi<<12);
 }
}
int apply(int a,int b,int c,int d,int active){
    if(active)return mix[a][b][c][d];
    if(pending(a))return -1;
    return b|(c<<4)|(d<<8)|(7<<12);
}
// Stop after the last internal column. Hand over the complete labels
// and support bits of the current column to the remaining board.
struct Rec{Key key; int v;};
struct Store{
 static constexpr int LG=22;
 static constexpr int SZ=1<<LG;
 int N=0;
 Rec data[SZ];
 int table[SZ];
 void clear(){fill_n(table,SZ,0);N=0;}
 void add(Key x,int v){
   int h=(x*11995408973635179863ULL)>>(64-LG);
   while(table[h]&&data[table[h]].key!=x)h=(h+1)&(SZ-1);
   if(!table[h]){
     table[h]=++N;
     assert(N<SZ*4/5);data[N]={x,v};
   }else data[table[h]].v=max(data[table[h]].v,v);
 }
};
Store buf[2];
int main(){
 int H,W;cin>>H>>W;
 assert(H<=7);
 setup();
 int count; cin>>count;
 Store *A=buf,*B=buf+1;
 while(count--){Key x;int v;cin>>x>>v;A->add(x,v);}
 for(int j=0;j<W;j++){
    int dom[8]={},legal[8]={};
    for(int i=0;i<H;i++)cin>>dom[i];
    dom[H]=1;
    for(int i=0;i<=H;i++)cin>>legal[i];
    assert(cin);
    for(int i=0;i<=H;i++){
       B->clear();
       for(int k=1;k<=A->N;k++){
          auto [x,v]=A->data[k];
          int a=getv(x,H),b=i<H?getv(x,i):0,c=i?getv(x,i-1):0;
          for(int m=dom[i];m;m&=m-1){
            int d=__builtin_ctz(m);
            int z=apply(a,b,c,d,legal[i]);if(z<0)continue;
            int p=z&15;
            if(pending(p)){
               int f=i+1<H?getv(x,i+1)&7:0;
               if((f&&f!=p&&f!=p+1)||(d&&d!=p&&d!=p+1))continue;
               if(d!=p+1&&f!=p+1&&!(dom[i+1]>>(p+1)&1))continue;
            }
            Key y=put(x,H,p);
            if(i)y=put(y,i-1,(z>>4)&15);
            if(i<H)y=put(y,i,(z>>8)&15);
            B->add(y,v+((z>>12)==1));
          }
       }
       swap(A,B);
       cerr<<A->N<<" ";
    }
    cerr<<endl;
 }
 for(int k=1;k<=A->N;k++)cout<<A->data[k].key<<" "<<A->data[k].v<<"\n";
}
