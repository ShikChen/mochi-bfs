// Oriented pairs of centers. Each geometric occurrence contributes both
// endpoint scores and pays one upper envelope over their common word.
#include <map>
namespace matchcost {
using Pt=pair<int,int>;
map<int,I> charge[2][2][256];
I cap2[2][256][256];
int black[8][256],white[8][16],frame[8][65536];
Pt symmetry(int x,int y,int t){
    if(t&1)x=-x;
    if(t&2)y=-y;
    if(t&4)swap(x,y);
    return {x,y};
}
I get(const map<int,I>& table,int key){
    auto it=table.find(key);
    return it==table.end()?0:it->second;
}
int entries=0;
void input(){
    int n=entries=index_in(200001);
    for(int i=0;i<n;i++){
        int d=index_in(2),end=index_in(2),m=index_in(256),t=index_in(100000);
        I v=read_number();
        assert(!charge[d][end][m].count(t));
        charge[d][end][m][t]=v;
    }
    for(int d=0;d<2;d++)for(int i=0;i<256;i++)for(int j=0;j<256;j++){
        auto &a=charge[d][0][i],&b=charge[d][1][j];
        I &h=cap2[d][i][j];
        for(auto [t,v]:a)h=max(h,v+get(b,t));
        for(auto [t,v]:b)h=max(h,v+get(a,t));
    }
}
void init(){
    for(int t=0;t<8;t++){
        for(int a=0;a<256;a++)for(int k=0;k<8;k++)if(a>>k&1){
            auto [x,y]=symmetry(relay::xx[k]/2,relay::yy[k]/2,t);
            black[t][a]|=bit(x,y);
        }
        for(int a=0;a<16;a++)for(int k=0;k<4;k++)if(a>>k&1){
            auto [x,y]=symmetry(sx[k],sy[k],t);
            white[t][a]|=1<<corner(x,y);
        }
        for(int z=1;z<65536;z++){
            int i=__builtin_ctz(z);
            auto [x,y]=symmetry(2*(i/4)-3,2*(i%4)-3,t);
            frame[t][z]=frame[t][z&(z-1)]|at((x+3)/2,(y+3)/2);
        }
    }
}
int code(int d,int e,int m,int r,int l,int g,int lev,int a,int b){
    // Standard frame with endpoints (0,0) and (1,d). e is the endpoint.
    auto role=[&](int z){return !(z&m)?0:!(z&r)?1:!(z&l)?2:3;};
    int other=bit(1-2*e,d*(1-2*e));
    assert(m&other);
    int w=e?4*role(other)+lev:4*lev+role(other);
    for(int i=0;i<8;i++){
        int x=relay::xx[i]/2,y=relay::yy[i]/2;
        if(max(abs(x-1),abs(y-d))==1)w=w*4+role(bit(x-e,y-e*d));
    }
    for(int i=0;i<4;i++){
        int x=sx[i],y=sy[i];
        if(max(abs(x-2),abs(y-2*d))!=1)continue;
        int q=1<<corner(x-2*e,y-2*e*d);
        assert(!(a&b&q));
        w=3*w+((a&q)?1:(b&q)?2:0);
    }
    return 2*w+((bool(g&other))^e);
}
I supply(int m,int r,int l,int g,int lev,int a,int b){
    I ans=0;
    for(int t=0;t<8;t++){
        auto p=black[t],s=white[t];
        for(int d=0;d<2;d++)for(int e=0;e<2;e++){
            auto &table=charge[d][e][p[m]];
            if(table.empty()||!(p[m]&bit(1-2*e,d*(1-2*e))))continue;
            int k=code(d,e,p[m],p[r],p[l],p[g],lev+1,s[a],s[b]);
            ans+=get(table,k);
        }
    }
    return ans;
}
I cost4(int z){
    I ans=0;
    for(int t=0;t<8;t++){
        int w=frame[t][z];
        for(int d=0;d<2;d++)for(int j=1;j<=2-d;j++){
            if((w&at(1,j))&&(w&at(2,j+d))){
                int a=mask_at(w,1,j),b=mask_at(w,2,j+d);
                ans+=(d?4:2)*cap2[d][a][b];
            }
        }
    }
    return ans;
}
}
