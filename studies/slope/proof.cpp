// Seven-step route test with ancestor layers through distance thirteen.
// g++ -O3 -std=c++17 proof.cpp -o upper && ./upper < proof.txt
#include <algorithm>
#include <string>
#include <fstream>
#include <cassert>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <vector>
#include <utility>
#include <numeric>
#ifdef NDEBUG
#error Keep assertions enabled.
#endif
using namespace std;
using I=long long;
const I INF=100000000000000000LL;
struct Weight {I main,tip,p[4];};
I bias[256],marked[4096][12],scale,lambdaC,cap,older,extra,fee[16][256],slab[4096],V[256];
Weight wt[256];
// Additional charges based on the order in which covering centers first appear.
I birth[256][2],alpha[16][256],rootfee[16][256];
int depth;
I trdata[2][8][324][16];
I rule[8][25];
I credit[8][9][3][3][2];
I payment[8][3][8][324],price[8],total;
I chi[256][2],betaVal[256][8],ext[65536];
unsigned reach5[36];
I read_number();
I prefix7[3][256][16],pair7[3][3][8][2304],forward7[2][8][36];
int index_in(int n){
    I x=read_number();
    assert(0<=x && x<n);
    return int(x);
}
I read_number(){
    I x;
    cin>>x;
    assert(cin && x>=-10000000000000LL && x<=10000000000000LL);
    return x;
}
// For each edge the coordinates below are measured from the later
// endpoint towards the earlier endpoint.  The same test must be used at both ends.
struct Route {
    I weight;
    int mode;
    // Excluded transitions, addressed by two signed offsets, axis/diagonal
    // and optional count of common neighbors and incident whites.
    bool forbid[27][27][2][75]={};
};
vector<Route> route[8];
#include "relay.h"
#include "focus.h"
namespace rim {void input();}
namespace quad {void input();extern int entries;}
namespace matchcost {void input();extern int entries;}
void read_routes(){
    int n=index_in(101);
    while(n--){
        int j=index_in(depth+1);
        assert(j>=1&&j<=5);
        route[j].emplace_back();
        auto &t=route[j].back();
        t.weight=read_number();
        assert(t.weight>0);
        total+=t.weight;
        t.mode=index_in(2);
        for(int k=index_in(30001);k;k--){
            int a=index_in(27), b=index_in(27), d=index_in(2), e=index_in(75);
            t.forbid[a][b][d][e]=true;
        }
    }
    assert(scale+older+extra+total<lambdaC);
}

