#include "fam.h"
using Wide=__uint128_t;
struct V{
 int mask=1,bits=0,lim=0,slot=-1,seam=-1;
 bool seen=false;
 vector<int> future;
 bool free()const{return mask&(mask-1);}
};
int main(){
 Table A,B;
 int s,a,budget;cin>>s>>a>>budget;
 V g[16][12]; // Column t stores |j|/2 + 1.
 for(int x=1;x<=14;x++)for(int y=1;y<=10;y++){
    V &t=g[x][y];cin>>t.mask;
    assert(cin&&t.mask>0&&(t.mask==512||(t.mask&1&&t.mask<512)));
    if(y==1&&x>=9){t.seam=6*(x-9)+16;assert(t.mask!=512);}
    if(t.free())t.bits=34-__builtin_clz(31-__builtin_clz(t.mask)),t.lim=(1<<t.bits)-1;
 }
 vector<array<V*,4>>faces;
 vector<pair<int,int>> xy;
 vector<int> kind;
 int L;cin>>L;
 for(int z=0;z<L;z++){
    int x,y,c;cin>>x>>y>>c;
    assert(cin&&x>0&&x<=15&&y>=1&&y<=10&&c>=0&&c<=4);
    xy.emplace_back(x,y);kind.push_back(c);
    faces.push_back({&g[x-1][y],&g[x-1][y+1],&g[x][y],&g[x][y+1]});
    for(V*t:faces.back())if(t->free())t->future.push_back(z);
 }
 vector<V*>live;int space=0,peak=0;long long visits=0;
 auto cost=[](U state){return max(0,int(state&15)-3)+max(0,int(state>>4&15)-4)+max(0,int(state>>8&15)-2)+int(state>>12&15);};
 auto fee=[](int c){return c?1<<((c-1)*4):0;};
 auto highmask=[](V*t){return Wide(t->lim&~7)<<t->slot;};
 A.add(0,0,1);
 for(int z=0;z<L;z++){
    auto &f=faces[z];
    int shift[4],v[4]={},fresh[4],fn=0;
    int old[4]={};Wide drop=0;
    struct Mask{
       int init,n;
       int s[3],m[3]; // read already assigned sites
       int possible(int k,Wide key)const{
          unsigned p=1u<<k,lo=1|(p>>1),hi=1|p|(p<<1);
          int any=init;
          bool below=init&lo,above=init&hi;
          for(int a=0;a<n;a++){
             int u=1<<((key>>s[a]&m[a])>>2);any|=u;
             below&=bool(u&lo);above&=bool(u&hi);
          }
          return int(above&&((p<<1)&any))+2*int(below&&((p>>1)&any));
       }
    };
    Mask prom[4][3]={};int fc[4]={};
    for(int a=0;a<4;a++){
       V &t=*f[a];
       if(!t.free()){shift[a]=-1;v[a]=__builtin_ctz(t.mask);continue;}
       if(!t.seen){
          fresh[fn++]=a;t.seen=true;
          t.slot=space;space+=t.bits;live.push_back(&t);assert(space<=118);
       }else old[a]=1;
       shift[a]=t.slot;
       assert(t.future.front()==z);t.future.erase(t.future.begin());
       if(t.future.empty())drop|=Wide(t.lim)<<shift[a];
    }
    for(int a=0;a<4;a++){
       if(shift[a]<0)continue;
       for(int id:f[a]->future){
           Mask &h=prom[a][fc[a]++];
           for(V *t:faces[id])if(t!=f[a]){
             if(t->free()&&t->seen){h.m[h.n]=t->lim;h.s[h.n++]=t->slot;}
             else h.init|=t->mask;
           }
           h.init|=1; // omitting incompatibility with unassigned/fixed sites is safe
       }
       assert(fc[a]<=3);
    }
    Wide keepbits=~drop;
    struct Due{Wide now,past;int charge;}due[16];
    int ndue=0;
    for(int i=z;i<L;i++)if(kind[i]){
        Wide now=0,past=0;
        for(auto t:faces[i])if(t->free()&&t->seen){
            bool isNew=false;
            for(int a=0;a<fn;a++)if(f[fresh[a]]==t)isNew=true;
            if(isNew)now|=highmask(t);else past|=highmask(t);
        }
        if(now)due[ndue++]={now,past,fee(kind[i])};
    }
    assert(ndue<=16);
    // A centre contributes once, at the first adjacent label >=2,
    // or on completion if all four corners are empty.
    assert(ndue<=9&&budget==2);
    int charge=fee(kind[z]);
    auto walk=[&](auto&&self,Wide key,U state,U val,int ct)->void{
        if(ct){
           int a=fresh[ct-1];
           for(unsigned u=f[a]->mask;u;u&=u-1){
              int k=__builtin_ctz(u);v[a]=k;
              self(self,key|(Wide(4*k)<<shift[a]),state,val,ct-1);
           }
           return;
        }
        Face p=match(v[0],v[1],v[2],v[3]);
        if(!(v[0]|v[1]|v[2]|v[3]))state+=charge;
        for(int a=0;a<ndue;a++)if((key&due[a].now)&&!(key&due[a].past))state+=due[a].charge;
        if(cost(state)>budget)return;
        for(int a=0;a<4;a++)if(shift[a]>=0&&v[a]){
           int b=shift[a],k=v[a],q=p.flags(k);
           key|=Wide(q)<<b;
           int done=(key>>b)&3;
           if(f[a]->seam>=0){
              if(f[a]->future.empty())state|=U(k*4+done)<<f[a]->seam;
              continue;
           }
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
        if(drop){
           Wide moved=packbits(U(key),U(keepbits));
           if(key>>64)moved|=Wide(packbits(U(key>>64),U(keepbits>>64)))<<__builtin_popcountll(U(keepbits));
           key=moved;
        }
        assert(!(key>>64));
        // Store differences from U minus forced losses.
        bool changed=charge ? !p.score : bool(p.score);
        B.add(key,state,changed ? cons(z+1,0,val) : val);
    };
    visits+=A.size;
    A.each([&](U key,U state,U val){
        for(int e=0;e<4;e++)if(old[e])v[e]=int((key>>shift[e]&f[e]->lim)>>2);
        walk(walk,key,state,val,fn);
    });
    vector<V*>next;
    space=0;
    for(auto t:live)if(!t->future.empty()){
        next.push_back(t);t->slot=space;space+=t->bits;
    }
    assert(space<=64);live.swap(next);
    swap(A,B);peak=max(peak,A.size);
    if(getenv("TRACE"))cerr<<z<<" "<<xy[z].first<<" "<<xy[z].second<<" "<<space<<" "<<fn<<" "<<A.size<<" "<<total<<" "<<double(clock())/CLOCKS_PER_SEC<<"\n";
 }
 assert(live.empty());
 cerr<<s<<' '<<a<<" final "<<A.size<<" peak "<<peak<<" visits "<<visits<<" cpu "<<double(clock())/CLOCKS_PER_SEC<<endl;
 cerr<<"DD "<<total<<endl;
 serial[1]=1;
 vector<pair<U,int>> outputs;
 A.each([&](U k,U state,U val){
    assert(!k);emit(val);outputs.emplace_back(state,serial[val]);
 });
 cout<<"0 0 0\n";
 for(auto [z,id]:outputs)cout<<z<<' '<<id<<'\n';
}
