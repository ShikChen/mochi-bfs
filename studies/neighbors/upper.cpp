// Check transfers through all active age-4 cells and both sizes of windows.
// g++ -O3 -std=c++17 upper.cpp -o upper && ./upper < proof.txt
#include <algorithm>
#include <string>
#include <fstream>
#include <cassert>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <vector>
#include <numeric>
#ifdef NDEBUG
#error Keep assertions enabled.
#endif
using namespace std;
using I=long long;
bool limited=false, dump=false, allowed[65536];
ostream &report(){return dump?cerr:cout;}
const I INF=1000000000000000LL;
struct Weight {I main,tip,p[4];};
I bias[256],marked[4096][12],scale,lambdaC,cap,older,extra,fee[16][256],slab[4096],V[256];
Weight wt[256];
// Additional charges based on the order in which covering centers first appear.
I birth[256][2],alpha[16][256],rootfee[16][256];
I all_paths,wire[3][9];
I chi[256][2],betaVal[256][8],ext[65536];
unsigned reach5[36];
I read_number(){
    I x;
    cin>>x;
    assert(cin && x>=-10000000000000LL && x<=10000000000000LL);
    return x;
}
void load(){
    scale=read_number(); lambdaC=read_number();
    cap=read_number();older=read_number();extra=read_number();
    assert(extra>=0 && older>=0 && scale+extra>=cap && scale+older+extra<lambdaC);
    assert(scale>0 && lambdaC>scale && lambdaC<=12*scale);
    assert(cap>=0 && 2*cap<=scale);
    for(int i=0;i<256;i++){
        assert(read_number()==i);
        wt[i].main=read_number(); wt[i].tip=read_number();
        for(I &v:wt[i].p){v=read_number();assert(0<=v && v<=cap);}
    }
    for(int f=0;f<16;f++){
        assert(read_number()==f);
        for(I &v:fee[f]){v=read_number();assert(0<=v && v<=scale+extra);}
    }
    for(I &v:slab)v=read_number();
    for(I &v:bias)v=read_number();
    for(auto &s:marked)for(I &v:s)v=read_number();
    for(auto &a:birth)for(I &v:a)v=read_number();
    for(auto &a:alpha)for(I &v:a)v=read_number();
    for(auto &a:rootfee)for(I &v:a){v=read_number();assert(v<=0);}
    assert(slab[0]==0);
    for(auto &a:chi)for(I &v:a)v=read_number();
    for(auto &a:betaVal)for(I &v:a)v=read_number();
    for(I &v:ext)v=read_number();
    assert(!ext[0]);
    all_paths=read_number();
    assert(all_paths==1 || all_paths==0);
    for(auto &a:wire)for(I &v:a)v=read_number();
    char c;
    assert(!(cin>>c));
}
int bit(int x,int y){
    assert(abs(x)<=1 && abs(y)<=1 && (x||y));
    int k=3*x+y+4;
    return 1<<(k-(k>4));
}
int corner(int x,int y){return 2*(x>0)+(y>0);}
// A 24-bit subset of the 5x5 neighborhood of the new center.
// Bits 0..7 are its king neighbors, bits 8..23 the outer ring.
int X[24],Y[24],toward_origin[8];
unsigned touch[16],outer_corner[16],overlap[8][4];
struct NeighborMasks {
    int mask[8]={};
};
NeighborMasks small[256],large[65536];
void prepare() {
    int outer=8;
    for(int x=-2;x<=2;x++)for(int y=-2;y<=2;y++)if(x||y) {
        int j=max(abs(x),abs(y))==1?__builtin_ctz(bit(x,y)):outer++;
        X[j]=2*x;Y[j]=2*y;
    }
    for(int j=0;j<24;j++) {
        for(int f=0;f<36;f++){
            int dx=abs(2*(f/6)-5-X[j]),dy=abs(2*(f%6)-5-Y[j]);
            if(max(dx,dy)<=5)reach5[f]|=1u<<j;
        }
        for(int f=0;f<16;f++) {
            int dx=abs(2*(f/4)-3-X[j]),dy=abs(2*(f%4)-3-Y[j]);
            if(max(dx,dy)<=3)touch[f]|=1u<<j;
            if(dx==3 && dy==3)outer_corner[f]|=1u<<j;
        }
    }
    for(int i=0;i<8;i++) {
        toward_origin[i]=bit(-X[i]/2,-Y[i]/2);
        for(int k=0;k<4;k++) {
            int x=X[i]+(k&2?3:-3),y=Y[i]+(k&1?3:-3);
            for(int j=0;j<24;j++) if(j!=i && abs(x-X[j])<=3 && abs(y-Y[j])<=3)
                overlap[i][k]|=1u<<j;
        }
    }
    for(int part=0;part<2;part++) {
        int size=part?65536:256;
        auto *m=part?large:small;
        for(int z=1;z<size;z++) {
            m[z]=m[z&(z-1)];
            int j=__builtin_ctz(z)+(part?8:0);
            for(int i=0;i<8;i++)if(i!=j) {
                int dx=(X[j]-X[i])/2,dy=(Y[j]-Y[i])/2;
                if(abs(dx)<=1 && abs(dy)<=1)m[z].mask[i]|=bit(dx,dy);
            }
        }
    }
}
// Number of inner cells not already claimed by centers of mask m.
int added(int m) {
    int n=0;
    for(int x:{-1,1})for(int y:{-1,1})
        n+=!(m&(bit(x,0)|bit(0,y)|bit(x,y)));
    return n;
}
// Check the coverage increment used at both radii. A neighbor is
// two units away in doubled coordinates. The first center is separate.
void squares(){
    for(int r:{3,5}){
        int mx[4]={};
        for(int m=1;m<256;m++){
            int k=added(m);
            if(!k) continue;
            int open=0;
            for(int x=-r;x<=r;x+=2)for(int y=-r;y<=r;y+=2){
                bool seen=false;
                for(int j=0;j<8;j++)if(m>>j&1)
                    if(max(abs(x-X[j]),abs(y-Y[j]))<=r)seen=true;
                if(!seen) ++open;
            }
            mx[k]=max(mx[k],open);
            assert(open<=r*(k-1)+1);
        }
        report()<<"radius "<<r<<" max gains "<<mx[1]<<" "<<mx[2]<<" "<<mx[3]<<endl;
    }
}
void insertion(){
    I mx[2][4]={{-INF,-INF,-INF,-INF},{-INF,-INF,-INF,-INF}};
    long long cases=0;
    for(unsigned m=1;m<256;m++){
        int k=added(m); if(!k)continue;
        for(unsigned z=0;z<65536;z++){
            unsigned s=(z<<8)|m;
            // Only a main center enlarges the radius-five union.
            I trunk=wt[m].main+chi[m][0], tip=wt[m].tip;
            // All visible centers are mains if the new center is a main.
            for(unsigned f:reach5)if(!(f&s))trunk+=older;
            trunk+=birth[m][0];tip+=birth[m][1];
            I inc[8];
            bool possible=true;
            for(unsigned u=m;u;u&=u-1){
                int i=__builtin_ctz(u);
                int prev=small[m].mask[i]|large[z].mask[i];
                if(!prev){possible=false;break;}
                Weight &a=wt[prev],&b=wt[prev|toward_origin[i]];
                I dm=b.main-a.main,dt=b.tip-a.tip;
                for(int j=0;j<4;j++)if(a.p[j] && !(s&overlap[i][j])){
                    int x=X[i]+(j&2?3:-3),y=Y[i]+(j&1?3:-3);
                    if(max(abs(x),abs(y))<=3)dm+=a.p[j];
                    else dm+=max(0LL,a.p[j]-b.p[j]);
                }
                trunk+=dm+chi[prev|toward_origin[i]][0]-chi[prev][0];
                tip+=dt;
                inc[i]=dm-dt;
            }
            if(!possible)continue;
            // For a tip, enumerate the nonempty set r of adjacent mains.
            I best=-INF;
            for(unsigned r=m;r;r=(r-1)&m){
                I a=chi[r][1];
                for(unsigned bits=r;bits;bits&=bits-1)a+=inc[__builtin_ctz(bits)];
                best=max(best,a);
            }
            tip+=best;
            for(int f=0;f<16;f++){
                unsigned owners=s&touch[f];
                if(!owners){
                    int x=2*(f/4)-3,y=2*(f%4)-3;
                    I p=min(abs(x),abs(y))==3?wt[m].p[corner(x,y)]:0;
                    trunk+=scale-p;tip+=scale;
                }else if(!(owners&255)){
                    I c=0;
                    if(!(owners&(owners-1)) && (owners&outer_corner[f]))c+=cap;
                    trunk+=c;tip+=c;
                }
            }
            mx[0][k]=max(mx[0][k],trunk);
            mx[1][k]=max(mx[1][k],tip);
            cases++;
        }
    }
    report()<<"local masks "<<cases<<"\nk  main  tip  limit\n";
    for(int k=1;k<=3;k++){
        report()<<k<<" "<<mx[0][k]<<" "<<mx[1][k]<<" "<<lambdaC*k<<endl;
        assert(max(mx[0][k],mx[1][k])<=lambdaC*k);
    }
}
int at(int i,int j){return 1<<(4*i+j);}
int mask_at(int z,int i,int j){
    int m=0;
    for(int x=0;x<4;x++)for(int y=0;y<4;y++)
        if((z&at(x,y))&&max(abs(x-i),abs(y-j))==1)m|=bit(x-i,y-j);
    return m;
}
// Each center can pay V(m) after reserving every target fee it might need.
// For a given final mask m and earlier neighbors g, count charges
// earned by being first on the inner square and a source in the outer square.
I rebate(int m,int g){
    I value=0;
    for(int f=0;f<16;f++){
        int x=2*(f/4)-3,y=2*(f%4)-3;
        if(max(abs(x),abs(y))==1){
            int a=bit(x,0)|bit(0,y)|bit(x,y);
            if(!(a&g))value+=alpha[f][m];
        }else if(!(touch[f]&g))value+=rootfee[f][m&touch[f]];
    }
    return value;
}
int face(int x,int y){return bit(x,0)|bit(0,y)|bit(x,y);}
int sx[4]={-1,-1,1,1},sy[4]={-1,1,-1,1},F[4];
// Transfer from main p through age-4 cell w to tip q.
// (px,py) and (qx,qy) are measured from whichever endpoint is
// doing the computation. (u,v) = twice the displacement from p to w.
I transfer(int px,int py,int qx,int qy,int u,int v,int m,int r){
    int kind=-1,key=0;
    for(int j=0;j<3;j++){
        int x=px+(j==1?0:u),y=py+(j==0?0:v);
        if(x==qx&&y==qy){kind=j;continue;}
        int a=bit(x,y);
        key=3*key+((r&a)?1:(m&a)?2:0);
    }
    assert(kind>=0);
    return wire[kind][key];
}
// Case age >= 7. A parent at age >= 8 and a private child at
// age >= 6 each see mains, with no other center in common.
bool oldmain(int m,int g,int r){
    for(int a:F)if((a&g)&&!(a&m&~r))
        for(int b:F)if((b&m)&&!(b&m&(a|g|(~r))))return true;
    return false;
}
// Compute the maximum outgoing charge compatible with around-p data.
// The active faces are precisely the retained age-4 neighbors of p.
I outgoing(int m,int r,int g,int active){
    int peers=0,adj[8]={},witness=0;
    bool private_face=false;
    for(int f=0;f<4;f++)if(active>>f&1){
        int a=F[f];
        if(!(a&r))private_face=true;
        peers|=a&r;
        for(int t=a&m&~r;t;t&=t-1)adj[__builtin_ctz(t)]|=1<<f;
    }
    if(!private_face)return -INF;
    bool earlier=false;
    for(int a:F)if(!(a&m&~r)&&(a&g&~peers))earlier=true;
    if(!earlier)return -INF;
    I sum=0;
    for(int j=0;j<8;j++)if(adj[j]){
        bool sole=!(adj[j]&(adj[j]-1));
        if(sole)witness|=adj[j];
        for(int f=0;f<4;f++)if(adj[j]>>f&1)
            sum+=transfer(0,0,X[j]/2,Y[j]/2,sx[f],sy[f],m,r);
    }
    if(witness!=active)return -INF;
    return sum;
}
I incoming(int m,int r,int active){
    I sum=0;
    for(int f=0;f<4;f++)if(active>>f&1){
        for(int t=F[f]&r;t;t&=t-1){
            int i=__builtin_ctz(t);
            sum+=transfer(X[i]/2,Y[i]/2,0,0,sx[f]-X[i],sy[f]-Y[i],m,r);
        }
    }
    return sum;
}
void budgets(){
    for(int f=0;f<4;f++)F[f]=face(sx[f],sy[f]);
    for(int m=1;m<256;m++){
        V[m]=INF;
        for(int r=m;r;r=(r-1)&m){
          I offers=0;
          for(int i=0;i<8;i++)if(((m^r)>>i)&1)offers+=betaVal[m][i];
          for(int g=r;g;g=(g-1)&r)if(added(g)){
            I charge=oldmain(m,g,r)?0:-INF;
            for(int f=1;f<16;f++)charge=max(charge,outgoing(m,r,g,f));
            if(charge!=-INF)
                V[m]=min(V[m],wt[m].main+birth[g][0]+rebate(m,g)+chi[r][0]-offers-charge);
          }
          if(added(m)==0)continue;
          int choices=0;
          for(int f=0;f<4;f++)if(F[f]&r)choices|=1<<f;
          for(int entry=choices;entry;entry=(entry-1)&choices){
            int blocked_z=0;
            for(int f=0;f<4;f++)if(entry>>f&1)blocked_z|=F[f];
            I budget=wt[m].tip-bias[m]+chi[r][1]-offers+incoming(m,r,entry);
            for(int f=0;f<16;f++){
                int x=2*(f/4)-3, y=2*(f%4)-3;
                if(max(abs(x),abs(y))<3)continue;
                bool blocked=false, possible=false;
                for(int k=0;k<8;k++)if(m>>k&1)
                    if(max(abs(X[k]-x),abs(Y[k]-y))<=1)blocked=true;
                for(int i:{-1,1})for(int j:{-1,1}) {
                    if(face(i,j)&r)continue;
                    // A path q,w2,z,f must have age-1 z outside X3
                    // and not touching the chosen age-4 predecessor.
                    for(int z=0;z<8;z++)if(!(m>>z&1)){
                        if((blocked_z>>z)&1)continue;
                        if(max(abs(i-X[z]),abs(j-Y[z]))!=1)continue;
                        if(max(abs(x-X[z]),abs(y-Y[z]))!=1)continue;
                        possible=true;
                    }
                }
                if(!blocked && possible)budget-=fee[f][m&touch[f]];
            }
            for(int g=m;g;g=(g-1)&m)if((g&r)==r)
                V[m]=min(V[m],budget+birth[g][1]+rebate(m,g));
          }
        }
    }
}
// Sum of this expression over all translates is zero. In each
// orientation the same 3-by-4 strip occurs once with each sign.
I flow(int z){
    I t=0;
    for(int dir:{0,1,4,6}){
        int a=0;
        for(int x=0;x<4;x++)for(int y=0;y<4;y++)if(z&at(x,y)){
            int i=(dir&1)?3-x:x, j=(dir&2)?3-y:y;
            if(dir&4)swap(i,j);
            a|=at(i,j);
        }
        t+=slab[a&4095]-slab[a>>4];
    }
    return t;
}
// Four times the cost associated with declaring one visible center a tip.
// Its 3x4 overlaps in adjacent windows have opposite signs.
I tipcost(int z,int r,int c){
    I total=0;
    for(int dir:{0,1,4,6}){
        int a=0,j=-1;
        for(int x=0;x<4;x++)for(int y=0;y<4;y++)if(z&at(x,y)){
            int u=dir&1?3-x:x,v=dir&2?3-y:y;
            if(dir&4)swap(u,v);
            a|=at(u,v);
            if(x==r&&y==c)j=4*u+v;
        }
        assert(j>=0);
        if(j<12)total+=marked[a&4095][j];
        if(j>=4)total-=marked[a>>4][j-4];
    }
    I adjustment=(at(r,c)&0x660)?bias[mask_at(z,r,c)]:0;
    for(int i=1;i<=2;i++)for(int j=1;j<=2;j++)
        if((z&at(i,j))&&max(abs(i-r),abs(j-c))==1)
            adjustment+=betaVal[mask_at(z,i,j)][__builtin_ctz(bit(r-i,c-j))];
    return 4*total-adjustment;
}
I corners(int z){
    I v=0;
    for(int t=0;t<4;t++){
        int a=0;
        for(int x=0;x<4;x++)for(int y=0;y<4;y++)if(z&at(x,y))
            a|=at(t&1?3-x:x,t&2?3-y:y);
        v+=ext[a];
    }
    return v;
}