void load(){
    scale=read_number(); lambdaC=read_number();
    cap=read_number();older=read_number();extra=read_number();
    assert(extra>=0 && older>=0 && scale+extra>=cap && scale+older+extra<lambdaC);
    assert(scale>0 && lambdaC>scale && lambdaC<=55*scale);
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
    I n=read_number();
    assert(n==3||n==5); depth=int(n);
    for(int j=0;j<=depth;j++){
        price[j]=read_number();assert(price[j]>=0);total+=price[j];
        for(auto &d:payment[j])for(int a=0;a<8;a++)
            for(int i=0;i<(a==0||a==2||a==5||a==7?18:324);i++)d[a][i]=read_number();
    }

    for(int j=1;j<=depth;j++)for(int t=0;t<=j;t++)
        for(auto &a:credit[j][t])for(auto &b:a)for(I &v:b){
            v=read_number();assert(0<=v&&2*v<=price[j]);
        }
    for(int j=1;j<=depth;j++)for(I &v:rule[j]){
        v=read_number();assert(v>=0);total+=v;
    }
    assert(!price[0] && scale+older+extra+total<lambdaC);
    for(auto &a:trdata)for(int d=0;d<8;d++)
        for(int k=0;k<(d==0||d==2||d==5||d==7?18:324);k++)
            for(I &u:a[d][k])u=read_number();
    for(int n=index_in(3*256*16+1);n;n--){
        int a=index_in(3),b=index_in(256),c=index_in(16);
        prefix7[a][b][c]=read_number();
    }
    for(int n=index_in(9*8*2304+1);n;n--){
        int a=index_in(3),b=index_in(3),d=index_in(8),c=index_in(2304);
        pair7[a][b][d][c]=read_number();
    }
    for(int k=0;k<2;k++)for(auto &u:forward7[k])for(int f=0;f<(k?36:16);f++)
        u[f]=read_number();
    read_routes();
    assert(depth==5);
    I charge=0;
    for(int n=index_in(63);n;n--){
        int s=index_in(5),e=index_in(5),mode=index_in(2);
        I w=read_number();assert(w>0);
        charge+=w;
        auto mask=relay::begin(s,e,mode,w);
        int entries=index_in(100001);
        for(int k=0;k<entries;k++){
            int t=index_in(5),kind=index_in(5);
            I x=read_number(),y=read_number();
            assert(-13<=x&&x<=13&&-13<=y&&y<=13);
            int d=index_in(2),c=index_in(75);
            relay::allow(mask,t,kind,x,y,d,c);
        }
    }
    cout<<"multi rules "<<relay::size<<" cost "<<charge<<endl;
    total+=charge;
    assert(scale+older+extra+total<lambdaC);
    matchcost::input();
    focus::init();
    for(int n=index_in(63);n;n--){
        int end=index_in(2),rev=index_in(2);
        I w=read_number();assert(w>0);
        auto mark=focus::add(end,rev,w);
        for(int k=index_in(200001);k;k--){
            int h=index_in(8),t=index_in(3);
            I x=read_number(),y=read_number();
            assert(-7<=x&&x<=7&&-7<=y&&y<=7);
            int d=index_in(2),a=index_in(2),b=index_in(2),z=index_in(2048);
            focus::allow(mark,h,t,x,y,d,a,b,z);
        }
    }
    total+=focus::sum;
    quad::input();
    rim::input();
    assert(scale+older+extra+total<lambdaC);
    cout<<"focus rules "<<focus::n<<" cost "<<focus::sum<<" pair entries "<<matchcost::entries<<endl;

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
// All transfer tables are read in the frame of the earlier endpoint.
// Specify the direction, color of each common neighbor, and activity
// of each common white cell. The two ends use identical data.
I debit(int j,int m,int r,int g,int tip,int active){
    I ans=0;
    for(int i=0;i<8;i++)if(m>>i&1){
        bool early=!(g>>i&1);
        int a=early?i:7-i, ox=early?0:X[i], oy=early?0:Y[i];
        int code=0;
        for(int t=0;t<8;t++)if(t!=a&&max(abs(X[t]-X[a]),abs(Y[t]-Y[a]))==2){
            int v=bit((ox+X[t])/2,(oy+Y[t])/2);
            code=3*code+((r&v)?1:(m&v)?2:0);
        }
        for(int t=0;t<4;t++)if(max(abs(sx[t]-X[a]),abs(sy[t]-Y[a]))==1){
            int x=sx[t]+ox,y=sy[t]+oy;
            assert(abs(x)==1&&abs(y)==1);
            code=2*code+((active>>corner(x,y))&1);
        }
        int type=tip+int(!(r>>i&1));
        assert(code<(a==0||a==2||a==5||a==7?18:324));
        I val=payment[j][type][a][code];
        ans+=early?val:-val;
    }
    return ans;
}
bool oldmain(int m,int g,int r){
    for(int a:F)if((a&g)&&!(a&m&~r))
        for(int b:F)if((b&m)&&!(b&m&(a|g|(~r))))return true;
    return false;
}
bool state(int m,int r,int g,int active){
    if(!active)return oldmain(m,g,r);
    int peers=0,adj[8]={},witness=0;
    bool own=false;
    for(int f=0;f<4;f++)if(active>>f&1){
        int a=F[f];
        if(!(a&r))own=true;
        peers|=a&r;
        for(int t=a&m&~r;t;t&=t-1)adj[__builtin_ctz(t)]|=1<<f;
    }
    if(!own)return false;
    bool earlier=false;
    for(int a:F)if(!(a&m&~r)&&(a&g&~peers))earlier=true;
    if(!earlier)return false;
    for(int x:adj)if(x&&!(x&(x-1)))witness|=x;
    return witness==active;
}
bool near(int mask,int x,int y,int rad){
    for(int i=0;i<8;i++)if((mask>>i&1)&&max(abs(x-X[i]),abs(y-Y[i]))<=rad)return true;
    return false;
}
// Rank j has radius 3+2*j. At the next radius h, count all local
// first coverings, except isolated ones that cannot reach the next layer.
int covers(int h,int m,int r,int g,int active){
    int child=0;
    for(int k=0;k<4;k++)if(active>>k&1)child|=F[k]&(m^r);
    int count=0;
    for(int x=-h;x<=h;x+=2)for(int y=-h;y<=h;y+=2){
        if(near(g,x,y,h))continue;
        if(near(r,x,y,h)||near(child,x,y,h-2))count++;
    }
    return count;
}
int kind(int m,int r,int d){return (r&d)?1:(m&d)?2:0;}
// Assign part of a possible first covering to an earlier diagonal neighbor.
// At a receiving center allow at most one contribution per absolute white cell.
I collide(int j,int m,int r,int g,int active){
    int h=5+2*j, child=0;
    if(price[j+1]==0)return 0;
    for(int k=0;k<4;k++)if(active>>k&1)child|=F[k]&(m^r);
    I need[2][2][20]={}, discount=0;
    for(int a:{-1,1})for(int b:{-1,1})if(r&bit(a,b)){
        bool first=!(g&bit(a,b));
        for(int axis=0;axis<2;axis++){
            int front=bit(a,0),side=bit(0,b);
            if(axis==1)swap(front,side);
            if(!first)swap(front,side);
            if(first && (front&g))continue;
            for(int t=-h+2;t<h;t+=2){
                I z=credit[j+1][abs(t)/2][kind(m,r,front)][kind(m,r,side)][t<0];
                if(!z)continue;
                if(first){
                    int i=axis?b:a,k=axis?a:b;
                    I &v=need[axis][i==1][(k*t+h)/2];
                    v=max(v,z);
                }else{
                    int x=axis?a*(2-t):-h*a,y=axis?-h*b:b*(2-t);
                    if(near(g,x,y,h))continue;
                    if(near(r,x,y,h)||near(child,x,y,h-2))discount+=z;
                }
            }
        }
    }
    for(auto &x:need)for(auto &y:x)for(I v:y)discount-=v;
    return discount;
}
bool allowed(int k,int h,int i,int x,int y){
    assert(k==2 || k==16);
    int u=x-X[i],v=y-Y[i];
    int a=max(abs(x),abs(y)),b=max(abs(u),abs(v));
    if(b>h)return false;
    if(a<h || b<h)return true;
    if(k==2)return !X[i]||!Y[i];
    return min(abs(x),abs(y))<h && min(abs(u),abs(v))<h;
}
pair<int,int> address(int x,int y,int i,bool send){
    int u=send?x:x-X[i],v=send?y:y-Y[i];
    int dx=(send?1:-1)*X[i]/2, dy=(send?1:-1)*Y[i]/2;
    int a=0,b=0,d=dx&&dy;
    if(d){a=u*dx;b=v*dy;if(a>b)swap(a,b);}
    else if(dx){a=u*dx;b=abs(v);}
    else {a=v*dy;b=abs(u);}
    return {a,b};
}
// A separate enumeration of the interface. For h>=5 either endpoint
// sees the same shared cells in X_h, X_(h-2) and the same age h-1 whites.
void test_routes(){
    long long cases=0;
    I directedFee=0;
    for(int j=1;j<=depth;j++){
        int h=2*j+3;
        for(auto &w:route[j])directedFee+=w.weight;
        for(int i=0;i<8;i++){
            int dx=X[i],dy=Y[i];
            int d=dx&&dy;
            for(int x=-h;x<=h;x+=2)for(int y=-h;y<=h;y+=2){
                if(max(abs(x-dx),abs(y-dy))>h)continue;
                int a=x*dx/2,b=y*dy/2;
                if(d){if(a>b)swap(a,b);}
                else {a+=b;b=abs((x*dy-y*dx)/2);}
                for(int side=0;side<2;side++){
                    int t=side?7-i:i;
                    auto p=address(x-side*dx,y-side*dy,t,!side);
                    assert(a==p.first&&b==p.second);
                }
                cases++;
            }
        }
    }
    cout<<"directed offsets "<<cases<<" directed cost "<<directedFee<<endl;
    cout<<"L "<<lambdaC<<" K "<<scale+older+extra+total<<endl;
}
I directed(int j,int m,int r,int g,int act,int child){
    if(route[j].empty())return 0;
    int code[8]={}, h=3+2*j;
    for(int i=0;i<8;i++)if(r>>i&1){
        int shared=0,low=0,white=0;
        for(int z=0;z<8;z++)if(max(abs(X[z]-X[i]),abs(Y[z]-Y[i]))==2){
            shared+=r>>z&1;
            low+=(m^r)>>z&1;
        }
        for(int k=0;k<4;k++)if((F[k]>>i&1)&&(act>>k&1))white++;
        code[i]=(shared*5+low)*3+white;
        assert(code[i]<75);
    }
    I ans=0;
    for(int x=-h;x<=h;x+=2)for(int y=-h;y<=h;y+=2){
        bool start=max(abs(x),abs(y))==1 || near(child,x,y,h-2);
        for(const auto &t:route[j]){
            bool in=start,out=false;
            for(int z=r;z;z&=z-1){
                int i=__builtin_ctz(z);
                if(max(abs(x-X[i]),abs(y-Y[i]))>h)continue;
                bool send=g>>i&1;
                auto [a,b]=address(x,y,i,send);
                int d=X[i]&&Y[i];
                if(t.forbid[a+13][b+13][d][t.mode?code[i]:0])continue;
                if(send){out=true;break;}
                in=true;
            }
            if(in&&!out)ans+=t.weight;
        }
    }
    return ans;
}

I passing(int j,int m,int r,int g,int act){
    int h=3+2*j,child=0;
    for(int k=0;k<4;k++)if(act>>k&1)child|=F[k]&(m^r);
    I z=directed(j,m,r,g,act,child)+relay::eval(h,m,r,g,act);
    assert(!rule[j][24]);
    assert(!rule[j][23]);
    for(int k=0;k<23;k++)if(rule[j][k]){
        if(k==22){
            int amt=added(g);
            for(int x=-h;x<=h;x+=2)for(int y=-h;y<=h;y+=2)
                if(max(abs(x),abs(y))>1&&!near(r,x,y,1)&&near(child,x,y,h-2))amt++;
            z+=amt*rule[j][k];
            continue;
        }
        assert(k==2||k==16);
        int count=0;
        for(int x=-h;x<=h;x+=2)for(int y=-h;y<=h;y+=2){
            int dist=max(abs(x),abs(y));
            bool good=dist==1||near(child,x,y,h-2);
            int mask=0;
            for(int i=0;i<8;i++)if(r>>i&1)
                if(allowed(k,h,i,x,y))mask|=1<<i;
            if(!(mask&g)&&(good||mask))count++;
        }
        z+=count*rule[j][k];
    }
    return z;
}
// q receives a transfer from p for a target f. All local coordinates
// multiplied by two. The frame is q's, with the target measured from p.
I tr(int m,int r,int a,int tip,int i,bool out,int x,int y){
    int t=out?7-i:i,ox=out?X[i]:0,oy=out?Y[i]:0;
    int code=0;
    for(int k=0;k<8;k++)if(k!=t&&max(abs(X[k]-X[t]),abs(Y[k]-Y[t]))==2){
        int z=bit((ox+X[k])/2,(oy+Y[k])/2);
        code=3*code+((r&z)?1:(m&z)?2:0);
    }
    for(int k=0;k<4;k++)if(max(abs(sx[k]-X[t]),abs(sy[k]-Y[t]))==1){
        int u=sx[k]+ox,v=sy[k]+oy;
        assert(abs(u)==1&&abs(v)==1);
        code=2*code+(a>>corner(u,v)&1);
    }
    int role=out?(r>>i&1):!tip;
    if(!out)x-=X[i],y-=Y[i];
    assert(max(abs(x),abs(y))==3 && code<324);
    return trdata[role][t][code][(x+3)*2+(y+3)/2];
}
// Level 0 = age 3, level 1 = age 5, level 2 = age 7 or older.
int level(int r,int l,int i){
    return (l>>i&1)?2:(r>>i&1)?1:0;
}
int touched(int faces){
    int m=0;
    for(int k=0;k<4;k++)if(faces>>k&1)m|=F[k];
    return m;
}
I edge_debit(int m,int r,int l,int level0,int a,int b,int i,bool before){
    int d=before?i:7-i, ox=before?0:X[i],oy=before?0:Y[i],code=0;
    for(int j=0;j<8;j++)if(j!=d&&max(abs(X[j]-X[d]),abs(Y[j]-Y[d]))==2){
        int u=bit((ox+X[j])/2,(oy+Y[j])/2);
        int v=!(m&u)?0:!(r&u)?1:!(l&u)?2:3;
        code=4*code+v;
    }
    int first=level0,second=level(r,l,i);
    if(!before)swap(first,second);
    for(int f=0;f<4;f++)if(max(abs(sx[f]-X[d]),abs(sy[f]-Y[d]))==1){
        int x=sx[f]+ox,y=sy[f]+oy;
        assert(abs(x)==1&&abs(y)==1);
        int u=1<<corner(x,y);
        code=3*code+((a&u)?1:((b&u)&&first&&second)?2:0);
    }
    assert(0<=code&&code<2304);
    return pair7[first][second][d][code];
}
I prefix_debit(int m,int r,int l,int g,int lev,int a,int b,int f){
    I ans=0;
    {
        int fs=F[f]&m;
        if(__builtin_popcount(fs)<2)return 0;
        int center=corner(-sx[f],-sy[f]);
        int word=(1+lev)<<(2*center),prefix=0,full=1<<center;
        for(int i=0;i<8;i++)if(fs>>i&1){
            int t=corner(X[i]-sx[f],Y[i]-sy[f]);
            full|=1<<t;
            word|=(1+level(r,l,i))<<(2*t);
            if(g>>i&1)prefix|=1<<t;
        }
        int u=prefix|(1<<center);
        int face=(a>>f&1)+2*(b>>f&1);
        assert(face<3 && word<256);
        if(prefix)ans+=prefix7[face][word][prefix];
        if(u!=full)ans-=prefix7[face][word][u];
    }
    return ans;
}
#include "match.h"
#include "quad.h"
#include "rim.h"
I joint(int m,int r,int l,int g,int lev,int a,int b){
    I ans=0;
    ans+=focus::eval(m,r,l,g,lev,a,b);
    ans-=matchcost::supply(m,r,l,g,lev,a,b);
    ans-=quad::supply(m,r,l,g,lev,a,b);
    ans-=rim::supply(m,r,l,lev);
    for(int f=0;f<4;f++)ans+=prefix_debit(m,r,l,g,lev,a,b,f);
    for(int i=0;i<8;i++)if(m>>i&1){
        bool before=!(g>>i&1);
        I v=edge_debit(m,r,l,lev,a,b,i,before);
        ans+=before?v:-v;
    }
    return ans;
}
// Rung 0 goes from age 3 to 5. Rung 1 goes from 5 to 7.
// In both cases d is the direction of the older cell from the younger one.
// x,y are the target relative to the younger cell, in doubled coordinates.
I rung(int k,int d,int x,int y){
    int h=3+2*k;
    assert((abs(x)&1)&&(abs(y)&1)&&max(abs(x),abs(y))<=h);
    return forward7[k][d][(x+h)/2*(h+1)+(y+h)/2];
}
// The observer is an age-7 center at (0,0). Enumerate actual continuations
// through an age-5 neighbor i. A necessary condition is sufficient here.
// Coordinates in the rotated grid are doubled. A white-to-black step
// changes each coordinate by one.
int rad(int x,int y){return max(abs(x),abs(y));}
bool can_finish(int m,int r,int l,int i,int x,int y){
    for(int a=0;a<4;a++){
        int u=X[i]+sx[a],v=Y[i]+sy[a]; // age 4
        if(rad(u,v)==1 || near(l,u,v,1))continue;
        for(int j=0;j<4;j++){
            int p=u+sx[j],q=v+sy[j]; // age 3
            if(rad(p,q)<=2&&(!near(m,p,q,0)||near(r,p,q,0)))continue;
            if(rad(x-p,y-q)!=3)continue;
            for(int c=0;c<4;c++){
                int e=p+sx[c],f=q+sy[c]; // age 2
                if(rad(e,f)==1 || near(r,e,f,1))continue;
                for(int d=0;d<4;d++){
                    int b=e+sx[d],t=f+sy[d]; // age 1
                    if(!(b||t)||near(m,b,t,0)||rad(b-u,t-v)==1)continue;
                    if(rad(b-x,t-y)==1)return true;
                }
            }
        }
    }
    return false;
}
I from_five(int m,int r,int l,int b){
    int src=touched(b)&(r^l);
    if(!src)return 0;
    I ans=0;
    for(int x=-7;x<=7;x+=2)for(int y=-7;y<=7;y+=2){
        if(rad(x,y)==1||near(m,x,y,1))continue;
        I best=0;
        for(int i=0;i<8;i++)if(src>>i&1){
            int u=x-X[i],v=y-Y[i];
            if(rad(u,v)<=5 && rung(1,7-i,u,v)>best && can_finish(m,r,l,i,x,y))
                best=rung(1,7-i,u,v);
        }
        ans+=best;
    }
    return ans;
}
I reserve(int m,int r,int a,int tip,int parents){
    I ans=0;
    I best[6][6]={};
    // w is a possible white cell of age 2.
    for(int u=-3;u<=3;u+=2)for(int v=-3;v<=3;v+=2){
        bool own=max(abs(u),abs(v))==1;
        if((own&&!tip)||near(r,u,v,1))continue;
        int pay=0;
        for(int i=0;i<8;i++)if((m>>i&1)&&max(abs(u-X[i]),abs(v-Y[i]))==1)pay|=1<<i;
        if(!own&&!pay)continue;
        for(int dx:{-1,1})for(int dy:{-1,1}){
            int z=u+dx,t=v+dy;
            if((!z&&!t)||near(m,z,t,0))continue;
            bool bad=false;
            for(int j=0;j<4;j++)if((a>>j&1)&&max(abs(z-sx[j]),abs(t-sy[j]))==1)bad=true;
            if(bad)continue;
            for(int ex:{-1,1})for(int ey:{-1,1}){
                int x=z+ex,y=t+ey;
                if(max(abs(x),abs(y))==1 ||near(m,x,y,1))continue;
                I value=0;
                if(own){
                    int f=2*(x+3)+(y+3)/2;
                    value=fee[f][m&touch[f]];
                    for(int i=0;i<8;i++)if(m>>i&1)value-=tr(m,r,a,tip,i,true,x,y);
                }
                for(int i=0;i<8;i++)if(pay>>i&1)value+=tr(m,r,a,tip,i,false,x,y);
                I &z0=best[(x+5)/2][(y+5)/2];
                if(!own||pay)z0=max(z0,value);
                if(own){
                    int through=touched(a)&r;
                    for(int j=0;j<8;j++)if(through>>j&1)
                        z0=max(z0,value-rung(0,j,x,y));
                }
                if(!tip&&a){
                    int through=touched(a)&pay;
                    for(int j=0;j<8;j++)if(through>>j&1){
                        I credit5=rung(0,7-j,x-X[j],y-Y[j]);
                        for(int k=0;k<8;k++)if(parents>>k&1)
                            z0=max(z0,value+credit5-rung(1,k,x,y));
                    }
                }
            }
        }
    }
    for(auto &p:best)for(I t:p)ans+=t;
    return ans;
}
I dp[2][256][256][2];
// The two lowest levels are evaluated together. l, r, m are the neighboring
// members of X7, X5, X3. a, b mark the incident white cells at ages 4, 6.
// Average over a uniformly random order within the same age.
// For t tied neighbors, a fixed subset with k members precedes
// the observer in k! (t-k)! out of (t+1)! orders.
struct Mean {
    __int128 num=0;
    int den=0;
    void add(int tied,int prev,I value){
        int w=1;
        for(int i=2;i<=prev;i++)w*=i;
        for(int i=2;i<=tied-prev;i++)w*=i;
        num+=__int128(w)*value;
        den+=w;
    }
    I floor_mean(int tied)const{
        int total=1;
        for(int j=2;j<=tied+1;j++)total*=j;
        // A real state admits every permutation. If enumeration omitted
        // any of them, the state is unnecessary for the lower bound.
        if(den!=total)return INF;
        __int128 v=(num<0?num-den+1:num)/den;
        assert(-INF<v && v<INF);
        return I(v);
    }
};
#include "sync.h"
void low(){
    delta::input();
    auto &next=dp[0]; // already computed at rank 2 (age 7)
    long long count[3]={};
    int groups=0;
    for(int m=1;m<256;m++)for(int r=m;r;r=(r-1)&m){
        // Joint states with all data fixed except for g.
        map<int, Mean> means;
        I offers=0;
        for(int i=0;i<8;i++)if((m^r)>>i&1)offers+=betaVal[m][i];
        if(added(m)){
            int mask=0;
            for(int f=0;f<4;f++)if(F[f]&r)mask|=1<<f;
            for(int a=mask;a;a=(a-1)&mask){
                int slots=r&~touched(a);
                I fixed=wt[m].tip-bias[m]+chi[r][1]-offers-reserve(m,r,a,1,0);
                for(int g=m;g;g=(g-1)&m)if((g&r)==r){
                    I pay=fixed-debit(0,m,r,g,1,a)+birth[g][1]+rebate(m,g);
                    for(int l=slots;;l=(l-1)&slots){
                        means[(l<<8)+(a<<4)].add(__builtin_popcount(m^r),__builtin_popcount(g^r),pay-joint(m,r,l,g,0,a,0));
                        count[0]++;
                        if(!l)break;
                    }
                }
            }
        }
        for(int g=r;g;g=(g-1)&r)if(added(g)){
            I fixed=wt[m].main+birth[g][0]+rebate(m,g)+chi[r][0]-offers;
            for(int a=0;a<16;a++)if(state(m,r,g,a)){
                int slots=r&~touched(a);
                I base=fixed-debit(0,m,r,g,0,a)-passing(1,m,r,g,a)
                      +collide(0,m,r,g,a)-price[1]*covers(5,m,r,g,a);
                for(int l=slots;l;l=(l-1)&slots){
                    for(int b=0;b<16;b++){
                        if((a&b)||(touched(b)&(m^r)))continue;
                        if(a){
                            // At age 5, every incident 6 has an older neighbor.
                            if((l&~g)||!added(r)||!b)continue;
                            bool ok=true;
                            for(int f=0;f<4;f++)if((b>>f&1)&&!(F[f]&l))ok=false;
                            if(!ok)continue;
                            int parents=touched(b)&l;
                            I z=base-debit(1,r,l,g,1,b)-joint(m,r,l,g,1,a,b)
                                -reserve(m,r,a,0,parents);
                            means[(l<<8)+(a<<4)+b].add(__builtin_popcount(r^l),__builtin_popcount(g^l),z);
                            count[1]++;
                        }else{
                            if((g&~l)||!state(r,l,g,b))continue;
                            // A parent of this center and (if age > 7) a private
                            // child cannot touch any center of age 3 or 5.
                            bool ok=false;
                            for(int u:F)if(!(u&(m^l))&&(u&g)){
                                if(b){
                                    if(u&g&~touched(b))ok=true;
                                }else for(int v:F)if(!(v&(m^l))&&(v&l)&&!(v&l&(u|g)))ok=true;
                            }
                            I sub=next[l][g][b!=0];
                            if(!ok||sub==INF)continue;
                            I z=base-debit(1,r,l,g,0,b)-joint(m,r,l,g,2,0,b)
                                -reserve(m,r,0,0,0)-from_five(m,r,l,b)+sub
                                -passing(2,r,l,g,b)+collide(1,r,l,g,b)-price[2]*covers(7,r,l,g,b);
                            V[m]=min(V[m],z); syncwin::add(m,r,l,2,z);fine::insert(m,r,l,g,2,b,z);
                            count[2]++;
                        }
                    }
                }
            }
        }
        for(const auto &p:means){
            int key=p.first,l=key>>8,b=key&15;
            I value=p.second.floor_mean(__builtin_popcount(b?(r^l):(m^r)));
            assert(value<INF);
            V[m]=min(V[m],value);syncwin::add(m,r,l,b?1:0,value);fine::insert(m,r,l,0,b?1:0,b,value);
            groups++;
        }
    }
    cout<<"order groups "<<groups<<endl;
    cout<<"four-center entries "<<quad::entries<<" projections "<<quad::admissible.size()<<endl;
    rim::report();
    assert(rim::n==3);for(int i=0;i<3;i++)assert(rim::H[i].type==3+2*i);
    cout<<"combined states "<<count[0]<<" "<<count[1]<<" "<<count[2]<<endl;
}
void budgets(){
    syncwin::init(); fine::init();
    for(int f=0;f<4;f++)F[f]=face(sx[f],sy[f]);
    fill(V,V+256,INF);
    for(int j=depth;j>=2;j--){
        auto &q=dp[j%2],&next=dp[1-j%2];
        for(auto &u:q)for(auto &t:u)for(I &z:t)z=INF;
        for(int m=1;m<256;m++)for(int r=m;r;r=(r-1)&m){
          for(int g=r;g;g=(g-1)&r)if(added(g)){
            for(int a=0;a<16;a++)if(state(m,r,g,a)){
                I val=-debit(j,m,r,g,0,a);
                if(j<depth){
                    I sub=next[r][g][a!=0];
                    if(sub==INF)continue;
                    val+=sub-passing(j+1,m,r,g,a)+collide(j,m,r,g,a)-price[j+1]*covers(5+2*j,m,r,g,a);
                }
                if(j==3)fine::update(m,r,g,0,val);
                if(j==2)fine::main2(m,r,g,a,val,next[r][g][a!=0]);
                q[m][g][0]=min(q[m][g][0],val);
            }
          }
          if(!added(m))continue;
          int choices=0;
          for(int f=0;f<4;f++)if(F[f]&r)choices|=1<<f;
          for(int entry=choices;entry;entry=(entry-1)&choices){
            for(int g=m;g;g=(g-1)&m)if((g&r)==r)
                {
                    I v=-debit(j,m,r,g,1,entry);
                    if(j==3)fine::update(m,r,g,1,v);
                    if(j==2)fine::tip2(m,r,g,entry,v);
                    q[m][g][1]=min(q[m][g][1],v);
                }
          }
        }
    }
    low();fine::flush7();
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
        I payrim=rim::cost(z);
        I diff=cost+reward-matchcost::cost4(z)-4*quad::cost(z)-4*payrim+4*(-extra-flow(z)-tax-corners(z));
        syncwin::verify(z,cost+reward,payrim,diff+4*corners(z));
        allmin=min(allmin,diff);
        if(diff>0)posmin=min(posmin,diff);
        if(diff<least && diff<0)cerr<<"failure "<<z<<" "<<diff<<endl;
        least=min(least,diff);
        checked++;
        tight+=(diff==0);

    }
    cout<<"4x4 patterns "<<checked<<" tight "<<tight<<" min "<<least<<endl;
    cout<<"allmin "<<allmin<<" posmin "<<posmin<<endl;
    assert(least>=0 && checked==64942);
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
 cout<<"5x5 patterns "<<count<<" min "<<mn<<endl;
 assert(mn>=0 && count==32825421);
}
// Exercise both endpoints for every possible shared local input,
// including configurations that would never occur on a shortest path.
void test_transfers(){
    long long tests=0;
    for(int d=0;d<8;d++)for(int role=0;role<2;role++){
        vector<int> centers,marks;
        for(int k=0;k<8;k++)
            if(max(abs(X[k]-X[d]),abs(Y[k]-Y[d]))==2)centers.push_back(k);
        for(int k=0;k<4;k++)
            if(max(abs(sx[k]-X[d]),abs(sy[k]-Y[d]))==1)marks.push_back(k);
        int len=(int)marks.size(), n=1<<len;
        for(int k:centers){(void)k;n*=3;}
        assert(n==(X[d]&&Y[d]?18:324));
        for(int key=0;key<n;key++){
            int mask[2]={1<<d,1<<(7-d)},r[2]={0,role<<(7-d)},a[2]={},cur=key;
            for(int j=len-1;j>=0;j--){
                int k=marks[j];
                if(cur%2){
                    a[0]|=1<<k;
                    a[1]|=1<<corner(sx[k]-X[d],sy[k]-Y[d]);
                }
                cur/=2;
            }
            for(int j=(int)centers.size()-1;j>=0;j--){
                int k=centers[j];
                int u=1<<k,v=bit((X[k]-X[d])/2,(Y[k]-Y[d])/2);
                if(cur%3){mask[0]|=u;mask[1]|=v;}
                if(cur%3==1){r[0]|=u;r[1]|=v;}
                cur/=3;
            }
            for(int f=0;f<16;f++){
                int x=2*(f/4)-3,y=2*(f%4)-3;
                if(max(abs(x),abs(y))!=3)continue;
                I one=tr(mask[0],r[0],a[0],!role,d,false,x+X[d],y+Y[d]);
                I two=tr(mask[1],r[1],a[1],1,7-d,true,x,y);
                assert(one==two && one==trdata[role][d][key][f]);tests++;
            }
        }
    }
    cout<<"transfer checks "<<tests<<endl;
}
// Recreate the shared data in each endpoint's own coordinate frame.
// Additionally sum each possible four-corner order directly.
void test_joint(){
    int tests=0,cycles=0;
    for(int d=0;d<8;d++){
        int ex=X[d],ey=Y[d];
        vector<int> common,faces;
        for(int i=0;i<8;i++)
            if(max(abs(X[i]-ex),abs(Y[i]-ey))==2)common.push_back(i);
        for(int i=0;i<4;i++)
            if(max(abs(sx[i]-ex),abs(sy[i]-ey))==1)faces.push_back(i);
        int total0=1;
        for(size_t i=0;i<common.size();i++)total0*=4;
        for(size_t i=0;i<faces.size();i++)total0*=3;
        assert(total0==((ex&&ey)?48:2304));
        for(int key=0;key<total0;key++){
            int v=key;
            int m[2]={},r[2]={},l[2]={},a[2]={},b[2]={};
            bool six=false;
            for(auto it=faces.rbegin();it!=faces.rend();it++){
                int i=*it, type=v%3;
                v/=3;
                six|=type==2;
                for(int j=0;j<2;j++){
                    int mask=1<<corner(sx[i]-j*ex,sy[i]-j*ey);
                    if(type==1)a[j]|=mask;
                    if(type==2)b[j]|=mask;
                }
            }
            for(auto it=common.rbegin();it!=common.rend();it++){
                int i=*it, type=v%4;
                v/=4;
                for(int j=0;j<2;j++){
                    int mask=bit((X[i]-j*ex)/2,(Y[i]-j*ey)/2);
                    if(type>=1)m[j]|=mask;
                    if(type>=2)r[j]|=mask;
                    if(type>=3)l[j]|=mask;
                }
            }
            assert(!v);
            int p=1<<d,q=1<<(7-d);
            for(int s=0;s<3;s++)for(int t=0;t<3;t++){
                if(six&&(!s||!t))continue;
                I left=edge_debit(m[0]|p,r[0]|(t?p:0),l[0]|(t==2?p:0),s,a[0],b[0],d,true);
                I right=edge_debit(m[1]|q,r[1]|(s?q:0),l[1]|(s==2?q:0),t,a[1],b[1],7-d,false);
                assert(left==right&&left==pair7[s][t][d][key]);
                tests++;
            }
        }
    }
    for(int word=1;word<256;word++){
        vector<int> order;
        int kind[4];
        for(int j=0;j<4;j++){
            kind[j]=word>>(2*j)&3;
            if(kind[j])order.push_back(j);
        }
        if(order.size()<3)continue;
        do{
            for(int a=0;a<3;a++){
                I sum=0;
                int pref=0;
                for(int j:order){
                    int m=0,r=0,l=0,g=0;
                    for(int i:order)if(i!=j){
                        int z=bit((sx[i]-sx[j])/2,(sy[i]-sy[j])/2);
                        m|=z;
                        if(kind[i]>1)r|=z;
                        if(kind[i]>2)l|=z;
                        if(pref>>i&1)g|=z;
                    }
                    int f=3-j;
                    I val=prefix_debit(m,r,l,g,kind[j]-1,a==1?1<<f:0,a==2?1<<f:0,f);
                    I expected=pref?prefix7[a][word][pref]:0;
                    pref|=1<<j;
                    if(j!=order.back())expected-=prefix7[a][word][pref];
                    assert(val==expected);
                    sum+=val;
                }
                assert(sum==0);cycles++;
            }
        }while(next_permutation(order.begin(),order.end()));
    }
    cout<<"dual endpoint checks "<<tests<<" prefix orders "<<cycles<<endl;
}

#ifndef RELAY_AUDIT
int main(){
    load();prepare();matchcost::init();test_routes();test_transfers();squares();insertion();budgets();test_joint();nerve::load();full::input();delta::tighten();windows();
    cout<<"expanded "<<delta::count1<<" "<<delta::count2<<" "<<delta::count3<<" failures "<<delta::failed<<endl;

    assert(!delta::failed);
    wide();
    I k=scale+older+extra+total;
    assert(k==653657655458LL&&lambdaC==1306854226426LL);
    delta::target+=nerve::gain[0]; delta::core+=nerve::gain[1];
    assert(delta::target>0&&delta::core>=0);
    delta::target+=areas::paid;
    cout<<"final target "<<delta::target<<" core "<<delta::core<<endl;
    I num=lambdaC-k-delta::core/4,den=2*(lambdaC+(delta::target-delta::core)/4);
    I g=gcd(num,den);
    cout<<"upper = "<<num/g<<"/"<<den/g<<endl;
}
#endif
