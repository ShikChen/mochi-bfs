#include "bounds.h"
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
int decode(U z){return (z&31)==0?0:(z&28)?(z>>2)&7:8;}
struct V{
 int bits=0,lim=0;
 int pre=0;bool keep=false; int orig=0,mask=1,slot=-1;
 bool seen=false;
 vector<int> future;
 bool free()const{return mask&(mask-1);}
};


int main(int argc,char**argv){
 Table A,B;
 int q,L,I,J;cin>>q>>L>>I>>J;assert(cin&&q>=0&&q<4); int kind=atoi(argv[3]);assert(argc>=4&&kind>=0&&kind<=3);
 V g[40][40];int i,j;
 for(int i=1;i<=14;i++)for(int j=1;j<=19;j++){
    auto &t=g[i][j];cin>>t.orig>>t.mask>>t.pre;
    t.bits=t.mask==1?2:34-__builtin_clz(31-__builtin_clz(t.mask));t.lim=(1<<t.bits)-1;assert(cin&&t.mask>0&&t.mask<(1<<20)&&(!t.free()||t.mask<1024));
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



 int N,T,E;cin>>N>>T>>E;
 bool mark[40][40]={};
 vector<array<V*,4>> relevant;
 for(int n=0;n<N+T+E;n++){
    cin>>i>>j;assert(cin);
    mark[i][j]=n<N;
    relevant.push_back({&g[i-1][j-1],&g[i-1][j],&g[i][j-1],&g[i][j]});
 }
 int cap=atoi(argv[6]);assert(cap>=0&&cap<=50);
 auto highmask=[](V*t){return U(t->lim&~7)<<t->slot;};
 int peak=0;long long visits=0;
 vector<V*> live=ins;int space=0;
 for(V*t:live)t->slot=space,space+=t->bits;
 bool early=argc>7 && string(argv[7])=="head";
 bool late=argc>7 && string(argv[7])=="tail";
 assert((!early&&!late)||q==3);
 bool cut=false;
 if(!late&&I){
       ifstream f(argv[2],ios::binary);assert(f);U z;
       while(f.read((char*)&z,8)){
         uint32_t score;
         if(kind==2){f.read((char*)&score,4);assert(f);}else{score=z;z>>=32;}
         U h=0;bool valid=true;
         for(int i=0;i<I;i++){
             U v=(z>>(5*i))&31;
             if(v!=3){if(!((ins[i]->mask>>(v>>2))&1)){valid=false;break;}h|=v<<ins[i]->slot;}
         }
         if(valid){
           if(argc>4 && int(( ((z&1023)*0x9e3779b97f4a7c15ULL)>>32 )%atoi(argv[4]))!=atoi(argv[5]))continue;
           int plain=0;for(int t=0;t<4;t++)plain=max(plain,int((score>>(8*t))&255));assert(plain>0);
           int lost=0,upper=0,id=0;
           for(auto& group:relevant){
               U bits=0;
               for(V*t:group)if(t->free()&&t->seen)bits|=highmask(t);
               if(id>=N&&id<N+T)upper+=(h&bits)!=0;else lost+=(h&bits)!=0;id++;
           }
           assert(plain>10);
           // The upper block loses at least three sites in the inner patch
           // as well as the boundary sites blocked by the input angles.
           int upperSize=q==3?34:33;
           int offset=q==3?4:3;
           lost+=max({offset,3+upper,upperSize+1-plain})-offset;
           if(lost<=cap){
              A.add(h,Pack{(unsigned char)plain,(unsigned char)lost});
           }
         }
       }
 }else assert(late);
 for(int z=0;z<L;z++){
    if((early||late)&&xy[z]==make_pair(9,14)){
        assert(!cut&&live.size()==8);
        cut=true;
        vector<V*> common={&g[8][13]};
        for(int x=8;x<=14;x++)common.push_back(&g[x][14]);
        for(auto t:common)assert(t->seen&&find(live.begin(),live.end(),t)!=live.end()&&!t->future.empty());
        if(early){
           ofstream out(argv[1],ios::binary);assert(out);
           cout<<argv[1]<<" states "<<A.size;
           int top=0;
           A.each([&](U k,Pack v){
               U code=0;
               for(int i=0;i<8;i++)code|=((k>>common[i]->slot)&common[i]->lim)<<(6*i);
               top=max(top,int(v.score)-1);
               static_assert(sizeof(Pack)==2);
               out.write((char*)&code,6);out.write((char*)&v,2);
           });
           out.close();assert(out);
           cout<<" best "<<top<<" peak "<<peak<<" visits "<<visits<<" cpu "<<double(clock())/CLOCKS_PER_SEC<<endl;
           return 0;
        }
        assert(late&&A.size==0&&argc>8);
        for(int u=8;u<argc;u++){
            ifstream in(argv[u],ios::binary);assert(in);
            U code=0;
            while(in.read((char*)&code,6)){
                Pack v;in.read((char*)&v,2);assert(in&&v.score&&v.loss<=cap);
                U k=0;
                for(int i=0;i<8;i++){
                    int x=code>>(6*i)&63;
                    assert(x<=common[i]->lim);
                    k|=U(x)<<common[i]->slot;
                }
                A.add(k,v);
            }
            assert(in.eof()&&in.gcount()==0);
        }
        cerr<<"combined "<<A.size<<endl;
    }
    auto &f=faces[z];
    int shift[4],v[4]={},fresh[4],fn=0;
    int old[4]={};U drop=0;
    struct Mask{
       int init,n;
       int s[3],m[3]; // read already assigned sites
       int possible(int k,U key)const{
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
       if(!t.free()){shift[a]=-1;v[a]=t.orig;continue;}
       if(!t.seen){
          fresh[fn++]=a;t.seen=true;
          t.slot=space;space+=t.bits;live.push_back(&t);assert(space<=64);
       }else old[a]=1;
       shift[a]=t.slot;
       assert(t.future.front()==z);t.future.erase(t.future.begin());
       if(!t.keep&&t.future.empty())drop|=U(t.lim)<<shift[a];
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
            h.init=255;
            for(V*t:{&g[ii-1][jj-1],&g[ii-1][jj],&g[ii][jj-1],&g[ii][jj]})if(t!=v){
               if(t->free()&&t->seen){h.m[h.n]=t->lim;h.s[h.n++]=t->slot;}
               else h.init|=t->mask;
            }
         }
       }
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
    U keepbits=~drop;
    pair<U,U> due[16];int ndue=0;
    for(auto &group:relevant){
        U now=0,past=0;
        for(auto t:group)if(t->free()&&t->seen){
            bool fresh_here=false;
            for(int a=0;a<fn;a++)if(f[fresh[a]]==t)fresh_here=true;
            // If the face has a newly assigned corner, its other assigned
            // variable corners are still live (or are retained for the seam).
            if(fresh_here)now|=highmask(t);
            else past|=highmask(t);
        }
        if(now)due[ndue++]={now,past};
    }
    assert(ndue<=16);
    bool check_zero=mark[xy[z].first][xy[z].second];
    auto walk=[&](auto&&self,U key,Pack val,int ct)->void{
        if(ct){
           int a=fresh[ct-1];
           for(unsigned u=f[a]->mask;u;u&=u-1){
              int k=__builtin_ctz(u);v[a]=k;
              self(self,key|(U(4*k)<<shift[a]),val,ct-1);
           }
           return;
        }
        Face p=match(v[0],v[1],v[2],v[3]);
        int lost=check_zero&&!(v[0]|v[1]|v[2]|v[3]);
        for(int a=0;a<ndue;a++)lost+=bool(key&due[a].first)&&!(key&due[a].second);
        val.loss+=lost;if(val.loss>cap)return;
        if(xy[z]==(q==1?make_pair(10,8):make_pair(9,13))){
           int a=v[0],b=v[1];
           if(a==9||b==9){
              if((a%9)||(b%9))return;
              val.score+=2;
           }
        }
        for(int a=0;a<4;a++)if(shift[a]>=0&&v[a]&&v[a]!=9){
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
        if(drop)key=packbits(key,keepbits);
        val.score+=p.score; B.add(key,val);
    };
    visits+=A.size;
    A.each([&](U key,Pack val){
        for(int e=0;e<4;e++)if(old[e])v[e]=int((key>>shift[e]&f[e]->lim)>>2);
        walk(walk,key,val,fn);
    });
    vector<V*> next;
    space=0;
    for(auto t:live)if(t->keep||!t->future.empty()){
        next.push_back(t);t->slot=space;space+=t->bits;
    }
    assert(space<=60);live.swap(next);
    swap(A,B);peak=max(peak,A.size);
    if(getenv("TRACE"))cerr<<z<<" "<<xy[z].first<<" "<<xy[z].second<<" "<<space<<" "<<fn<<" "<<A.size<<" "<<double(clock())/CLOCKS_PER_SEC<<"\n";
 }
 assert(!early&&(!late||cut));assert(live.size()==outs.size());
 for(auto t:outs)assert(t->seen&&t->future.empty());
 A.each([&](U k,Pack val){
    U z=0;
    for(int i=0;i<J;i++){
        auto h=(k>>outs[i]->slot)&outs[i]->lim;
        if(!h)continue;
        if(h>=32&&!(h&1))return;
        z|=(h&31)<<(5*i);
    }
    B.add(z,val);
 });
 ofstream f(argv[1],ios::binary);assert(f);
 cout<<argv[1]<<" states "<<B.size;
 int top=0;
 B.each([&](U k,Pack val){
    uint32_t raw=val.score;top=max(top,int(raw)-1);
    f.write((char*)&k,8);f.write((char*)&raw,4);
 });
 assert(f);
 cout<<" best "<<top<<" peak "<<peak<<" visits "<<visits<<" cpu "<<double(clock())/CLOCKS_PER_SEC<<endl;
}
