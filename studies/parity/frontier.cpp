#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>


using namespace std;
using Key=uint64_t;
int getv(Key x,int i){return (x>>(4*i))&15;}
Key put(Key x,int i,int v){return x^(Key(v^getv(x,i))<<(4*i));}
int label(int x){return x&7;}
constexpr int stop=6; bool pending(int x){return 1<=x&&x<stop;}
int H,W,dom[20][24],fee[20][24][4],target;

// A settled site carries an extra 8. The low 3 bits are the label.
// A positive extra exempts the indicated low labels from a local predecessor.
int extra[20][24],cost[20][24];
int mix[16][16][16][8];
void setup(){
 for(int a=0;a<16;a++)for(int b=0;b<16;b++)for(int c=0;c<16;c++)for(int d=0;d<8;d++){
  int lo=99,hi=0;for(int v:{a&7,b&7,c&7,d})if(v)lo=min(lo,v),hi=max(hi,v);
  int up=(hi==lo+1?lo:0);auto mark=[&](int v){return pending(v)&&v==up?v+8:v;};
  mix[a][b][c][d]=pending(mark(a))?-1:mark(b)|(mark(c)<<4)|(mark(d)<<8)|(hi<<12);
 }
}
inline int apply(int a,int b,int c,int d,int force){
  if(force){
    if(pending(a)&&a<=force)a|=8;
    if(pending(b)&&b<=force)b|=8;
    if(pending(c)&&c<=force)c|=8;
  }
  int z=mix[a][b][c][d];if(z<0)return -1;
  return d && d<=force ? z|(8<<8):z;
}
inline int value(int i,int j,int hi,int force){
    return fee[i][j][hi>=2?2:force&&hi==1?3:hi];
}
constexpr int BAD=-1000000;
// Symbols are 0 empty, 1 late, 2 early, 3 outside predecessor.
inline int advance_run(Key& y,int i,int j,int hi,int force){
 if(i!=0&&i!=H)return 0;
 int off=48+3*(i==H),s=(y>>off)&7,ns=0;
 int gain=0;
 int code=cost[i][j];
 if(code>=16){
    if(j==0||cost[i][j-1]!=code)s=0;
    int odd=code%16,even=code/16%16;
    int side=hi>=2?1:force&&hi==1?3:0;
    if(side){
       int change=s==side?even-odd:s==side+1?odd-even:odd;
       gain=side==1?change:-change;
       ns=side+(s==side);
    }
 }
 y=(y&~(Key(7)<<off))|(Key(ns)<<off);
 return gain;
}
// Relax the horizontal cut. A point in the shared row can get its
// predecessor for free. Count only faces inside this strip.

constexpr int logcap=23;
static Key mem[1<<logcap];
int used=0;
int slot(Key a){
    unsigned h=(a*11995408973635179863ULL)>>(64-logcap);
    for(int z=0;z<12;z++){
        unsigned idx=(h+z)&((1<<logcap)-1);
        if(!mem[idx]||mem[idx]>>10==a)return idx;
    }
    return h;
}
// Full comparison after hashing. The key uses up to 7 nibbles,
// 4 bits for the strip, 9 for the face, 3 for run history and 10 for the score.
// Evicting a cache entry can only cause a recomputation.
struct Slice{
 int L,R; Key mask;
 
 int count=0;
 Slice(int l,int r):L(l),R(r){mask=(Key(1)<<(4*(r+1)))-(Key(1)<<(4*l));}
 int bound(Key x,int i,int j){
    if(j>W)return 0;
    if(i<L){i=L;x=put(x,H,0);}
    if(i>R+1){
       if(j==W)return 0;
       j++;i=L;x=put(x,H,0);
    }
    int off=48+3*(L!=0);
    x&=(Key(7)<<off)|mask|((i==L)?0:Key(15)<<(4*H));

    // The shared row does not have to find a predecessor within the strip.
    if(L)x&=~(Key(8)<<(4*L));
    if(R<H-1)x&=~(Key(8)<<(4*R));
    Key arg=(((x&mask)>>(4*L))<<4)|getv(x,H);
    arg=(arg<<13)|(L<<9)|(j*(H+1)+i);
    arg=(arg<<3)|((x>>off)&7);
    if(auto v=mem[slot(arg)]; v && (v>>10)==arg)return (v&1023)==1023?BAD:int(v&1023);
    int a=getv(x,H),b=i>R?0:getv(x,i),c=i>L?getv(x,i-1):0;
    int sound=extra[i][j];

    int best=BAD;
    bool border=(i==L&&L)||(i==R+1&&R<H-1);
    auto free_site=[&](int r){return (r==L&&L>0)||(r==R&&R<H-1);};
    if(free_site(i-1))a|=8;
    for(int m=i>R?1:dom[i][j];m;m&=m-1){
      int d=__builtin_ctz(m);
      bool two=sound&&fee[i][j][1]!=fee[i][j][3]&&!border&&max(max(a&7,b&7),max(c&7,d))==1;
      for(int t=0;t<=two;t++){
      int force=t?0:sound;
      int z=apply(a,b,c,d,force);if(z<0)continue;
      int p=z&15;
      if(pending(p)&&!free_site(i)&&p>extra[i+1][j]){
         int f=i<R?label(getv(x,i+1)):0;
         if((f&&f!=p&&f!=p+1)||(d&&d!=p&&d!=p+1))continue;
         if(d!=p+1&&f!=p+1&&(i==R||!(dom[i+1][j]>>(p+1)&1)))continue;
      }
      Key y=put(x,H,p);
      if(i>L)y=put(y,i-1,(z>>4)&15);
      if(i<=R)y=put(y,i,(z>>8)&15);
      int hi=z>>12;
      int gain=border?0:value(i,j,hi,force)+advance_run(y,i,j,hi,force);
      int u=bound(y,i==H?0:i+1,j+(i==H));
      if(u!=BAD)best=max(best,gain+u);
      }
    }

    assert(best==BAD||(0<=best&&best<1023));
    if(++used>25000000){cerr<<"full memo"<<endl;exit(2);}
    mem[slot(arg)]=(arg<<10)|(best==BAD?1023:best);count++;
    return best;
 }
};


