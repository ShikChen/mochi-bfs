#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>

using namespace std;
using Key=uint64_t;
int getv(Key x,int i){return (x>>(4*i))&15;}
Key put(Key x,int i,int v){return x^(Key(v^getv(x,i))<<(4*i));}
int label(int x){return x&7;}
constexpr int stop=6; bool pending(int x){return 1<=x&&x<stop;}
int allow[24],H,W,dom[20][24],target;

// Bit 3 means the two-step predecessor has already been found.
int legal[20][24];
#ifdef TURN
int transitions[256][5], weight[256][5], root,start;
constexpr Key LOW=(Key(1)<<48)-1;
#endif
// At a seam position return 0 if empty, 1/2 if unsupported here,
// 3/4 if the corresponding label has a local predecessor.
int digit(int a){
    assert((a&7)<=2 && a!=8);
    return (a&7)+(a>=8?2:0);
}

int mix[16][16][16][8];
void setup(){
 for(int a=0;a<16;a++)for(int b=0;b<16;b++)for(int c=0;c<16;c++)for(int d=0;d<8;d++){
  int lo=99,hi=0;for(int v:{a&7,b&7,c&7,d})if(v)lo=min(lo,v),hi=max(hi,v);
  int up=(hi==lo+1?lo:0);auto mark=[&](int v){return pending(v)&&v==up?v+8:v;};
  mix[a][b][c][d]=pending(mark(a))?-1:mark(b)|(mark(c)<<4)|(mark(d)<<8)|(hi<<12);
 }
}
inline int apply(int a,int b,int c,int d,int active){
    // The final dummy face lets a seam label expire unconditionally.
    if(active==-1)return (7<<12)|(c<<4);
    if(active)return mix[a][b][c][d];
    if(pending(a))return -1;
    return b|(c<<4)|(d<<8)|(7<<12);
}
#ifdef TURN
// The previous L gate expires at the first physical face of each column.
// Pass its supply digit to the precomputed automaton.
int consume(int &z,int i,int j,int a,int b,int c,int d,int active,Key &prefix){
  if(i!=1||j<1||j>start)return 0;
  int v=digit(a);
  if(z==-1){
     assert(pending(a));
     z=apply(a|8,b,c,d,active);
  }else if(pending(a))v+=2;
  int id=prefix>>48;
  assert(id>0&&id<=root);
  int result=weight[id][v];
  prefix=(prefix&LOW)|(Key(transitions[id][v])<<48);
  return result;
}
#endif
constexpr int BAD=-1000000;
// Relax the horizontal cut. A point in the shared row can get its
// predecessor for free. Count only faces inside this strip.

constexpr int logcap=23;
static Key mem[1<<logcap];
int used=0;
int slot(Key a){
    unsigned h=(a*11995408973635179863ULL)>>(64-logcap);
    for(int z=0;z<12;z++){
        unsigned idx=(h+z)&((1<<logcap)-1);
        if(!mem[idx]||mem[idx]>>13==a)return idx;
    }
    return h;
}
// Full comparison after hashing. The key uses up to 7 nibbles,
// 4 bits for the strip, 9 for the face and 13 for the score.
// Evicting a cache entry can only cause a recomputation.
struct Slice{
 int L,R; Key mask;

