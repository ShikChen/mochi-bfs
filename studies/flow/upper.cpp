// Integral certificate for the upper bound 757/2875.
// g++ -O3 -std=c++17 upper.cpp -o upper && ./upper < proof.txt
#include <algorithm>
#include <cassert>
#include <cstdlib>
#include <iostream>
#include <limits>
#ifdef NDEBUG
#error Keep assertions enabled.
#endif
using namespace std;
using I=long long;
const I INF=1000000000000000LL;
struct Weight {I main,tip,p[4];};
I scale,lambdaC,gammaG,cap,fee[16][256],slab[4096],V[256];
Weight wt[256];
I read_number(){
    I x;
    cin>>x;
    assert(cin && abs(x)<=1000000000LL);
    return x;
}
void load(){
    scale=read_number(); lambdaC=read_number();
    gammaG=read_number(); cap=read_number();
    assert(scale>0 && 1361*lambdaC==2875*scale);
    assert(cap>=0 && gammaG>=0 && 2*cap+gammaG<=scale);
    for(int i=0;i<256;i++){
        assert(read_number()==i);
        wt[i].main=read_number(); wt[i].tip=read_number();
        for(I &v:wt[i].p){v=read_number();assert(0<=v && v<=cap);}
    }
    for(int f=0;f<16;f++){
        assert(read_number()==f);
        for(I &v:fee[f]){v=read_number();assert(0<=v && v<=scale);}
    }
    for(I &v:slab)v=read_number();
    assert(slab[0]==0);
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
void insertion(){
    I mx[2][4]={{-INF,-INF,-INF,-INF},{-INF,-INF,-INF,-INF}};
    long long cases=0;
    for(unsigned m=1;m<256;m++){
        int k=added(m); if(!k)continue;
        for(unsigned z=0;z<65536;z++){
            unsigned s=(z<<8)|m;
            I trunk=wt[m].main, tip=wt[m].tip;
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
        I budget=wt[m].tip;
        for(int f=0;f<16;f++){
            int x=2*(f/4)-3,y=2*(f%4)-3;
            if(max(abs(x),abs(y))<3)continue;
            bool blocked=false;
            for(int k=0;k<8;k++)if(m>>k&1)
                if(max(abs(X[k]-x),abs(Y[k]-y))<=1)blocked=true;
            if(!blocked)budget-=fee[f][m&touch[f]];
        }
        V[m]=min(V[m],budget);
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
void windows(){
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
            reward=scale;
            if(__builtin_popcount(z)==1)reward-=cap;
            for(int i=0;i<4;i++)for(int j=0;j<4;j++)if(z&at(i,j)){
                int f=4*(3-i)+(3-j);
                reward=min(reward,fee[f][mask_at(z,i,j)]);
            }
        }
        I diff=cost+4*((comp-1)*gammaG+reward-flow(z));
        if(diff<0)cerr<<"window "<<z<<" short by "<<-diff<<endl;
        assert(diff>=0);
        checked++;
        tight+=(diff==0);
    }
    cout<<"windows "<<checked<<" tight "<<tight<<endl;
}
int main(){
    load();prepare();insertion();budgets();windows();
    cout<<"upper = 757/2875"<<endl;
}
