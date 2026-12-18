#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
#include <unordered_map>
using namespace std;
using Key=uint64_t;
int getv(Key x,int i){return (x>>(4*i))&15;}
Key put(Key x,int i,int v){return x^(Key(v^getv(x,i))<<(4*i));}
int label(int x){return x&7;}
int limit_label;
bool pending(int x){return 1<=x&&x<limit_label;}
int H,W,dom[20][24],fee[20][24][2],target;

// A settled site carries an extra 8. The low 3 bits are the label.
int mix[16][16][16][8];
void setup(){
 for(int a=0;a<16;a++)for(int b=0;b<16;b++)for(int c=0;c<16;c++)for(int d=0;d<8;d++){
  int lo=99,hi=0;for(int v:{a&7,b&7,c&7,d})if(v)lo=min(lo,v),hi=max(hi,v);
  int up=(hi==lo+1?lo:0);auto mark=[&](int v){return pending(v)&&v==up?v+8:v;};
  mix[a][b][c][d]=pending(mark(a))?-1:mark(b)|(mark(c)<<4)|(mark(d)<<8)|(hi<<12);
 }
}
constexpr int BAD=-1000000;
// Relax the horizontal cut. A point in the shared row can get its
// predecessor for free. Count only faces inside this strip.
struct Slice{
 int L,R; Key mask;
 unordered_map<Key,int> cache[360];
 int count=0;
 Slice(int l,int r):L(l),R(r){mask=(Key(1)<<(4*(r+1)))-(Key(1)<<(4*l));}
 int bound(Key x,int i,int j){
    if(j>W)return 0;
    if(i<L){i=L;x=put(x,H,0);}
    if(i>R+1){
       if(j==W)return 0;
       j++;i=L;x=put(x,H,0);
    }
    x&=mask|((i==L)?0:Key(15)<<(4*H));
    auto &tab=cache[j*(H+1)+i];
    if(auto it=tab.find(x);it!=tab.end())return it->second;
    int a=getv(x,H),b=i>R?0:getv(x,i),c=i>L?getv(x,i-1):0;
    int best=BAD;
    bool border=(i==L&&L)||(i==R+1&&R<H-1);
    auto free_site=[&](int r){return (r==L&&L>0)||(r==R&&R<H-1);};
    if(free_site(i-1))a|=8;
    for(int m=i>R?1:dom[i][j];m;m&=m-1){
      int d=__builtin_ctz(m),z=mix[a][b][c][d];if(z<0)continue;
      int p=z&15;
      if(pending(p)&&!free_site(i)){
         int f=i<R?label(getv(x,i+1)):0;
         if((f&&f!=p&&f!=p+1)||(d&&d!=p&&d!=p+1))continue;
         if(d!=p+1&&f!=p+1&&(i==R||!(dom[i+1][j]>>(p+1)&1)))continue;
      }
      Key y=put(x,H,p);
      if(i>L)y=put(y,i-1,(z>>4)&15);
      if(i<=R)y=put(y,i,(z>>8)&15);
      int hi=z>>12;
      int gain=(border||hi>1)?0:fee[i][j][hi];
      int u=bound(y,i==H?0:i+1,j+(i==H));
      if(u!=BAD)best=max(best,gain+u);
    }
    if(count>=1450000){cerr<<"memo limit"<<endl;exit(2);}else{tab.emplace(x,best);count++;}
    return best;
 }
};

// marks[b] is the union of features seen on prefixes at most b below the best.
// Per-feature reachability is all we use. Co-occurrence is never inferred.
struct Record{
    int score=-1;
    Key marks[10]={};
    void insert(const Record& other,int points,Key t){
        int v=other.score+points;
        if(score<v){
            int gap=v-score;
            for(int b=9;b>=0;b--)marks[b]=b<gap?0:marks[b-gap];
            score=v;
        }
        int gap=score-v;
        for(int b=gap;b<=9;b++)marks[b]|=other.marks[b-gap]|t;
    }
};
Key features[20][24][2];
int main(){
    int cut,mode;
    cin>>H>>W>>target>>cut>>mode;
    // The top label has a predecessor in the fixed prefix.
    limit_label=5-(mode>>1); mode&=1;
    assert(1<=limit_label && limit_label<=5);
    setup();
    int shift=4*(H+1);
    assert(mode==0 || (mode==1 && shift+7<=64));
    assert(H<=14 && W<=20 && 0<cut && cut<H-1);
    for(int j=0;j<=W;j++)for(int i=0;i<=H;i++){
        dom[i][j]=1;if(j<W&&i<H)cin>>dom[i][j];
        assert(dom[i][j]>0&&dom[i][j]<128);
    }
    for(int j=0;j<=W;j++)for(int i=0;i<=H;i++)
        cin>>fee[i][j][0]>>fee[i][j][1]>>features[i][j][0]>>features[i][j][1];
    assert(cin);
    Slice top(0,cut),bot(cut,H-1);
    unordered_map<Key,Record>A,B;
    A[0].score=0;
    int peak=0;long long total=0;
    for(int j=0;j<=W;j++)for(int i=0;i<=H;i++){
        B.clear();
        for(const auto &[x,prec]:A){ int score=prec.score;
            // Only solutions above target are queried.
            if(score+top.bound(x,i,j)+bot.bound(x,i,j)<=target)continue;
            // a c   Only d is new. This is the last face of a.
            // b d
            int a=getv(x,H),b=i==H?0:getv(x,i),c=i?getv(x,i-1):0;
            for(int m=dom[i][j];m;m&=m-1){
                int d=__builtin_ctz(m),z=mix[a][b][c][d];
                if(z<0)continue;
                int hi=z>>12;
                int val=z&15;
                if(pending(val)){
                    int f=i+1<H?label(getv(x,i+1)):0;
                    if((f&&f!=val&&f!=val+1)||(d&&d!=val&&d!=val+1))continue;
                    if(d!=val+1&&f!=val+1&&(i+1>=H||!(dom[i+1][j]>>(val+1)&1)))continue;
                }
                Key y=put(x,H,z&15);
                if(i)y=put(y,i-1,(z>>4)&15);
                if(i<H)y=put(y,i,(z>>8)&15);

                Key bit=hi<2?features[i][j][hi]:0;
                if(mode) y+=bit<<shift;
                B[y].insert(prec,hi<2?fee[i][j][hi]:0,mode?0:bit);
            }
        }
        A.swap(B);peak=max(peak,int(A.size()));total+=A.size();
        assert(peak<190000);
    }
    cout<<peak<<" "<<total<<" "<<top.count+bot.count<<endl;
    for(const auto& [x,r]:A){
        assert(!(x&((Key(1)<<shift)-1)));
        if(r.score<=target)continue;
        cout<<(x>>shift)<<" "<<r.score;
        if(!mode)for(auto m:r.marks) cout<<" "<<m;
        cout<<endl;
    }
}
