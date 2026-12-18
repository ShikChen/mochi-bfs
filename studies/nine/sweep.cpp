#include <algorithm>
#include <map>
#include <tuple>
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
bool pending(int x){return 1<=x&&x<=4;}
int H,W,dom[20][24],fee[20][24][2],target,tag[20][24][2];

// A settled site carries an extra 8. The low 3 bits are the label.
int mix[16][16][16][8];
void setup(){
 for(int a=0;a<16;a++)for(int b=0;b<16;b++)for(int c=0;c<16;c++)for(int d=0;d<8;d++){
  int lo=99,hi=0;for(int v:{a&7,b&7,c&7,d})if(v)lo=min(lo,v),hi=max(hi,v);
  int up=(hi==lo+1?lo:0);auto mark=[&](int v){return pending(v)&&v==up?v+8:v;};
  mix[a][b][c][d]=pending(mark(a))?-1:mark(b)|(mark(c)<<4)|(mark(d)<<8)|(hi<<12);
 }
}
constexpr int BAD=-10000;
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
struct Step {
    int offset=0,mask=0;
    struct Edge{int no,yes,bonus;};
    vector<Edge> next;
};
Step act[20][24];
struct Cost {
    int start,mask;
    vector<int> table;
};
int main(){
    setup();
    int parent,degree,cut,required;
    if(cin>>H>>W>>target>>cut>>required>>parent>>degree){
        assert(H<=14 && W<=20 && 0<cut && cut<H-1);
        int start=parent;
        vector<Cost> child;
        for(int t=0;t<degree;t++){
            int n;cin>>n;
            Cost c{start,(1<<n)-1,vector<int>(1<<n)};
            for(int i=0;i<(1<<n);i++){
                int v;cin>>v;
                c.table[i]=__builtin_popcount(i)-v;
                assert(v>=0&&v<=__builtin_popcount(i));
            }
            child.push_back(c);start+=n;
        }
        int shift=4*(H+1);
        assert(start<=29);
        for(int j=0;j<=W;j++)for(int i=0;i<=H;i++){
            dom[i][j]=1;if(j<W&&i<H)cin>>dom[i][j];
            assert(dom[i][j]>0&&dom[i][j]<128);
        }
        for(int j=0;j<=W;j++)for(int i=0;i<=H;i++)
            cin>>fee[i][j][0]>>fee[i][j][1]>>tag[i][j][0]>>tag[i][j][1];
        assert(cin);
        // Equal residual child tables share one state. A set bit adds
        // the increment right away, so only parent bits still score provisionally.
        int used=parent;
        for(auto &c:child){
            vector<tuple<int,int,int>> seq;
            for(int j=0;j<=W;j++)for(int i=0;i<=H;i++){
                int flag=((tag[i][j][0]|tag[i][j][1])>>c.start)&c.mask;
                if(flag)seq.emplace_back(i,j,flag);
            }
            int n=seq.size();assert((1<<n)==c.mask+1);
            vector<int> id(1<<n), value(1<<n);
            for(int b=0;b<=c.mask;b++){
                int x=0;
                for(int k=0;k<n;k++)if(b>>k&1)x|=get<2>(seq[k]);
                value[b]=__builtin_popcount(x)-c.table[x];
            }
            int bits=0;
            for(int k=n-1;k>=0;k--){
                auto [i,j,flag]=seq[k];
                auto &a=act[i][j];
                assert(a.next.empty());
                map<tuple<int,int,int>,int> merge;
                for(int q=0;q<(1<<k);q++){
                    int u=q+(1<<k),d=value[u]-value[q];
                    assert(0<=d&&d<=1);
                    auto t=make_tuple(id[q],id[u],d);
                    auto [it,added]=merge.emplace(t,int(a.next.size()));
                    if(added)a.next.push_back({id[q],id[u],d});
                    id[q]=it->second;
                }
                while((1<<bits)<int(a.next.size()))bits++;
            }
            assert(id[0]==0&&value[0]==0);
            for(auto [i,j,f]:seq){act[i][j].mask=(1<<bits)-1;act[i][j].offset=used;}
            used+=bits;
        }
        // A required row uses the high bit to record a chosen site of label 1.
        assert(shift+used+(required>=0)<=64 && required<H);
        Slice top(0,cut),bot(cut,H-1);
        unordered_map<Key,int>A,B;
        A[0]=0;
        int peak=0;
        long long total=0;
        for(int j=0;j<=W;j++)for(int i=0;i<=H;i++){
            B.clear();
            for(auto [x,score]:A){
                // score includes one provisional point for each marked parent bit.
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
                    int t=hi<2?tag[i][j][hi]:0;
                    int gain=hi<2?fee[i][j][hi]:0;
                    auto &a=act[i][j];
                    if(!a.next.empty()){
                        int p=(x>>shift>>a.offset)&a.mask;
                        auto [no,yes,diff]=a.next.at(p);
                        if(t)gain+=diff-1;
                        y^=Key(p^(t?yes:no))<<shift<<a.offset;
                    }else y|=Key(t)<<shift;
                    if(i==required && d==1)y|=Key(1)<<63;
                    auto &best=B[y];best=max(best,score+gain);
                }
            }
            A.swap(B);
            peak=max(peak,int(A.size()));total+=A.size();if(peak>900000){cerr<<"peak "<<peak<<endl;exit(2);}
        }
        // Every parent request is initialized to a safe zero excess.
        vector<int> extra(1<<parent);
        for(auto [x,score]:A){
            assert((x&((Key(1)<<shift)-1))==0);
            Key main=x;
            if(required>=0){
                if(!(x>>63))continue;
                main^=Key(1)<<63;
            }
            int flags=main>>shift,possible=score-target;
            if(possible<=0)continue;
            assert(flags>=0&&flags<(1<<parent));
            extra[flags]=max(extra[flags],possible);
        }
        // Propagate to all parent queries. An unrequested positive bit costs one.
        for(int b=1;b<(1<<parent);b*=2)for(int q=0;q<(1<<parent);q++)if(!(q&b)){
            auto &x=extra[q], &y=extra[q+b];
            y=max(y,x);x=max(x,y-1);
        }
        cout<<peak<<" "<<total<<" "<<top.count+bot.count;
        for(int v:extra)cout<<" "<<v;
        cout<<endl;
    }
}