struct Rec{Key key; int v,idx;};
struct Store{
 static constexpr int SZ=1<<20;
 int N=0;
 Rec data[SZ/2];
 int table[SZ];
 void clear(){for(int i=1;i<=N;i++)table[data[i].idx]=0;N=0;}
 Rec& find(Key x){
   int h=(x*11995408973635179863ULL)>>(64-20);
   // Keep indices separately
   while(table[h]&&data[table[h]].key!=x)h=(h+1)&(SZ-1);
   if(!table[h]){
     table[h]=++N;
     assert(N<SZ/2);data[N].key=x;data[N].v=BAD;data[N].idx=h;
   }
   return data[table[h]];
 }

};
Store blocks[2];
int main(){
    int cut;
    cin>>H>>W>>target>>cut;
    setup();
    assert(3<=H && H<=11 && 1<=W && W<=20 && 0<cut && cut<H-1);
    assert(cut+1<=6 && H-cut<=6);
    for(int j=0;j<=W;j++)for(int i=0;i<=H;i++){
        dom[i][j]=1;
        if(j<W&&i<H)cin>>dom[i][j];
        assert(dom[i][j]>0&&dom[i][j]<128);
    }
    for(int j=0;j<=W;j++)for(int i=0;i<=H;i++){
        cin>>extra[i][j];
        for(int &v:fee[i][j])cin>>v;cin>>cost[i][j];
    }
    assert(cin);
    Slice top(0,cut),bot(cut,H-1);
    Store *A=&blocks[0],*B=&blocks[1];
    A->find(0).v=0;
    int peak=0;
    long long total=0;
    for(int j=0;j<=W;j++)for(int i=0;i<=H;i++){
        B->clear();
        for(int ix=1;ix<=A->N;ix++){auto [x,score,idx]=A->data[ix];
            if(score+top.bound(x,i,j)+bot.bound(x,i,j)<=target)continue;
            // a c   Only d is new. This is the last face of a.
            // b d
            int a=getv(x,H),b=i==H?0:getv(x,i),c=i?getv(x,i-1):0;
            int sound=extra[i][j];

            for(int m=dom[i][j];m;m&=m-1){
                int d=__builtin_ctz(m);
                bool two=sound&&fee[i][j][1]!=fee[i][j][3]&&max(max(a&7,b&7),max(c&7,d))==1;
                for(int t=0;t<=two;t++){
                int force=t?0:sound;
                int z=apply(a,b,c,d,force);if(z<0)continue;
                int hi=z>>12;
                int val=z&15;
                if(pending(val)&&val>extra[i+1][j]){
                    // Only the very next face can still serve b.
                    int f=i+1<H?label(getv(x,i+1)):0;
                    if((f&&f!=val&&f!=val+1)||(d&&d!=val&&d!=val+1))continue;
                    if(d!=val+1&&f!=val+1&&(i+1>=H||!(dom[i+1][j]>>(val+1)&1)))continue;
                }
                Key y=put(x,H,z&15);
                if(i)y=put(y,i-1,(z>>4)&15);
                if(i<H)y=put(y,i,(z>>8)&15);
                int val2=score+value(i,j,hi,force);
                val2+=advance_run(y,i,j,hi,force);
                auto& t2=B->find(y);
                t2.v=max(t2.v,val2);
                }
            }
        }
        swap(A,B);
        peak=max(peak,int(A->N));total+=A->N;
        assert(peak<500000);
    }
    assert(A->N<=1);
    if(A->N)assert(A->data[1].key==0);
    cout<<(A->N?max(A->data[1].v,target):target)<<" "<<peak<<" "<<total<<" "<<used<<endl;
}
