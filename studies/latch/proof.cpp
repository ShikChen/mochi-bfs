#include <algorithm>
#include <cassert>
#include <array>
#include <cstdint>
#include <iostream>
#include <fstream>
#include <random>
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
#include <iomanip>
#include <cstdlib>
#include <string>
using namespace std;

// mode 0 computes a maximum. Mode 1 also tracks distinguished sites over
// all ties. Mode 2 keeps a predecessor graph for listing half-board labels.
constexpr unsigned space=17000000;
template<int mode>struct Table{
 static constexpr int bits=mode==2?20:22, sz=1<<bits;
 vector<U> d=vector<U>(sz),b=vector<U>(sz/64),info=vector<U>(mode==1?sz:0);
 vector<unsigned> id=vector<unsigned>(mode==2?sz:0);
 vector<U>*tr=nullptr;
 int size=0;
 void add(U k,int value,U more=0,int pat=0){
   assert(value>0&&value<256&&k<(1ULL<<56));
   auto v=(k^(k>>30))*0xbf58476d1ce4e5b9ULL;
   v=(v^(v>>27))*0x94d049bb133111ebULL;v^=v>>31;
   int h=v>>(64-bits);
   while(d[h] && (d[h]>>8)!=k)h=(h+1)&(sz-1);
   if(!d[h]){
     if(size>=sz*3/4){cerr<<"overflow\n";exit(2);}
     ++size;b[h>>6]|=1ULL<<(h&63);
   }
   if constexpr(mode==0){
     d[h]=max(d[h],(k<<8)+value);
   }else if constexpr(mode==1){
   U fresh=(k<<8)+value;
   if(d[h]<fresh)d[h]=fresh,info[h]=more;
   else if(d[h]==fresh){
     U a=info[h];
     info[h]=((a|more)&((1ULL<<48)-1))|(min((a>>48)&255,(more>>48)&255)<<48)|(max(a>>56,more>>56)<<56);
   }
   }else{
     U data=(k<<8)+value;
     if(data<d[h])return;
     bool same=data==d[h];
     unsigned tie=same?id[h]:0;
     if(same || !d[h]){
        assert(tr->size()<space);
        id[h]=tr->size();tr->push_back(0);
     }
     assert(pat<(1<<12));
     (*tr)[id[h]]=more|(U(tie)<<25)|(U(pat)<<50);
     d[h]=data;
   }
 }
};
struct V{
 int tag=-1; int orig=0,mask=1,slot=-1;
 bool seen=false;
 vector<int> future;
 bool free()const{return mask&(mask-1);}
};

