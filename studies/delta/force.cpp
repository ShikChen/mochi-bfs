#include "logic.h"
struct V{
 int pre=0;bool keep=false; int orig=0,mask=1,slot=-1;
 bool seen=false;
 vector<int> future;
 bool free()const{return mask&(mask-1);}
};


int main(int argc,char**argv){
 Table A,B;
 int q,L,I,J;cin>>q>>L>>I>>J;assert(cin&&q>=0&&q<4); int kind=atoi(argv[3]);assert(argc==4&&kind>=0&&kind<=3);
 V g[40][40];int i,j;
 for(int i=1;i<=14;i++)for(int j=1;j<=19;j++){
    auto &t=g[i][j];cin>>t.orig>>t.mask>>t.pre;
    assert(cin&&t.mask>0&&t.mask<(1<<20)&&(!t.free()||t.mask<256));
 }
 vector<V*> ins,outs;
 for(int u=0;u<I+J;u++){
    cin>>i>>j;V&t=g[i][j];assert(t.free());
    if(u<I){t.seen=true;t.slot=u;ins.push_back(&t);}
    else {t.keep=true;outs.push_back(&t);}
 }
 vector<array<V*,4>> faces;
 vector<pair<int,int>> xy;
 for(int z=0;z<L;z++){
    cin>>i>>j;assert(cin&&1<=i&&i<=15&&1<=j&&j<=20);xy.emplace_back(i,j);
    faces.push_back({&g[i-1][j-1],&g[i-1][j],&g[i][j-1],&g[i][j]});
    for(V*t:faces.back())if(t->free())t->future.push_back(z);
 }


 int peak=0;long long visits=0;
 int used=(1<<I)-1;
 if(I){
    assert(argc>2);
    for(int p=2;p<3;p++){
       ifstream f(argv[p],ios::binary);assert(f);U z;
       while(f.read((char*)&z,8)){
         Pack score=z&0xffffffffu;z>>=32; if(kind>=2)score&=65535;
         bool ok=true;
         for(int i=0;i<I;i++){
            int k=(z>>(5*i+2))&7;
            if(!(ins[i]->mask&(1<<k))){ok=false;break;}
            if(k==7&&ins[i]->pre)z|=1ULL<<(5*i);
         }
         if(ok)A.add(z,score);
       }
    }
 }else A.add(0,1u<<(8*kind));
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
       if(!t.keep&&t.future.empty())drop|=31ULL<<shift[a];
    }
    for(int a=0;a<4;a++){
       if(shift[a]<0)continue;
       if(f[a]->keep){
         if(q%2==0)continue;
         int jj=(q==1?10:11);
         for(int ii=xy[z].first-1;ii<=xy[z].first+1;ii++){
            if(ii<(q==1?10:9)||ii>15)continue;
            V *v=f[a];
            if(v!=&g[ii-1][jj-1]&&v!=&g[ii-1][jj]&&v!=&g[ii][jj-1]&&v!=&g[ii][jj])continue;
            Mask&h=prom[a][fc[a]++];
            h.init=63;
            for(V*t:{&g[ii-1][jj-1],&g[ii-1][jj],&g[ii][jj-1],&g[ii][jj]})if(t!=v){
               if(t->free()&&t->seen)h.s[h.n++]=5*t->slot;
               else h.init|=t->mask;
            }
         }
       }
       for(int id:f[a]->future){
           Mask &h=prom[a][fc[a]++];
           for(V *t:faces[id])if(t!=f[a]){
             if(t->free()&&t->seen)h.s[h.n++]=5*t->slot;
             else h.init|=t->mask;
           }
           h.init|=1; // omitting incompatibility with unassigned/fixed sites is safe
       }
       assert(fc[a]<=3);if(!fc[a]&&!f[a]->keep)used^=1<<f[a]->slot;
    }
    int from=-1,to=0;
    if(used&(1<<11)){
        from=55;to=5*__builtin_ctz(~used);assert(to<55);
        for(auto&r:g)for(auto&t:r)if(t.slot==11&&(t.keep||t.future.size()))t.slot=to/5;
        used^=(1<<11)|(1<<(to/5));
    }


    auto walk=[&](auto&&self,U key,Pack val,int ct)->void{
        if(ct){
           int a=fresh[ct-1];
           for(unsigned u=f[a]->mask;u;u&=u-1){
              int k=__builtin_ctz(u);if(k&&f[a]->pre==2)continue;v[a]=k;
              self(self,key|(U(4*k+(k?(f[a]->pre&&k==7):3))<<shift[a]),val,ct-1);
           }
           return;
        }
        Face p=match(v[0],v[1],v[2],v[3]);
        for(int a=0;a<4;a++)if(shift[a]>=0&&v[a]){
           int b=shift[a],k=v[a],q=p.flags(k);
           key|=U(q)<<b;
           int done=(key>>b)&3;
           if(done!=3&&(!f[a]->keep||I>0)){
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


        B.add(key,p.score?increase(val):val);
    };
    visits+=A.size;
    A.each([&](U key,Pack val){
        for(int e=0;e<4;e++)if(old[e])v[e]=(key>>(shift[e]+2))&7;
        walk(walk,key,val,fn);
    });
    swap(A,B);peak=max(peak,A.size);
    assert(A.size);
    if(getenv("TRACE"))cerr<<z<<" "<<xy[z].first<<" "<<xy[z].second<<" "<<__builtin_popcount(used)<<" "<<fn<<" "<<A.size<<" "<<double(clock())/CLOCKS_PER_SEC<<"\n";
 }
 int seen=0;
 for(auto t:outs){assert(t->seen&&t->future.empty());seen|=1<<t->slot;}
 assert(seen==used);
 ifstream prev(argv[1],ios::binary);U d;
 if(prev){
    while(prev.read((char*)&d,8)){
       if(I){Pack v;prev.read((char*)&v,4);assert(prev);B.add(d,v);}
       else B.add(d>>32,Pack(d));
    }
    prev.close();
 }
 A.each([&](U k,Pack val){
    U z=0;
    for(int i=0;i<J;i++)z|=((k>>(5*outs[i]->slot))&31)<<(5*i);
    B.add(z,val);
 });
 ofstream f(argv[1],ios::binary);assert(f);
 cout<<argv[1]<<" states "<<B.size;
 int top=0;
 B.each([&](U k,Pack val){
    top=max(top,best(val)-1);
    assert(k<(1ULL<<35));
    if(I==0){assert(k<(1ULL<<32));U z=(k<<32)|val;f.write((char*)&z,8);}
    else { f.write((char*)&k,8); f.write((char*)&val,4); }
 });
 assert(f);
 cout<<" best "<<top<<" peak "<<peak<<" visits "<<visits<<" cpu "<<double(clock())/CLOCKS_PER_SEC<<endl;
}