 Slice(int l,int r):L(l),R(r){mask=(Key(1)<<(4*(r+1)))-(Key(1)<<(4*l));}
 int bound(Key x,int i,int j){
    if(j>W)return 0;
    if(i<L){i=L;x=put(x,H,0);}
    if(i>R+1){
       if(j==W)return 0;
       j++;i=L;x=put(x,H,0);
    }
#ifdef TURN
    x&=(L?0:~LOW)|mask|((i==L)?0:Key(15)<<(4*H));

    // The shared row does not have to find a predecessor within the strip.
    if(L)x&=~(Key(8)<<(4*L));
    if(R<H-1)x&=~(Key(8)<<(4*R));
    Key arg=(((x&mask)>>(4*L))<<4)|getv(x,H);
    arg|=(x>>48)<<28;
#else
    x&=mask|((i==L)?0:Key(15)<<(4*H));

    // The shared row does not have to find a predecessor within the strip.
    if(L)x&=~(Key(8)<<(4*L));
    if(R<H-1)x&=~(Key(8)<<(4*R));
    Key arg=(((x&mask)>>(4*L))<<4)|getv(x,H);
#endif
    arg=(arg<<13)|(L<<9)|(j*(H+1)+i);

    if(auto v=mem[slot(arg)]; v && (v>>13)==arg)return (v&8191)==8191?BAD:int(v&8191);
    int a=getv(x,H),b=i>R?0:getv(x,i),c=i>L?getv(x,i-1):0;

    int best=BAD;
    bool border=(i==L&&L)||(i==R+1&&R<H-1);
    auto free_site=[&](int r){return (r==L&&L>0)||(r==R&&R<H-1);};
    if(free_site(i-1))a|=8;
    for(int m=i>R?1:dom[i][j];m;m&=m-1){
      int d=__builtin_ctz(m);
#ifdef TURN
      int z=apply(a,b,c,d,border?1:legal[i][j]);
      Key px=x;
      int extra=consume(z,i,j,a,b,c,d,legal[i][j],px);
      if(z<0||extra<0)continue;
      int p=z&15;
      if(pending(p)&&!free_site(i)&&i!=0){
         int f=i<R?label(getv(x,i+1)):0;
         if((f&&f!=p&&f!=p+1)||(d&&d!=p&&d!=p+1))continue;
         if(d!=p+1&&f!=p+1&&(i==R||!(dom[i+1][j]>>(p+1)&1)))continue;
      }
      Key y=put(px,H,p);
      if(i>L)y=put(y,i-1,(z>>4)&15);
      if(i<=R)y=put(y,i,(z>>8)&15);
      int hi=z>>12;

      int gain=extra+(!border&&hi==1);
#else
      int z=apply(a,b,c,d,border?1:legal[i][j]);if(z<0)continue;
      int p=z&15;
      if(pending(p)&&!free_site(i)&&i!=H-1){
         int f=i<R?label(getv(x,i+1)):0;
         if((f&&f!=p&&f!=p+1)||(d&&d!=p&&d!=p+1))continue;
         if(d!=p+1&&f!=p+1&&(i==R||!(dom[i+1][j]>>(p+1)&1)))continue;
      }
      Key y=put(x,H,p);
      if(i>L)y=put(y,i-1,(z>>4)&15);
      if(i<=R)y=put(y,i,(z>>8)&15);
      int hi=z>>12;
      if(i==H&&j&&(allow[j-1]>>digit(a)&1)==0)continue;
      int gain=!border&&hi==1;
#endif
      int u=bound(y,i==H?0:i+1,j+(i==H));
      if(u!=BAD)best=max(best,gain+u);
    }

    assert(best==BAD||(0<=best&&best<8191));
    if(++used>25000000){cerr<<"full memo"<<endl;exit(2);}
    mem[slot(arg)]=(arg<<13)|(best==BAD?8191:best);
    return best;
 }
};

// Each node denotes a set of words read in reverse scan order.
// Child k is the set of tails after digit k. 0 denotes the empty
// set, 1 denotes a singleton containing only the empty word.
using Node=std::array<int,5>;
constexpr int T=1<<19;
Node nodes[T];
int indexof[T*2],total=1;
int intern(const Node&b){
 Key h=0;
 for(int x:b)h=h*513291+x;
 int k=(h*11995408973635179863ULL>>40)%(T*2);
 while(indexof[k]&&nodes[indexof[k]]!=b)k=(k+1)%(2*T);
 if(!indexof[k]){
    assert(total+1<T);
    indexof[k]=++total;
    nodes[total]=b;
 }
 return indexof[k];
}
Key seen[T];
// Only equal-length sets are combined. All memo keys are checked.
int unite(int a,int b){
 if(!a||!b||a==b)return a|b;
 if(a>b)swap(a,b);
 assert(a>1);
 Key q=Key(a)*T+b;
 auto& s=seen[(q*11995408973635179863ULL)>>45];
 if((s>>19)==q)return s%T;
 Node u;
 for(int k=0;k<5;k++)u[k]=unite(nodes[a][k],nodes[b][k]);
 int m=intern(u);
 s=(q<<19)+m;
 return m;
}
struct Rec{Key key; int v,idx;};
struct Store{
 static constexpr int LG=22;
 static constexpr int SZ=1<<LG;
 int N=0;
 Rec data[SZ/2];
 int table[SZ];
 void clear(){for(int i=1;i<=N;i++)table[data[i].idx]=0;N=0;}
 Rec& find(Key x){
   int h=(x*11995408973635179863ULL)>>(64-LG);
   // Keep indices separately
   while(table[h]&&data[table[h]].key!=x)h=(h+1)&(SZ-1);
   if(!table[h]){
     table[h]=++N;
     assert(N<SZ/2);data[N].key=x;data[N].v=0;data[N].idx=h;
   }
   return data[table[h]];
 }

};
Store blocks[2];