void windows(){
    I least=INF,posmin=INF,allmin=INF;
    int checked=0,tight=0;
    for(int z=1;z<65536;z++){
        int rest=z;
        I tax=0;
        bool possible=true;
        while(rest){
            int q=rest&-rest;
            int seen=0;
            while(q){
                int i=__builtin_ctz(q);
                q&=q-1;
                seen|=1<<i;
                for(int j=0;j<16;j++)if((rest>>j&1) && !(seen>>j&1)
                       && max(abs(i/4-j/4),abs(i%4-j%4))==1)q|=1<<j;
            }
            if((seen&0xf99f)==0){possible=false;break;}
            I top=-INF;
            // A component's first center has to be on the boundary
            // except for the first center of the whole construction.
            for(int u=seen&0xf99f;u;u&=u-1){
                int i=__builtin_ctz(u);
                top=max(top,rootfee[15-i][mask_at(z,i/4,i%4)]);
            }
            tax+=top;
            rest&=~seen;
        }
        if(!possible)continue;
        I cost=0,first=-INF;
        for(int i=1;i<=2;i++)for(int j=1;j<=2;j++)if(z&at(i,j)){
            int m=mask_at(z,i,j);
            assert(m);
            assert(V[m]<INF);
            cost+=V[m];
            first=max(first,alpha[15-4*i-j][m]);
        }
        if(z&0x660)tax+=first;
        // Border occupants may have either role. In the inner 2x2
        // a full mask forces a main, and degree 1 forces a tip
        // except in the first insertion (bounded in the proof).
        I loss[4][4]={};
        for(int i=0;i<4;i++)for(int j=0;j<4;j++)if(z&at(i,j)){
            I e=tipcost(z,i,j);
            if(at(i,j)&0x660){
                int m=mask_at(z,i,j);
                if(!added(m))continue;
                if(__builtin_popcount(m)==1){cost-=e;continue;}
            }
            cost-=max(0LL,e);
            loss[i][j]=max(0LL,-e);
        }
        I reward=0;
        if(!(z&0x660)){
            reward=4*(scale+extra);
            if(__builtin_popcount(z)==1)reward-=4*cap;
            // The center neighbors of a possible w form a nonempty
            // subset of one 2x2 square. All of them contribute.
            for(int a=0;a<3;a++)for(int b=0;b<3;b++){
                I paid=0; bool any=false;
                for(int i=a;i<=a+1;i++)for(int j=b;j<=b+1;j++)if(z&at(i,j)){
                    int f=4*(3-i)+(3-j);
                    paid+=4*fee[f][mask_at(z,i,j)]+loss[i][j];
                    any=true;
                }
                if(any)reward=min(reward,paid);
            }
        }
        // The coverage price is subtracted exactly once per nonempty window.
        I diff=cost+reward+4*(-extra-flow(z)-tax-corners(z));
        allmin=min(allmin,diff);
        if(diff>0)posmin=min(posmin,diff);
        if(limited && !allowed[z])continue;
        if(dump && !diff)cout<<z<<" "<<ext[z]<<"\n";
        least=min(least,diff);
        checked++;
        tight+=(diff==0);

    }
    report()<<"4x4 patterns "<<checked<<" tight "<<tight<<" min "<<least<<endl;
    report()<<"allmin "<<allmin<<" posmin "<<posmin<<endl;
    assert(least>=0 && checked==(limited?180:64942));
    if(!limited)assert(tight==435 && posmin==4922752);
    else assert(allmin==-10647666427180LL);
}
int win[4][32768],bottom2[4][1024];
void wide(){
 int count=0; I mn=INF;
 for(int i=0;i<4;i++)for(int j=0;j<2;j++)for(int z=0;z<(1<<(15-j*5));z++){
  int w=0;
  for(int k=0;k<15-j*5;k++)if(z>>k&1){
   int x=k/5+j*3,y=k%5;
   if(i&1)x=4-x;
   if(i&2)y=4-y;
   if(x<4&&y<4)w|=1<<(x*4+y);
  }
  if(j)bottom2[i][z]=w;else win[i][z]=w;
 }
 const int ALL=(1<<25)-1;
 unsigned left=ALL/31, right=left<<4,edge=left|right|31|(31<<20);

 for(unsigned z=1;z<=ALL;z++){
  unsigned p=z&edge;
  while(p!=z){
   unsigned n=p|((p&~left)>>1)|((p&~right)<<1);
   n=(n|n<<5|n>>5)&z;
   if(n==p)break;
   p=n;
  }
  if(p!=z)continue;

  I total=0;
  for(int i=0;i<4;i++)total+=ext[win[i][z&32767]|bottom2[i][z>>15]];
  mn=min(mn,total);
  count++;
 }
 report()<<"5x5 patterns "<<count<<" min "<<mn<<endl;
 assert(mn>=0 && count==32825421);
}
int main(int argc,char**argv){
    if(argc==2 && string(argv[1])=="--tight") dump=true;
    else if(argc==2 && string(argv[1])=="--conditional"){
        limited=true;
        int z,n=0;
        ifstream fin("allowed.txt");
        while(fin>>z){assert(z>0 && z<65536 && !allowed[z]);allowed[z]=true;++n;}
        assert(n==180 && fin.eof());
    }else assert(argc==1);
    load();
    assert(all_paths==1);
    if(limited)assert(scale==99999998644 && lambdaC==211682380000 &&
                    cap==44583332506 && older==0 && extra==6222219640);
    else assert(scale==1228800000000 && lambdaC==5201280000000 &&
                cap==614400000000 && older==240768000000 && extra==1032192000000);
    prepare();squares();insertion();budgets();windows();wide();
    I g=gcd(lambdaC-scale-older-extra,2*lambdaC);
    report()<<(limited?"conditional upper = ":"upper = ")<<(lambdaC-scale-older-extra)/g<<"/"<<2*lambdaC/g<<endl;
}