template<int mode>int solve(int side){
 Table<mode> A,B;
 constexpr int sz=Table<mode>::sz;
 vector<U> tr(1);
 if(mode==2){tr.reserve(space);A.tr=B.tr=&tr;}
 int n,m,K,L;cin>>n>>m>>K>>L;
 assert(n==14&&m==19&&L<=300&&K==(mode==2?6:7));
 V g[40][40];int i,j;
 for(int r=0;r<n*m;r++){
    cin>>i>>j;V &t=g[i][j];cin>>t.orig>>t.mask;assert(cin&&t.mask>0&&(!t.free()||t.mask<256));
 }
 for(int a=0;a<7;a++)g[a+8][10].tag=a;
 g[8][5].tag=7;g[9][5].tag=8;g[9][6].tag=9;
 g[7][15].tag=10;g[8][15].tag=11;g[8][14].tag=12;
 vector<array<V*,4>> faces;
 vector<pair<int,int>> xy;
 for(int z=0;z<L;z++){
    cin>>i>>j;assert(cin&&1<=i&&i<=15&&1<=j&&j<=20);xy.emplace_back(i,j);
    faces.push_back({&g[i-1][j-1],&g[i-1][j],&g[i][j-1],&g[i][j]});
    for(V*t:faces.back())if(t->free())t->future.push_back(z);
 }

 vector<vector<V*>> order(L);
 int peak=0;long long visits=0;
 A.add(0,1);int used=0;
 for(int z=0;z<L;z++){
    auto &f=faces[z];
    int shift[4],v[4]={},fresh[4],fn=0;
    int old[4]={};U drop=0;
    struct Mask{
       int init,n;
       int s[3]; // read already assigned sites
       int possible(int k,U key)const{
          unsigned p=1u<<k,lo=1|(p>>1),hi=1|p|(p<<1);
          int any=init;
          bool below=init&lo,above=init&hi;
          for(int a=0;a<n;a++){
             int u=1<<((key>>(s[a]+2))&7);any|=u;
             below&=bool(u&lo);above&=bool(u&hi);
          }
          return int(above&&((p<<1)&any))+2*int(below&&((p>>1)&any));
       }
    };
    Mask prom[4][3]={};int fc[4]={};
    for(int a=0;a<4;a++){
       V &t=*f[a];
       if(!t.free()){shift[a]=-1;v[a]=t.orig;continue;}
       if(!t.seen){
          fresh[fn++]=a;t.seen=true;
          t.slot=__builtin_ctz(~used);used|=1<<t.slot;
       }else old[a]=1;
       shift[a]=5*t.slot;assert(shift[a]<=55);
       assert(t.future.front()==z);t.future.erase(t.future.begin());
       if(t.future.empty())drop|=31ULL<<shift[a];
    }
    for(int a=0;a<4;a++){
       if(shift[a]<0)continue;
       for(int id:f[a]->future){
           Mask &h=prom[a][fc[a]++];
           for(V *t:faces[id])if(t!=f[a]){
             if(t->free()&&t->seen)h.s[h.n++]=5*t->slot;
             else h.init|=t->mask;
           }
           h.init|=1; // omitting incompatibility with unassigned/fixed sites is safe
       }
       if(!fc[a])used^=1<<f[a]->slot;
    }
    int from=-1,to=0;
    if(used&(1<<11)){
        from=55;to=5*__builtin_ctz(~used);assert(to<55);
        for(auto&r:g)for(auto&t:r)if(t.slot==11&&t.future.size())t.slot=to/5;
        used^=(1<<11)|(1<<(to/5));
    }

    if(mode==2)for(int q=0;q<fn;q++)order[z].push_back(f[fresh[q]]);
    auto walk=[&](auto&&self,U key,int val,U extra,int ct)->void{
        if(ct){
           int a=fresh[ct-1];
           for(unsigned u=f[a]->mask;u;u&=u-1){
              int k=__builtin_ctz(u);v[a]=k;
              int q=mode==1?f[a]->tag:-1;
              U seen=extra;
              if(q>=0 && (k||q>=7))seen|=1ULL<<(q+(k?0:6));
              self(self,key|(U(4*k+(k?(mode!=2&&k==7)+2*(q>=0):3))<<shift[a]),val,seen,ct-1);
           }
           return;
        }
        Face p=match(v[0],v[1],v[2],v[3]);
        for(int a=0;a<4;a++)if(shift[a]>=0&&v[a]){
           int b=shift[a],k=v[a],q=p.flags(k);
           key|=U(q)<<b;
           int done=(key>>b)&3;
           if(done!=3){
             if(!fc[a]||(!done&&fc[a]==1))return;
             int opt=done,cnt=0;
             for(int e=0;e<fc[a];e++){
               auto &h=prom[a][e];int ok=h.possible(k,key);
               opt|=ok;cnt+=ok!=0;
             }
             if(opt!=3||(!done&&cnt<2))return;
           }
        }
        key&=~drop;
        if(from>=0)key=(key&((1ULL<<55)-1))|((key>>55)<<to);

        if constexpr(mode==2){
           int pat=0;for(int q=0;q<fn;q++)pat|=v[fresh[q]]<<(3*q);
           B.add(key,val+p.score,extra,pat);
        }else if constexpr(mode==1){
           auto [x,y]=xy[z];
           if(y<=10&&p.score)extra+=(1ULL<<48)+(1ULL<<56);
           B.add(key,val+p.score,extra);
        }else B.add(key,val+p.score);
    };
    visits+=A.size;
    for(int a=0;a<sz/64;a++)if(A.b[a]){
        for(U u=A.b[a];u;u&=u-1){
           int w=a*64+__builtin_ctzll(u);
           U d=A.d[w];A.d[w]=0;
           U key=d>>8;
           for(int e=0;e<4;e++)if(old[e])v[e]=(key>>(shift[e]+2))&7;
           walk(walk,key,d&255,mode==1?A.info[w]:(mode==2?A.id[w]:0),fn);
        }
        A.b[a]=0;
    }
    A.size=0;swap(A,B);assert(A.size);
    peak=max(peak,A.size);

 }
 assert(A.size==1&&A.d[0]>0);
 if constexpr(mode==1){
   U t=A.info[0];
   auto show=[&](int start,int cnt){for(int i=0;i<cnt;i++)cout<<((t>>(start+i))&1);};
   cout<<"left min "<<((t>>48)&255)<<" max "<<(t>>56)<<" seam ";
   show(0,7);cout<<" gate occupied ";show(7,6);cout<<" empty ";show(13,6);cout<<endl;
   assert((t>>48)==63*257 && (t&127)==0 && ((t>>7)&63)==27 && ((t>>13)&63)==36);
 }else if constexpr(mode==2){
 long long count=0;
 auto emit=[&](auto&&self,int z,int t)->void{
    if(z<0){
       if(++count>200000){cerr<<"many"<<endl;exit(3);}
       for(int i=1;i<=n;i++)for(int j=1;j<=m;j++)if((j<10)==(side==0)&&j!=10)cout<<"0123456789ABCDEFGHI"[g[i][j].orig];
       cout<<"\n";
       return;
    }
    while(t){
        U v=tr[t];int pat=v>>50;
        for(V*u:order[z]){u->orig=pat&7;pat>>=3;}
        self(self,z-1,v&((1u<<25)-1));
        t=(v>>25)&((1u<<25)-1);
    }
 };
 emit(emit,L-1,A.id[0]);

   cerr<<"half "<<side<<" tied paths "<<count<<" "<<flush;
   assert(count==2772);
 }
 auto &out=mode==2?cerr:cout;
 out<<"score "<<A.d[0]-1<<" peak "<<peak<<" visits "<<visits<<endl;
 return A.d[0]-1;
}
int main(int argc,char**argv){
 assert(argc==2);
 string op=argv[1];
 if(op=="left"||op=="right"){
    int side=op=="right";int result=solve<2>(side);
    assert(result==(side?68:63));
 }else{
    assert(op.size()==2);
    int a=op[0]-48,b=op[1]-48;
    assert(0<=a&&a<4&&0<=b&&b<4);
    cout<<"gates "<<op<<" "<<flush;
    int res=op=="22"?solve<1>(0):solve<0>(0);
    assert(op=="22"?res==131:res<131);
 }
}
