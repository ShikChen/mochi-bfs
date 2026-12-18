// Integral certificate for the upper bound using both the 3-step and 5-step ancestors.
// g++ -O3 -std=c++17 upper.cpp -o upper && ./upper < proof.txt
#include <algorithm>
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
const I INF=1000000000000000LL;
struct Weight {I main,tip,p[4];};
I ext[65536],scale,lambdaC,gammaG,cap,older,extra,fee[16][256],slab[4096],V[256];
Weight wt[256];
I read_number(){
    I x;
    cin>>x;
    assert(cin && x>=-10000000000000LL && x<=10000000000000LL);
    return x;
}
void load(){
    scale=read_number(); lambdaC=read_number();
    gammaG=read_number(); cap=read_number();older=read_number();extra=read_number();
    assert(extra>=0 && older>=0 && scale+extra>=cap && scale+older+extra<lambdaC);
    assert(scale>0 && lambdaC>scale && lambdaC<=3*scale);
    assert(cap>=0 && gammaG>=0 && 2*cap+gammaG<=scale);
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
    for(I &v:ext)v=read_number();
    assert(slab[0]==0 && ext[0]==0);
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
        cout<<"radius "<<r<<" max gains "<<mx[1]<<" "<<mx[2]<<" "<<mx[3]<<endl;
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
            I trunk=wt[m].main+older*(5*k-4), tip=wt[m].tip;
            I pos=0,largest=-INF;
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
                trunk+=dm;
                tip+=dt;
                pos+=max(0LL,dm-dt);
                largest=max(largest,dm-dt);
            }
            if(!possible)continue;
            // For a new tip at least one neighbor is a main center.
            tip+=pos?pos:largest;
            for(int f=0;f<16;f++){
                unsigned owners=s&touch[f];
                if(!owners){
                    int x=2*(f/4)-3,y=2*(f%4)-3;
                    I p=min(abs(x),abs(y))==3?wt[m].p[corner(x,y)]:0;
                    trunk+=scale-p;tip+=scale;
                }else if(!(owners&255)){
                    I c=gammaG;
                    if(!(owners&(owners-1)) && (owners&outer_corner[f]))c+=cap;
                    trunk+=c;tip+=c;
                }
            }
            mx[0][k]=max(mx[0][k],trunk);
            mx[1][k]=max(mx[1][k],tip);
            cases++;
        }
    }
    cout<<"local masks "<<cases<<"\nk  main  tip  limit\n";
    for(int k=1;k<=3;k++){
        cout<<k<<" "<<mx[0][k]<<" "<<mx[1][k]<<" "<<lambdaC*k<<endl;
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
void budgets(){
    for(int m=1;m<256;m++){
        V[m]=__builtin_popcount(m)>=2?wt[m].main:INF;
        if(added(m)==0)continue;
        // A tip has at least one main neighbor p on its shortest path.
        // The first white cell w on a path to a target cannot touch p.
        for(int p=0;p<8;p++)if(m>>p&1) {
            I budget=wt[m].tip;
            for(int f=0;f<16;f++){
                int x=2*(f/4)-3, y=2*(f%4)-3;
                if(max(abs(x),abs(y))<3)continue;
                bool blocked=false, possible=false;
                for(int k=0;k<8;k++)if(m>>k&1)
                    if(max(abs(X[k]-x),abs(Y[k]-y))<=1)blocked=true;
                for(int i:{-1,1})for(int j:{-1,1}) {
                    if(max(abs(i-X[p]),abs(j-Y[p]))<=1)continue;
                    if(max(abs(i-x),abs(j-y))<=2)possible=true;
                }
                if(!blocked && possible)budget-=fee[f][m&touch[f]];
            }
            V[m]=min(V[m],budget);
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
// Bit 0 of a window is the top left cell. The nine values per window
// are indexed by its top left corner (row, column) inside a 6x6 block.
using U=unsigned long long;
I g6[6][3],total6[6],pay[65536][9];
bool listed[65536];
vector<int> all,below[4096],beside[65536];

int shape(int z,int r,int c){
    int a=0;
    for(int i=0;i<2;i++)for(int j=0;j<2;j++)
        if(z&at(2-r+i,2-c+j))a|=1<<(2*i+j);
    return a==9||a==6 ? 5 : __builtin_popcount(a);
}
void read_six(){
    for(int t=0;t<6;t++){
        auto &a=g6[t];
        for(I &v:a)v=read_number();
        total6[t]=4*a[0]+4*a[1]+a[2];
        assert(total6[t]>=0);
    }
    I n=read_number();
    assert(1<=n && n<=65536);
    for(int i=0;i<n;i++){
        I z=read_number();
        assert(z>=0 && z<65536 && !listed[z]);
        listed[z]=true;
        all.push_back(z);
        below[z&4095].push_back(z);
        beside[z&0x7777].push_back(z);
        for(I &p:pay[z])p=read_number();
    }
    assert(listed[0]);
    for(I p:pay[0])assert(!p);
    for(int z=0;z<65536;z++)for(int j=0;j<9;j++){
        int t=shape(z,j/3,j%3);
        int kind=(j/3==1)+(j%3==1);
        I g=g6[t][kind];
        if(!listed[z])pay[z][j]=total6[t]-g;
        // All nine windows see the same middle 2x2 cells. A single
        // unlisted window thus covers every possible negative term.
        assert(pay[z][j]>=-g);
    }
}
int block[9];
I worst=INF;
long long complete=0,permitted=0;
void enumerate(int i,I sum){
    if(i==9){
        complete++;
        U s=0;
        for(int j=0;j<9;j++)for(int r=0;r<4;r++)
            s|=U((block[j]>>(4*r))&15)<<((j/3+r)*6+j%3);
        const U left=((1ULL<<36)-1)/63, right=left<<5;
        U v=s&(left|right|63|(63ULL<<30));
        while(v!=s){
            U t=v|((v&~left)>>1)|((v&~right)<<1);
            t=(t|t<<6|t>>6)&s;
            if(t==v)return;
            v=t;
        }
        permitted++;
        worst=min(worst,sum);
        return;
    }
    int left=i%3?(block[i-1]>>1)&0x7777:0;
    const auto &options=i>=3?below[block[i-3]>>4]:i?beside[left]:all;
    for(int z:options){
        if(i%3 && (z&0x7777)!=left)continue;
        block[i]=z;
        enumerate(i+1,sum+pay[z][i]);
    }
}
void six(){
    enumerate(0,0);
    cout<<"listed "<<all.size()<<" complete "<<complete
        <<" open "<<permitted<<" min "<<worst<<endl;
    assert(permitted>0 && worst>=0);
}

void windows(){
    I least=INF;
    int checked=0,tight=0;
    for(int z=1;z<65536;z++){
        int rest=z,comp=0;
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
            rest&=~seen;comp++;
        }
        if(!possible)continue;
        I cost=0;
        for(int i=1;i<=2;i++)for(int j=1;j<=2;j++)if(z&at(i,j)){
            int m=mask_at(z,i,j);
            assert(m);
            cost+=V[m];
        }
        I reward=0;
        if(!(z&0x660)){
            reward=scale+extra;
            if(__builtin_popcount(z)==1)reward-=cap;
            // The center neighbors of a possible w form a nonempty
            // subset of one 2x2 square. All of them contribute.
            for(int a=0;a<3;a++)for(int b=0;b<3;b++){
                I paid=0; bool any=false;
                for(int i=a;i<=a+1;i++)for(int j=b;j<=b+1;j++)if(z&at(i,j)){
                    int f=4*(3-i)+(3-j);
                    paid+=fee[f][mask_at(z,i,j)];
                    any=true;
                }
                if(any)reward=min(reward,paid);
            }
        }
        // The coverage price is subtracted exactly once per nonempty window.
        I diff=cost+4*((comp-1)*gammaG+reward-extra-flow(z));
        for(int t=0;t<4;t++){
            int w=0;
            for(int x=0;x<4;x++)for(int y=0;y<4;y++)if(z&at(x,y))
                w|=at(t&1?3-x:x,t&2?3-y:y);
            diff-=4*ext[w];
        }
        for(I p:pay[z])diff-=4*p;
        least=min(least,diff);
        checked++;
        tight+=(diff==0);
    }
    cout<<"4x4 patterns "<<checked<<" tight "<<tight<<" min "<<least<<endl;
    assert(least>=0 && checked==64942);
}
int win[4][1<<15],bottom2[4][1<<10];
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
 cout<<"5x5 patterns "<<count<<" min "<<mn<<endl;
 assert(mn>=0 && count==32825421);
}

int main(){
    load();read_six();prepare();squares();insertion();budgets();windows();wide();six();
    // Verify conservative constants for exceptional centers and small graphs.
    assert(32*scale+16*gammaG+72*older+10*10000000000000LL<=36*lambdaC);
    I g=gcd(lambdaC-scale-older-extra,2*lambdaC);
    cout<<"upper = "<<(lambdaC-scale-older-extra)/g<<"/"<<2*lambdaC/g<<endl;
}
