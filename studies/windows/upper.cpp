/*
   Exact, integer-only check for the upper bound 144/541.
   g++ -O3 -std=c++17 upper.cpp -o upper && ./upper
   Coordinates in the program are doubled. A center is (2x,2y).
   The 4x4 square has offsets {-3,-1,1,3}^2.
   Bits run in lexicographic (x,y) order, omitting (0,0).
*/
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <sstream>
#include <string>
using namespace std;

// mask (bit 0 first), phi, then p in --, -+, +-, ++ order.
const char *data_table = R"TABLE(
10000000 6 0 3 3 0
10001000 2 0 0 3 0
10100000 2 0 0 0 0
10000001 2 0 3 3 0
10100100 1 0 0 0 2
10100101 1 0 0 0 0
01000000 9 0 0 3 3
11000000 5 0 0 3 0
11001000 2 0 0 0 0
11100000 1 0 0 0 0
11000001 1 0 0 3 0
11001001 1 0 0 0 0
11000100 2 0 0 0 0
11001100 1 0 0 0 0
11100100 1 0 0 0 2
11000101 1 0 0 0 0
11001101 1 0 0 0 0
11100101 1 0 0 0 0
10001010 0 0 0 0 0
10100010 1 0 0 0 0
01000010 2 0 0 0 0
11000010 1 0 0 0 0
11001010 1 0 0 0 0
11100010 0 0 0 0 0
11000011 0 0 0 0 0
11000110 2 0 0 0 0
11001110 1 0 0 0 0
11100110 1 0 0 0 0
11100111 1 0 0 0 0
01010000 4 0 0 0 0
01011000 2 0 0 0 0
11010000 4 0 0 0 0
11011000 2 0 0 0 0
11110000 2 0 0 0 0
11111000 2 0 0 0 0
11010001 0 0 0 0 0
11011001 1 0 0 0 0
11110001 1 0 0 0 0
11110100 1 0 0 0 0
11111100 1 0 0 0 0
11110101 1 0 0 0 0
11111101 1 0 0 0 0
01011010 1 0 0 0 0
11011010 1 0 0 0 0
11110010 1 0 0 0 0
11111010 1 0 0 0 0
11011011 1 0 0 0 0
11110011 1 0 0 0 0
11111110 1 0 0 0 0
11111111 1 0 0 0 0
)TABLE";

struct Weight {
    int phi=0;
    int p[4]={};  // corners (-3,-3),(-3,3),(3,-3),(3,3)
};
Weight wt[256];
int bit(int x,int y) {
    assert(abs(x)<=1 && abs(y)<=1 && (x || y));
    int k=3*x+y+4;
    return 1<<(k-(k>4));
}
int corner(int x,int y) {return 2*(x>0)+(y>0);}
void read_table() {
    istringstream input(data_table);
    string bits;
    bool seen[256]={};
    while(input>>bits) {
        int value, v[4];
        input>>value;
        for(int &k:v) input>>k;
        assert(input && bits.size()==8);
        for(int a:{-1,1})for(int b:{-1,1})for(int swapxy:{0,1}) {
            int mask=0;
            Weight w;
            w.phi=value;
            for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)if(x||y) {
                int u=a*(swapxy?y:x), z=b*(swapxy?x:y);
                if(bits[__builtin_ctz(bit(x,y))]=='1')mask|=bit(u,z);
                if(x && y) w.p[corner(u,z)]=v[corner(x,y)];
            }
            assert(0<=w.phi && w.phi<=9);
            if(seen[mask])assert(wt[mask].phi==w.phi);
            for(int i=0;i<4;i++) {
                assert(0<=w.p[i] && w.p[i]<=3);
                if(seen[mask])assert(wt[mask].p[i]==w.p[i]);
            }
            wt[mask]=w;
            seen[mask]=true;
        }
    }
}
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
int main() {
    #ifdef NDEBUG
    #error Assertions must remain enabled.
    #endif
    read_table();prepare();
    // The four zero-weight types, up to rotation and reflection.
    bool regular[256]={};
    for(string shape:{"057","0127","0178","0138"})
        for(int t:{0,1}) for(int a:{1,-1}) for(int b:{1,-1}){
            int m=0;
            for(char ch:shape){
                int x=(ch-'0')/3-1,y=(ch-'0')%3-1;
                m |= bit(a*(t?y:x),b*(t?x:y));
            }
            regular[m]=true;
        }
    for(int m=1;m<256;m++) assert((wt[m].phi==0)==regular[m]);
    int max_main[4],max_tip[4];
    fill_n(max_main,4,-10000);fill_n(max_tip,4,-10000);
    long long cases=0;
    for(unsigned m=1;m<256;m++) {
        int k=0;
        for(int f:{5,6,9,10}) {
            bool covered=false;
            for(int i=0;i<8;i++)if(m>>i&1) {
                int x=2*(f/4)-3,y=2*(f%4)-3;
                if(abs(x-X[i])==1 && abs(y-Y[i])==1) covered=true;
            }
            if(!covered)k++;
        }
        assert(k<=3);
        if(!k)continue; // Each center has a private child.
        for(unsigned z=0;z<65536;z++) {
            unsigned s=(z<<8)|m;
            int main_cost=wt[m].phi,tip_cost=0;
            int pos=0,largest=-10000;
            bool possible=true;
            for(unsigned u=m;u;u&=u-1) {
                int i=__builtin_ctz(u);
                int prev=small[m].mask[i]|large[z].mask[i];
                // After two insertions every prior center has a prior neighbor.
                if(!prev){ possible=false; break; }
                Weight &a=wt[prev],&b=wt[prev|toward_origin[i]];
                int change=b.phi-a.phi;
                for(int j=0;j<4;j++) if(a.p[j] && !(s&overlap[i][j])) {
                    int x=X[i]+(j&2?3:-3),y=Y[i]+(j&1?3:-3);
                    if(abs(x)<=3 && abs(y)<=3)change+=a.p[j];
                    else change+=max(0,a.p[j]-b.p[j]);
                }
                main_cost+=change;
                largest=max(largest,change);
                pos+=max(0,change);
            }
            if(!possible)continue;
            tip_cost=pos?pos:largest; // maximum sum over a nonempty subset
            for(int f=0;f<16;f++) {
                unsigned owners=s&touch[f];
                if(!owners) {
                    int x=2*(f/4)-3,y=2*(f%4)-3;
                    int discount=(abs(x)==3 && abs(y)==3)?wt[m].p[corner(x,y)]:0;
                    main_cost+=7-discount;
                    tip_cost+=7;
                } else if(!(owners&255)) {
                    // Already covered, but not by a neighboring center.
                    main_cost++;
                    tip_cost++;
                    if(!(owners&(owners-1)) && (owners&outer_corner[f])) {
                        main_cost+=3;
                        tip_cost+=3;
                    }
                }
            }
            if(k!=3)tip_cost++; // One unit for a tip that adds at most two inner cells.
            max_main[k]=max(max_main[k],main_cost);
            max_tip[k]=max(max_tip[k],tip_cost);
            cases++;
        }
    }
    cout<<"patterns "<<cases<<"\nk  main  tip  limit\n";
    for(int k=1;k<=3;k++) {
        cout<<k<<"  "<<max_main[k]<<"  "<<max_tip[k]<<"  "<<15*k<<endl;
        if (max_main[k] > 15*k || max_tip[k] > 15*k) return 1;
    }
    assert(cases==5943136);
}
